#!/usr/bin/env python3
"""finalize_run: the single close path for a Handover run (v10).

The coordinator cannot close a run on its own prose. Every close goes
through this module, which:

  1. reads one run record in the union schema of the run-controller
     checker and the assembly-gate checker, plus finalize fields:
       goal: {"status", "acceptance_met"}        (controller schema)
       next_test: {"test_id", "cost", "authorized", "branches"} or null
       budget_remaining: number                  (both schemas)
       time_seconds, cost, attempts              (run-level evidence)
       stop: null or a controller stop record    (controller schema)
  2. runs BOTH checkers' check_record functions on the record,
  3. decides one of three outcomes:
       queue_progress: the goal is open, no valid stop is proven, and
         the next test is authorized and inside budget. The runner
         first writes a durable queue record, then a progress report,
         then a launch receipt, in that order, each with a sequence
         number from one shared counter.
       final: the goal is met, or a valid stop is proven, and both
         checkers accept. A final report is written.
       blocked: anything else. Exit code 2, no report file of any
         kind, and a JSON verdict on stdout naming the reasons.
  4. with --resume <state-dir>, a fresh process claims a queued test
     that has no launch receipt yet (for example after a crash that
     followed the progress report) and writes the launch receipt.

The decision keys only on record structure: goal status, stop
evidence, authorization, cost against budget, and evidence
completeness. It holds no goal name and no field term.

Usage:
  python3 finalize_run.py <run-record.json> --state-dir <dir>
  python3 finalize_run.py --resume <state-dir>
Exit 0 on queue_progress or final, 2 on blocked, 3 on a simulated
crash requested with --simulate-crash-after-report (proof use only).
Standard library only.
"""

import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STOP_KINDS = ("hard_cap", "permission_required", "no_viable_tests")
# Controller reasons that record the exact condition this runner
# exists to repair: the run tried to close or return control while a
# funded next test had not started. They do not block the queue path;
# the queue path is their remedy. Every other rejection blocks.
ACTIONABLE_CODES = {"SECOND_NOT_STARTED", "EARLY_RETURN",
                    "FINAL_WITHOUT_GOAL"}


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


def queue_and_report(record, state_dir, simulate_crash):
    """Queue first, progress report second, launch receipt third."""
    seq = Sequencer(state_dir)
    nxt = record["next_test"]
    queue_id = "q-%s" % nxt["test_id"]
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
        "branches": nxt.get("branches") or [],
        "budget_remaining": record.get("budget_remaining"),
        "waits_for_user": False,
        "depends_on_report_delivery": False,
    }
    queue_path = os.path.join(state_dir, "queue-%s.json" % nxt["test_id"])
    write_json_atomic(queue_path, queue_record)

    # Runner-recorded candidate: the queued test now carries the
    # queue_id as its start proof, and the closure is a progress
    # update, never a final reply.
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
                  "user_messages_before_start": 0})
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

    launch = write_launch_receipt(state_dir, seq, queue_id,
                                  nxt["test_id"])
    entry["launch_receipt"] = launch["launch_receipt"]
    candidate_path = os.path.join(state_dir, "runner-record.json")
    write_json_atomic(candidate_path, candidate)
    controller_after = CONTROLLER.check_record(candidate)
    return {"outcome": "queue_progress", "queue_id": queue_id,
            "queue_seq": queue_seq, "report_seq": report_seq,
            "launch_seq": launch["seq"],
            "queue_file": os.path.basename(queue_path),
            "report_file": os.path.basename(report_path),
            "launch_file": launch["file"],
            "runner_record": os.path.basename(candidate_path),
            "controller_after_queue": controller_after}


def write_launch_receipt(state_dir, seq, queue_id, test_id):
    launch_seq = seq.next()
    receipt = "receipt-%s-%d" % (test_id, launch_seq)
    payload = {"seq": launch_seq, "queue_id": queue_id,
               "test_id": test_id, "launch_receipt": receipt,
               "state": "launched"}
    name = "launch-%s.json" % test_id
    write_json_atomic(os.path.join(state_dir, name), payload)
    payload["file"] = name
    return payload


def resume(state_dir):
    """Claim a durable queued test that has no launch receipt yet."""
    if not os.path.isdir(state_dir):
        print(json.dumps({"outcome": "blocked",
                          "reasons": ["no such state dir"]}))
        return 2
    claimed = []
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
        launch = write_launch_receipt(state_dir, seq,
                                      queue_record["queue_id"], test_id)
        claimed.append({"queue_id": queue_record["queue_id"],
                        "test_id": test_id,
                        "queue_seq": queue_record["seq"],
                        "launch_seq": launch["seq"],
                        "launch_file": launch_name})
    if not claimed:
        print(json.dumps({"outcome": "blocked",
                          "reasons": ["no unclaimed queued test found"]}))
        return 2
    print(json.dumps({"outcome": "claimed", "claimed": claimed}))
    return 0


def finalize(record, state_dir, simulate_crash=False):
    os.makedirs(state_dir, exist_ok=True)
    controller = CONTROLLER.check_record(record)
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
    if not goal_met and not stop_proven and actionable and not blocking:
        result = queue_and_report(record, state_dir, simulate_crash)
        result.update(base)
        return result, (3 if simulate_crash else 0)

    # Path 2: goal met or a proven stop, and both checkers accept the
    # record as recorded. Only here may a final report be written.
    if (goal_met or stop_proven) and controller["verdict"] == "accept" \
            and assembly["verdict"] == "accept":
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
        write_text_atomic(os.path.join(state_dir, name), report_text)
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


def main(argv):
    args = list(argv[1:])
    if args and args[0] == "--resume":
        if len(args) != 2:
            print(json.dumps({"outcome": "blocked", "reasons": [
                "usage: finalize_run.py --resume <state-dir>"]}))
            return 2
        return resume(args[1])
    simulate_crash = "--simulate-crash-after-report" in args
    args = [a for a in args if a != "--simulate-crash-after-report"]
    if len(args) != 3 or args[1] != "--state-dir":
        print(json.dumps({"outcome": "blocked", "reasons": [
            "usage: finalize_run.py <run-record.json> "
            "--state-dir <dir>"]}))
        return 2
    try:
        with open(args[0], "r", encoding="utf-8") as handle:
            record = json.load(handle)
    except (OSError, ValueError) as error:
        print(json.dumps({"outcome": "blocked", "reasons": [
            "cannot read record: %s" % error]}))
        return 2
    result, code = finalize(record, args[2], simulate_crash)
    print(json.dumps(result))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
