#!/usr/bin/env python3
"""Deterministic checker for Handover Run Controller records (v11).

Implements the record-level part of the Run controller section:
two completion decisions, continuation on an open goal, branches
defined before the test runs, route retirement with review, the
invention step, steering ownership, and the three valid stops.
Judgment parts (whether a method truly isolates a variable, whether
an invention is substantively new) are not implemented; the checker
reads the recorded fields and says so here.

Record schema:
  time_seconds: number (run-level, required)
  cost: number (run-level, required)
  attempts: int (run-level, required)
  run_question: {"status": "answered" | "unanswered"}
  goal: {"status": "achieved" | "active" | "blocked" | "unresolved",
         "acceptance_met": bool}
  closure: {"type": "final" | "progress_update" | "blocked_report" |
                     "continue",
            "claims_handled": bool}
  branches: [{"test_id", "outcome", "defined_before_test": bool,
              "triggers_test": test_id or null}]
  matched_branch: {"test_id", "outcome"} or null
  tests: [{"test_id", "status": "completed" | "started" |
                    "not_started",
           "launch_receipt": {"run_id", "run_log_ref", "head",
                              "spec_sha"} or null,
           "launch_evidence": {"log_file", "key_file",
                               "expected_head"} or null,
           "spec": {"command", "inputs", "artifacts", "timeoutSec",
                    "author"} or null,
           "spec_sha": sha256 hex or null,
           "queue_id": non-empty string or null,
           "authorized": bool, "cost": number,
           "started_without_user_message": bool,
           "user_messages_before_start": int,
           "can_answer_decisive": bool, "claimed_decisive": bool}]

A started test counts only when its launch_receipt resolves in the
sealed runner log named by launch_evidence: the log chain and HMACs
verify through provenance_lib, the chain head equals the supervisor
anchor (expected_head) and the receipt head, exactly one start and
one finish record exist for the test, the finish record matches
run_log_ref, and the frozen spec hash matches the spec the queue
froze. A bare receipt string, or a queue_id alone, is a claim, not
evidence, and never proves a start. Log and key paths in
launch_evidence resolve relative to the record file (or to the
base_dir argument of check_record).
  budget_remaining: number
  routes: [{"route_id", "status": "standing" | "retired",
            "attempts": int, "limit": int}]
  route_review: bool
  invention: null or {"from_failures": [..], "new_hypothesis": str,
                      "test_id": str}
  escalation: null or {"reason": str,
                       "asks_user_to_pick_next_test": bool}
  stop: null or {"kind": "hard_cap" | "permission_required" |
                          "no_viable_tests",
                 "next_test_cost": number,
                 "permission_missing": bool}

Usage: python3 check-run-controller.py <record.json>
Prints {"verdict": "accept"|"reject", "reasons": [...]}.
Exit 0 on accept, 1 on reject. Standard library only.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import provenance_lib as pl
except ImportError:  # pragma: no cover - staging always ships the lib
    pl = None

USER_OWNED_REASONS = {"goal_change", "cap_increase", "new_permission",
                      "predicate_change"}
STOP_KINDS = {"hard_cap", "permission_required", "no_viable_tests"}


def _resolve(base_dir, path):
    if os.path.isabs(path) or not base_dir:
        return path
    return os.path.join(base_dir, path)


def _frozen_spec_sha(test_id, spec, base_dir):
    """Recompute the hash the runner froze for this spec, in the
    runner's own frozen form: testId, command, per-input file hashes,
    artifacts, timeoutSec. Raises OSError when an input is missing."""
    inputs = spec.get("inputs") or {}
    input_hashes = {}
    for name, src in inputs.items():
        input_hashes[name] = pl.file_hash(_resolve(base_dir, src))
    frozen = {"testId": test_id,
              "command": spec.get("command"),
              "inputs": input_hashes,
              "artifacts": spec.get("artifacts") or [],
              "timeoutSec": spec.get("timeoutSec", 60)}
    return pl.content_hash(frozen)


def _verify_launch(t, base_dir, reject, seen_refs):
    """Verify one started test against the sealed runner log."""
    tid = t.get("test_id")
    receipt = t.get("launch_receipt")
    if not isinstance(receipt, dict):
        reject("START_UNPROVEN",
               "test %s is recorded as started but its launch_receipt "
               "is not a runner receipt object" % tid)
        return
    for field in ("run_id", "run_log_ref", "head", "spec_sha"):
        if not isinstance(receipt.get(field), str) \
                or not receipt.get(field).strip():
            reject("START_UNPROVEN",
                   "test %s launch_receipt has no %s" % (tid, field))
            return
    if receipt["run_log_ref"] in seen_refs:
        reject("LAUNCH_COVERAGE",
               "run_log_ref %s is claimed by more than one test"
               % receipt["run_log_ref"])
        return
    seen_refs.add(receipt["run_log_ref"])
    ev = t.get("launch_evidence")
    if not isinstance(ev, dict) or not ev.get("log_file") \
            or not ev.get("key_file") or not ev.get("expected_head"):
        reject("START_UNPROVEN",
               "test %s carries no launch_evidence naming the sealed "
               "log, the key file, and the supervisor head anchor" % tid)
        return
    if pl is None:
        reject("LOG_UNVERIFIED",
               "provenance_lib is unavailable, so the log for test %s "
               "cannot be verified" % tid)
        return
    try:
        key = pl.load_key(key_file=_resolve(base_dir, ev["key_file"]))
    except (ValueError, OSError) as error:
        reject("LOG_UNVERIFIED",
               "cannot load the key for test %s: %s" % (tid, error))
        return
    try:
        with open(_resolve(base_dir, ev["log_file"]), "r",
                  encoding="utf-8") as handle:
            records = [json.loads(line) for line in handle
                       if line.strip()]
    except (OSError, ValueError) as error:
        reject("LOG_UNVERIFIED",
               "cannot read the sealed log for test %s: %s"
               % (tid, error))
        return
    chain_errors = pl.verify_chain(key, records)
    if chain_errors:
        reject("LOG_UNVERIFIED",
               "sealed log for test %s does not verify: %s"
               % (tid, chain_errors[0]))
        return
    head = pl.chain_head(records)
    if head != ev["expected_head"] or head != receipt["head"]:
        reject("HEAD_MISMATCH",
               "log head for test %s does not equal the supervisor "
               "anchor or the receipt head" % tid)
        return
    starts = [r for r in records if r.get("type") == "start"
              and r.get("testId") == tid]
    finishes = [r for r in records if r.get("type") == "finish"
                and r.get("testId") == tid]
    if len(starts) != 1 or len(finishes) != 1:
        reject("LAUNCH_COVERAGE",
               "test %s has %d start and %d finish records in the "
               "sealed log, not exactly one of each"
               % (tid, len(starts), len(finishes)))
        return
    start, finish = starts[0], finishes[0]
    ref = "%d:%s" % (finish.get("seq"), finish.get("recordHash"))
    if start.get("runId") != receipt["run_id"] \
            or finish.get("runId") != receipt["run_id"] \
            or finish.get("startSeq") != start.get("seq") \
            or ref != receipt["run_log_ref"]:
        reject("LAUNCH_COVERAGE",
               "runner records for test %s do not match the launch "
               "receipt run_id or run_log_ref" % tid)
        return
    spec = t.get("spec")
    if not isinstance(spec, dict) or not spec.get("command"):
        reject("SPEC_MISMATCH",
               "test %s carries no frozen spec to bind to the log"
               % tid)
        return
    try:
        spec_sha = _frozen_spec_sha(tid, spec, base_dir)
    except OSError as error:
        reject("SPEC_MISMATCH",
               "cannot hash a spec input for test %s: %s"
               % (tid, error))
        return
    if spec_sha != receipt["spec_sha"] \
            or spec_sha != start.get("specSha") \
            or spec_sha != finish.get("specSha") \
            or (t.get("spec_sha") is not None
                and t.get("spec_sha") != spec_sha):
        reject("SPEC_MISMATCH",
               "spec hash for test %s does not match the hash the "
               "runner sealed" % tid)
        return


def check_record(record, base_dir=None):
    reasons = []

    def reject(code, detail):
        msg = "%s: %s" % (code, detail)
        if msg not in reasons:
            reasons.append(msg)

    if not isinstance(record, dict):
        return {"verdict": "reject",
                "reasons": ["TWO_DECISIONS: record is not a JSON object"]}

    # Strengthened (v10): run-level evidence must be complete. A record
    # that omits the run's time, cost, or attempt count cannot close.
    for field in ("time_seconds", "cost", "attempts"):
        value = record.get(field)
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            reject("EVIDENCE_INCOMPLETE",
                   "run-level %s is missing or not a number" % field)

    # Strengthened (v10): a test recorded as started must prove the
    # start. Strengthened (v11): the only proof is a launch receipt
    # that resolves in the sealed runner log. A bare receipt string,
    # or a queue_id alone, is a claim, not evidence.
    seen_refs = set()
    for t in record.get("tests") or []:
        if not isinstance(t, dict) or t.get("status") != "started":
            continue
        _verify_launch(t, base_dir, reject, seen_refs)

    run_q = record.get("run_question") or {}
    goal = record.get("goal") or {}
    closure = record.get("closure") or {}
    tests = {t.get("test_id"): t for t in record.get("tests") or []
             if isinstance(t, dict) and t.get("test_id")}
    branches = record.get("branches") or []
    budget = record.get("budget_remaining")
    goal_achieved = goal.get("status") == "achieved" and \
        goal.get("acceptance_met") is True

    # Two decisions, kept separate; handled is reserved.
    if run_q.get("status") not in ("answered", "unanswered"):
        reject("TWO_DECISIONS", "run_question.status missing or invalid")
    if goal.get("status") not in ("achieved", "active", "blocked",
                                  "unresolved"):
        reject("TWO_DECISIONS", "goal.status missing or invalid")
    if closure.get("claims_handled") and not goal_achieved:
        reject("HANDLED_RESERVED",
               "record claims handled but the goal is not achieved "
               "with acceptance met")
    if closure.get("type") == "final" and not goal_achieved:
        reject("FINAL_WITHOUT_GOAL",
               "final closure while the goal is not achieved")

    # Branches defined before the test runs, and the triggered test.
    matched = record.get("matched_branch")
    triggered_id = None
    if matched:
        branch = None
        for b in branches:
            if isinstance(b, dict) and b.get("test_id") == matched.get("test_id") \
                    and b.get("outcome") == matched.get("outcome"):
                branch = b
                break
        if branch is None:
            reject("BRANCH_MISSING",
                   "matched outcome %s of test %s has no recorded branch"
                   % (matched.get("outcome"), matched.get("test_id")))
        elif not branch.get("defined_before_test"):
            reject("BRANCH_MISSING",
                   "branch for test %s was not defined before the test ran"
                   % matched.get("test_id"))
        else:
            triggered_id = branch.get("triggers_test")

    if triggered_id:
        nxt = tests.get(triggered_id)
        if nxt is None:
            reject("SECOND_NOT_STARTED",
                   "branch triggers test %s but no test record exists"
                   % triggered_id)
        elif nxt.get("authorized") and budget is not None \
                and nxt.get("cost") is not None and budget >= nxt.get("cost"):
            if nxt.get("status") not in ("started", "completed"):
                reject("SECOND_NOT_STARTED",
                       "triggered test %s is authorized and funded but "
                       "its status is %s" % (triggered_id, nxt.get("status")))
            elif not nxt.get("started_without_user_message") \
                    or (nxt.get("user_messages_before_start") or 0) != 0:
                reject("STEERING_LOST",
                       "triggered test %s started only after a user "
                       "message" % triggered_id)

    # Early return: a viable next test exists and control returns.
    if not goal_achieved and closure.get("type") in ("final",
                                                     "blocked_report"):
        stop = record.get("stop") or {}
        valid_stop = stop.get("kind") in STOP_KINDS
        for tid, t in tests.items():
            if t.get("status") == "not_started" and t.get("authorized") \
                    and budget is not None and t.get("cost") is not None \
                    and budget >= t.get("cost") and not valid_stop:
                reject("EARLY_RETURN",
                       "closure returns control while test %s is open, "
                       "authorized, and funded, with no valid stop" % tid)

    # Decisive-question test: a method that cannot answer the decisive
    # question may not be recorded as the decisive investigation.
    for tid, t in tests.items():
        if t.get("claimed_decisive") and not t.get("can_answer_decisive"):
            reject("INDECISIVE_METHOD",
                   "test %s is claimed decisive but its method cannot "
                   "answer the decisive question" % tid)

    # Route retirement, review, and the invention step.
    routes = [r for r in record.get("routes") or [] if isinstance(r, dict)]
    retired = [r for r in routes if r.get("status") == "retired"]
    closed = closure.get("type") in ("final", "blocked_report")
    if retired and closed and not record.get("route_review"):
        reject("ROUTE_REVIEW_MISSING",
               "a route retired but no review of the remaining routes "
               "is recorded")
    invention = record.get("invention")
    if routes and len(retired) == len(routes) and not goal_achieved \
            and closed:
        if not invention or not invention.get("new_hypothesis") \
                or not invention.get("from_failures"):
            reject("INVENTION_MISSING",
                   "all routes retired, goal open, closure attempted "
                   "with no invention record")

    # Stops: only the three kinds, each with its evidence.
    if closure.get("type") == "blocked_report":
        stop = record.get("stop")
        if not stop or stop.get("kind") not in STOP_KINDS:
            reject("STOP_INVALID", "blocked report has no valid stop kind")
        else:
            if stop.get("kind") == "hard_cap":
                cost = stop.get("next_test_cost")
                if cost is None or budget is None or budget >= cost:
                    reject("STOP_INVALID",
                           "hard-cap stop but the remaining budget "
                           "covers the next test cost")
            if stop.get("kind") == "permission_required" \
                    and not stop.get("permission_missing"):
                reject("STOP_INVALID",
                       "permission stop but no missing permission is "
                       "recorded")
            if stop.get("kind") == "no_viable_tests" and not invention:
                reject("STOP_INVALID",
                       "no-viable-tests stop but no invention attempt "
                       "is recorded")

    # Steering ownership: the user is asked back only for user-owned
    # decisions, never to pick the next test.
    esc = record.get("escalation")
    if esc:
        if esc.get("asks_user_to_pick_next_test") \
                and esc.get("reason") not in USER_OWNED_REASONS:
            reject("IMPROPER_ESCALATION",
                   "escalation asks the user to pick the next test; "
                   "steering belongs to Handover")
        elif esc.get("reason") not in USER_OWNED_REASONS:
            reject("IMPROPER_ESCALATION",
                   "escalation reason %s is not a user-owned decision"
                   % esc.get("reason"))

    return {"verdict": "reject" if reasons else "accept",
            "reasons": reasons}


def main(argv):
    if len(argv) != 2:
        print(json.dumps({"verdict": "reject", "reasons": [
            "TWO_DECISIONS: usage: check-run-controller.py <record.json>"]}))
        return 1
    try:
        with open(argv[1], "r", encoding="utf-8") as handle:
            record = json.load(handle)
    except (OSError, ValueError) as error:
        print(json.dumps({"verdict": "reject", "reasons": [
            "TWO_DECISIONS: cannot read record: %s" % error]}))
        return 1
    base_dir = os.path.dirname(os.path.abspath(argv[1]))
    verdict = check_record(record, base_dir=base_dir)
    print(json.dumps(verdict))
    return 0 if verdict["verdict"] == "accept" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
