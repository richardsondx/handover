#!/usr/bin/env python3
"""finalize_run: the single close path for a Handover run (v11).

The coordinator cannot close a run on its own prose. Every close goes
through this module, which:

  1. reads one run record in the union schema of the run-controller
     checker and the assembly-gate checker, plus finalize fields:
       goal: {"status", "acceptance_met"}        (controller schema)
       next_test: {"test_id", "cost", "authorized", "branches",
                   "spec"} or null
       budget_remaining: number                  (both schemas)
       time_seconds, cost, attempts              (run-level evidence)
       stop: null or a controller stop record    (controller schema)
     The next_test spec is the frozen runner spec for that test:
       {"command": [..], "inputs": {name: path}, "artifacts": [..],
        "timeoutSec": int, "author": str}
  2. runs BOTH checkers' check_record functions on the record,
  3. decides one of three outcomes:
       queue_progress: the goal is open, no valid stop is proven, and
         the next test is authorized, inside budget, and carries a
         frozen spec. The runner first writes a durable queue record
         holding the spec and its hash, then a progress report, then
         launches the test, in that order, each with a sequence number
         from one shared counter. The launch runs the queued command
         through the separate runner (run-test.py) and the launch
         record is built only from that runner's printed output:
         runId, runLogRef, head, and the spec hash the runner sealed.
         This module holds no code path that writes a launch record
         on its own.
       final: the goal is met, both checkers accept and verify_run
         validates independent evidence. A valid stop without completion
         can only produce a blocked_report.
       blocked: anything else. Exit code 2, no report file of any
         kind, and a JSON verdict on stdout naming the reasons.
  4. with --resume <state-dir> --key-file <key>, a fresh process
     claims a queued test that has no launch record yet (for example
     after a crash that followed the progress report) and executes
     it through the same runner path. Claiming means running.

The supervisor holds the key file and the log head anchor outside
the sealed log. The launch step passes the log's current head to the
runner as its expected previous head; the runner refuses to append
when that head does not match. Launch means the runner executes the
test to completion and seals a start and a finish record. A run and
a pass are different facts; the finish record carries the exit code.

The decision keys only on record structure: goal status, stop
evidence, authorization, cost against budget, spec presence, and
evidence completeness. It holds no goal name and no field term.

Usage:
  python3 finalize_run.py <run-record.json> --state-dir <dir> \
      --key-file <key>
  python3 finalize_run.py --resume <state-dir> --key-file <key>
Exit 0 on queue_progress or final, 2 on blocked, 3 on a simulated
crash requested with --simulate-crash-after-report (proof use only).
Standard library only.
"""

import importlib.util
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import provenance_lib as pl
import verify_run

STOP_KINDS = ("hard_cap", "permission_required", "no_viable_tests")
# Controller reasons that record the exact condition this runner
# exists to repair: the run tried to close or return control while a
# funded next test had not started. They do not block the queue path;
# the queue path is their remedy. Every other rejection blocks.
ACTIONABLE_CODES = {"SECOND_NOT_STARTED", "EARLY_RETURN",
                    "FINAL_WITHOUT_GOAL"}
LOG_NAME = "execution-log.jsonl"
RUNNER = os.path.join(HERE, "run-test.py")


def load_checker(filename, module_name):
    spec = importlib.util.spec_from_file_location(
        module_name, os.path.join(HERE, filename))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CONTROLLER = load_checker("check-run-controller.py", "check_run_controller")
ASSEMBLY = load_checker("check-assembly-gate.py", "check_assembly_gate")


def reason_code(reason):
    return reason.split(":", 1)[0].strip()


def valid_stop_proven(record):
    """Mirror of the controller checker's stop evidence rules."""
    stop = record.get("stop")
    if not isinstance(stop, dict) or stop.get("kind") not in STOP_KINDS:
        return False
    budget = record.get("budget_remaining")
    if stop.get("kind") == "hard_cap":
        cost = stop.get("next_test_cost")
        return cost is not None and budget is not None and budget < cost
    if stop.get("kind") == "permission_required":
        return bool(stop.get("permission_missing"))
    if stop.get("kind") == "no_viable_tests":
        return bool(record.get("invention"))
    return False


class Sequencer:
    """One shared sequence counter persisted in the state dir."""

    def __init__(self, state_dir):
        self.state_dir = state_dir
        self.path = os.path.join(state_dir, "sequence.json")
        self.value = 0
        if os.path.exists(self.path):
            with open(self.path, "r", encoding="utf-8") as handle:
                self.value = int(json.load(handle).get("last", 0))

    def next(self):
        self.value += 1
        write_json_atomic(self.path, {"last": self.value})
        return self.value


def write_json_atomic(path, payload):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)


def write_text_atomic(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        handle.write(text)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)


def next_test_actionable(record):
    nxt = record.get("next_test")
    if not isinstance(nxt, dict):
        return False, "no next_test recorded"
    if not nxt.get("test_id"):
        return False, "next_test has no test_id"
    if not nxt.get("authorized"):
        return False, "next_test %s is not authorized" % nxt.get("test_id")
    if nxt.get("cost") is None:
        return False, ("next_test %s cost is missing, so the budget "
                       "test cannot run" % nxt.get("test_id"))
    budget = record.get("budget_remaining")
    if budget is None:
        return False, "budget_remaining is missing"
    if budget < nxt["cost"]:
        return False, ("budget %s does not cover next_test cost %s"
                       % (budget, nxt["cost"]))
    return True, ""


def frozen_spec_sha(test_id, spec):
    """The hash the runner will seal for this spec, in the runner's
    frozen form. Raises OSError when an input file cannot be read."""
    inputs = spec.get("inputs") or {}
    input_hashes = {}
    for name, src in inputs.items():
        input_hashes[name] = pl.file_hash(src)
    frozen = {"testId": test_id,
              "command": spec.get("command"),
              "inputs": input_hashes,
              "artifacts": spec.get("artifacts") or [],
              "timeoutSec": spec.get("timeoutSec", 60)}
    return pl.content_hash(frozen)


def spec_problem(nxt):
    """Return a reason string when the next test carries no runnable
    frozen spec, else an empty string. A queue record with no spec
    cannot launch, so the close blocks before anything is queued."""
    spec = nxt.get("spec")
    if not isinstance(spec, dict):
        return ("next_test %s carries no frozen spec, so no launch "
                "can be proven" % nxt.get("test_id"))
    command = spec.get("command")
    if not isinstance(command, list) or not command \
            or not all(isinstance(c, str) for c in command):
        return ("next_test %s spec command is not a non-empty list "
                "of strings" % nxt.get("test_id"))
    if not isinstance(spec.get("author"), str) \
            or not spec.get("author").strip():
        return "next_test %s spec carries no author" % nxt.get("test_id")
    if not isinstance(spec.get("inputs") or {}, dict):
        return "next_test %s spec inputs is not an object" % nxt.get("test_id")
    if not isinstance(spec.get("artifacts") or [], list):
        return "next_test %s spec artifacts is not a list" % nxt.get("test_id")
    timeout = spec.get("timeoutSec", 60)
    if not isinstance(timeout, int) or isinstance(timeout, bool) \
            or timeout <= 0:
        return ("next_test %s spec timeoutSec is not a positive "
                "integer" % nxt.get("test_id"))
    try:
        frozen_spec_sha(nxt["test_id"], spec)
    except OSError as error:
        return ("next_test %s spec input cannot be hashed: %s"
                % (nxt.get("test_id"), error))
    return ""


def current_head(log_path):
    """The sealed log's current head, or the genesis word when the
    log does not exist yet. This value is the supervisor anchor the
    runner checks before it appends."""
    if not os.path.exists(log_path):
        return "genesis"
    records = []
    with open(log_path, "r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                records.append(json.loads(line))
    return pl.chain_head(records)


def run_runner(state_dir, queue_record, key_file):
    """Execute the queued test through the separate runner.

    Returns (output, error): output is the dict of values the runner
    printed (run_id, head, run_log_ref) plus the finish record's
    exit code; error is a string when the runner did not complete.
    This function is the only launch path. It builds no receipt."""
    test = queue_record["test"]
    test_id = test["test_id"]
    spec_path = os.path.join(state_dir, "spec-%s.json" % test_id)
    write_json_atomic(spec_path, queue_record["spec"])
    log_path = os.path.join(state_dir, LOG_NAME)
    try:
        prev_head = current_head(log_path)
    except (OSError, ValueError) as error:
        return None, "existing sealed log cannot be read: %s" % error
    cmd = [sys.executable, RUNNER,
           "--spec", spec_path,
           "--log", log_path,
           "--key-file", key_file,
           "--expected-prev-head", prev_head,
           "--test-id", test_id,
           "--author", queue_record["spec"]["author"]]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        return None, ("runner exited %d: %s"
                      % (proc.returncode, proc.stderr.strip()))
    output = {}
    for line in proc.stdout.splitlines():
        parts = line.split(None, 1)
        if len(parts) == 2:
            output[parts[0]] = parts[1].strip()
    if not output.get("RUNID") or not output.get("HEAD") \
            or not output.get("RUNLOGREF"):
        return None, "runner printed no RUNID, HEAD, or RUNLOGREF"
    exit_code = None
    with open(log_path, "r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("type") == "finish" \
                    and rec.get("runId") == output["RUNID"]:
                exit_code = rec["runnerOutput"]["exitCode"]
    return {"run_id": output["RUNID"], "head": output["HEAD"],
            "run_log_ref": output["RUNLOGREF"],
            "test_exit_code": exit_code}, ""


def launch_from_runner(state_dir, seq, queue_record, key_file):
    """Run the runner, then write the launch record from its output
    only. Returns (launch, error); launch is None on runner failure
    and no launch record is written in that case."""
    output, error = run_runner(state_dir, queue_record, key_file)
    if output is None:
        return None, error
    launch_seq = seq.next()
    test_id = queue_record["test"]["test_id"]
    payload = {"seq": launch_seq,
               "queue_id": queue_record["queue_id"],
               "test_id": test_id,
               "state": "launched",
               "run_id": output["run_id"],
               "run_log_ref": output["run_log_ref"],
               "head": output["head"],
               "spec_sha": queue_record["spec_sha"],
               "log_file": LOG_NAME,
               "key_file": key_file,
               "test_exit_code": output["test_exit_code"]}
    name = "launch-%s.json" % test_id
    write_json_atomic(os.path.join(state_dir, name), payload)
    payload["file"] = name
    return payload, ""


def queue_and_report(record, state_dir, simulate_crash, key_file):
    """Queue first, progress report second, launch third."""
    seq = Sequencer(state_dir)
    nxt = record["next_test"]
    queue_id = "q-%s" % nxt["test_id"]
    spec_sha = frozen_spec_sha(nxt["test_id"], nxt["spec"])
    queue_seq = seq.next()
    queue_record = {
        "seq": queue_seq,
        "queue_id": queue_id,
        "state": "queued",
        "test": {
            "test_id": nxt["test_id"],
            "cost": nxt["cost"],
            "authorized": True,
        },
        "spec": nxt["spec"],
        "spec_sha": spec_sha,
        "branches": nxt.get("branches") or [],
        "budget_remaining": record.get("budget_remaining"),
        "waits_for_user": False,
        "depends_on_report_delivery": False,
    }
    queue_path = os.path.join(state_dir, "queue-%s.json" % nxt["test_id"])
    write_json_atomic(queue_path, queue_record)

    # Runner-recorded candidate: the queued test is recorded as
    # started only after the runner launch below, with the runner
    # receipt as its start proof. The closure is a progress update,
    # never a final reply.
    candidate = json.loads(json.dumps(record))
    candidate.setdefault("closure", {})
    candidate["closure"] = {"type": "progress_update",
                            "claims_handled": False}
    candidate["exit"] = "continue"
    tests = [t for t in candidate.get("tests") or []
             if isinstance(t, dict)]
    entry = None
    for t in tests:
        if t.get("test_id") == nxt["test_id"]:
            entry = t
            break
    if entry is None:
        entry = {"test_id": nxt["test_id"]}
        tests.append(entry)
    entry.update({"status": "started", "queue_id": queue_id,
                  "authorized": True, "cost": nxt["cost"],
                  "started_without_user_message": True,
                  "user_messages_before_start": 0,
                  "spec": nxt["spec"], "spec_sha": spec_sha})
    candidate["tests"] = tests
    if nxt.get("branches"):
        candidate["branches"] = nxt["branches"]

    report_seq = seq.next()
    report_text = (
        "Progress update (not final)\n"
        "seq: %d\n"
        "Goal status: open. Work continues on the goal.\n"
        "Next test %s state: queued (queue_id %s, queue seq %d).\n"
        "The test does not wait for a user reply and does not depend "
        "on this report being delivered.\n"
        % (report_seq, nxt["test_id"], queue_id, queue_seq))
    report_path = os.path.join(state_dir, "progress-report.md")
    write_text_atomic(report_path, report_text)

    if simulate_crash:
        return {"outcome": "crashed_after_report", "queue_id": queue_id,
                "queue_seq": queue_seq, "report_seq": report_seq,
                "queue_file": os.path.basename(queue_path),
                "report_file": os.path.basename(report_path)}

    launch, error = launch_from_runner(state_dir, seq, queue_record,
                                       key_file)
    if launch is None:
        return {"outcome": "blocked",
                "reasons": ["finalize: launch through the runner "
                            "failed: %s" % error],
                "queue_id": queue_id, "queue_seq": queue_seq,
                "report_seq": report_seq,
                "queue_file": os.path.basename(queue_path),
                "report_file": os.path.basename(report_path)}
    entry["launch_receipt"] = {"run_id": launch["run_id"],
                               "run_log_ref": launch["run_log_ref"],
                               "head": launch["head"],
                               "spec_sha": launch["spec_sha"]}
    entry["launch_evidence"] = {"log_file": LOG_NAME,
                                "key_file": key_file,
                                "expected_head": launch["head"]}
    candidate_path = os.path.join(state_dir, "runner-record.json")
    write_json_atomic(candidate_path, candidate)
    controller_after = CONTROLLER.check_record(candidate,
                                               base_dir=state_dir)
    return {"outcome": "queue_progress", "queue_id": queue_id,
            "queue_seq": queue_seq, "report_seq": report_seq,
            "launch_seq": launch["seq"],
            "queue_file": os.path.basename(queue_path),
            "report_file": os.path.basename(report_path),
            "launch_file": launch["file"],
            "run_id": launch["run_id"],
            "run_log_ref": launch["run_log_ref"],
            "head": launch["head"],
            "test_exit_code": launch["test_exit_code"],
            "runner_record": os.path.basename(candidate_path),
            "controller_after_queue": controller_after}


def resume(state_dir, key_file):
    """Claim a durable queued test that has no launch record yet.
    Claiming executes the test through the runner; a claim that only
    writes a record does not exist in this version."""
    if not os.path.isdir(state_dir):
        print(json.dumps({"outcome": "blocked",
                          "reasons": ["no such state dir"]}))
        return 2
    if not key_file:
        print(json.dumps({"outcome": "blocked", "reasons": [
            "resume needs --key-file, the supervisor-held runner key"]}))
        return 2
    claimed = []
    failed = []
    seq = Sequencer(state_dir)
    for name in sorted(os.listdir(state_dir)):
        if not (name.startswith("queue-") and name.endswith(".json")):
            continue
        with open(os.path.join(state_dir, name), "r",
                  encoding="utf-8") as handle:
            queue_record = json.load(handle)
        test_id = queue_record["test"]["test_id"]
        launch_name = "launch-%s.json" % test_id
        if os.path.exists(os.path.join(state_dir, launch_name)):
            continue
        if not isinstance(queue_record.get("spec"), dict):
            failed.append({"test_id": test_id,
                           "reason": "queue record carries no spec"})
            continue
        launch, error = launch_from_runner(state_dir, seq,
                                           queue_record, key_file)
        if launch is None:
            failed.append({"test_id": test_id, "reason": error})
            continue
        claimed.append({"queue_id": queue_record["queue_id"],
                        "test_id": test_id,
                        "queue_seq": queue_record["seq"],
                        "launch_seq": launch["seq"],
                        "run_id": launch["run_id"],
                        "run_log_ref": launch["run_log_ref"],
                        "head": launch["head"],
                        "test_exit_code": launch["test_exit_code"],
                        "launch_file": launch_name})
    if not claimed:
        print(json.dumps({"outcome": "blocked",
                          "reasons": ["no unclaimed queued test could "
                                      "be executed"],
                          "failed": failed}))
        return 2
    print(json.dumps({"outcome": "claimed", "claimed": claimed,
                      "failed": failed}))
    return 0


def finalize(record, state_dir, simulate_crash=False, key_file=None,
             record_base_dir=None):
    os.makedirs(state_dir, exist_ok=True)
    controller = CONTROLLER.check_record(record,
                                         base_dir=record_base_dir)
    assembly = ASSEMBLY.check_record(record)
    goal = record.get("goal") or {}
    goal_met = goal.get("status") == "achieved" and \
        goal.get("acceptance_met") is True
    stop_proven = valid_stop_proven(record)
    actionable, actionable_why = next_test_actionable(record)

    blocking = []
    for source, verdict in (("controller", controller),
                            ("assembly", assembly)):
        for reason in verdict["reasons"]:
            if reason_code(reason) in ACTIONABLE_CODES:
                continue
            blocking.append("%s %s" % (source, reason))

    base = {"controller": controller, "assembly": assembly,
            "goal_met": goal_met, "valid_stop_proven": stop_proven}

    # Path 1: goal open, no proven stop, funded next test. Queue it
    # before any report leaves, unless other evidence already blocks.
    # A next test with no frozen spec, or a run with no supervisor
    # key file, blocks before anything is queued: neither can launch.
    if not goal_met and not stop_proven and actionable and not blocking:
        problem = spec_problem(record["next_test"])
        if problem:
            blocking.append("finalize: %s" % problem)
        elif not key_file:
            blocking.append(
                "finalize: no --key-file given, so the runner cannot "
                "seal the launch and the close blocks")
        else:
            result = queue_and_report(record, state_dir,
                                      simulate_crash, key_file)
            result.update(base)
            return result, (3 if simulate_crash else
                            0 if result["outcome"] == "queue_progress"
                            else 2)

    # Path 2: goal met or a proven stop, and both checkers accept the
    # record as recorded. Only here may a final report be written.
    if (goal_met or stop_proven) and controller["verdict"] == "accept" \
            and assembly["verdict"] == "accept":
        verification_text = ""
        if goal_met:
            try:
                receipt = verify_run.validate(state_dir, record, key_file)
            except (OSError, ValueError, KeyError, TypeError) as error:
                return dict(base, outcome="blocked", reasons=["verification: " + str(error)]), 2
            verification_text = (
                "Independent verification passed in %d attempt(s).\n"
                "Receipt: verification.json (%s)\nArtifact: %s\n"
                "Evidence: verification/\n" % (receipt["attempts"], receipt["recordHash"],
                                                 receipt["artifact_digest"]))
            for review in receipt["reviews"]:
                verification_text += "%s passed. %s\n" % (review["role"].capitalize(),
                                                          review["reason"])
            for path in sorted(receipt["evidence"]):
                if path.endswith((".json", ".png", ".webm")):
                    verification_text += "- [%s](verification/%s)\n" % (path, path)
        seq = Sequencer(state_dir)
        report_seq = seq.next()
        kind = "final" if goal_met else "blocked_report"
        report_text = (
            "Final report (%s)\n"
            "seq: %d\n"
            "Goal met: %s. Valid stop proven: %s.\n"
            "Both checkers accepted the runner-recorded evidence.\n"
            % (kind, report_seq, goal_met, stop_proven))
        name = "final-report.md"
        write_text_atomic(os.path.join(state_dir, name), report_text + verification_text)
        result = {"outcome": kind, "report_file": name,
                  "report_seq": report_seq}
        result.update(base)
        return result, 0

    # Path 3: blocked. No report file of any kind.
    if not goal_met and not stop_proven and not actionable:
        blocking.append("finalize: %s" % actionable_why)
    if goal_met or stop_proven:
        for source, verdict in (("controller", controller),
                                ("assembly", assembly)):
            if verdict["verdict"] != "accept":
                blocking.append("%s rejected the record" % source)
    if not blocking:
        blocking.append("finalize: no path applies")
    result = {"outcome": "blocked", "reasons": blocking}
    result.update(base)
    return result, 2


def pop_key_file(args):
    key_file = None
    rest = []
    i = 0
    while i < len(args):
        if args[i] == "--key-file" and i + 1 < len(args):
            key_file = args[i + 1]
            i += 2
        else:
            rest.append(args[i])
            i += 1
    return key_file, rest


def main(argv):
    args = list(argv[1:])
    key_file, args = pop_key_file(args)
    if args and args[0] == "--resume":
        if len(args) != 2:
            print(json.dumps({"outcome": "blocked", "reasons": [
                "usage: finalize_run.py --resume <state-dir> "
                "--key-file <key>"]}))
            return 2
        return resume(args[1], key_file)
    simulate_crash = "--simulate-crash-after-report" in args
    args = [a for a in args if a != "--simulate-crash-after-report"]
    if len(args) != 3 or args[1] != "--state-dir":
        print(json.dumps({"outcome": "blocked", "reasons": [
            "usage: finalize_run.py <run-record.json> "
            "--state-dir <dir> --key-file <key>"]}))
        return 2
    try:
        with open(args[0], "r", encoding="utf-8") as handle:
            record = json.load(handle)
    except (OSError, ValueError) as error:
        print(json.dumps({"outcome": "blocked", "reasons": [
            "cannot read record: %s" % error]}))
        return 2
    record_base_dir = os.path.dirname(os.path.abspath(args[0]))
    result, code = finalize(record, args[2], simulate_crash, key_file,
                            record_base_dir)
    print(json.dumps(result))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
