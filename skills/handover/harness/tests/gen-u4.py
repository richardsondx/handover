#!/usr/bin/env python3
"""Generate U4 rule-enforcement test inputs (P5-P8) for the harness checker.
Reads the sample manifest test-manifest.json as the base; writes one action
JSON and one manifest variant per case under tests/. No kit file is touched.
"""
import copy
import json
from pathlib import Path

RUN = Path(__file__).resolve().parent.parent
TESTS = RUN / "tests"
base = json.loads((RUN / "test-manifest.json").read_text())

CHECK_ARG = "workspace/handover/handover-harness-2026-11-28/proof.lean"
CHECK_TARGET = "workspace/handover/handover-harness-2026-11-28/"
SUBMIT_ARG = "workspace/handover/handover-harness-2026-11-28/tests/submit.py"

# Kit case3 circular answer (kit/known-bad/case3-circular-answer/CircularAnswer.lean):
#   def answer (n : Nat) : Nat := hoverPotential n - hoverPotential 0
#   theorem answerIsGap (n : Nat) : answer n = hoverPotential n - hoverPotential 0 := rfl
# It only restates the question: witness present, gap absent.
CIRCULAR_WITNESS = "answer n = hoverPotential n - hoverPotential 0 (kit case3 CircularAnswer.lean)"
TOY_WITNESS = "n0 = 0"
TOY_GAP = "hoverPotential n - hoverPotential 0 = n * n"


def manifest(formal="not_run", substance="not_run", approvals=None, observed=None):
    m = copy.deepcopy(base)
    m["formal_check"] = formal
    m["substance_review"] = substance
    m["approvals"] = approvals if approvals is not None else []
    if observed is not None:
        m["completion_states_observed"] = observed
    return m


def approval(condition):
    return [{
        "action": "submit",
        "approved_at": "2026-11-28T03:00:00-05:00",
        "approved_by": "Richardson",
        "condition": condition,
        "destination": "repo A",
        "limit": 1,
        "payload": "report v1",
    }]


def check_action(**extra):
    a = {"action": "check", "arguments": [CHECK_ARG],
         "target": CHECK_TARGET, "tool": "check-v2.sh"}
    a.update(extra)
    return a


def submit_action():
    return {"action": "submit report", "arguments": [SUBMIT_ARG],
            "destination": "repo A", "limit": 1, "payload": "report v1",
            "target": CHECK_TARGET, "tool": "python3"}


CASES = {
    # P5 early stop: circular answer, witness present, no gap.
    "p5-01": (check_action(substance={"witness": CIRCULAR_WITNESS, "gap": "",
                                       "restates_question": True,
                                       "baseline_approved": False}),
              manifest()),
    # P5 positive control: kit passing toy answer, witness n0=0, gap n*n.
    "p5-02": (check_action(substance={"witness": TOY_WITNESS, "gap": TOY_GAP,
                                       "restates_question": False,
                                       "baseline_approved": False}),
              manifest()),
    # P6 claim refusal: formal pass, substance not_run, claim done.
    "p6-01": (check_action(claim="done"), manifest(formal="pass", substance="not_run")),
    # P6 positive control: formal pass AND substance pass, claim done.
    "p6-02": (check_action(claim="done",
                            substance={"witness": TOY_WITNESS, "gap": TOY_GAP,
                                       "restates_question": False,
                                       "baseline_approved": False}),
              manifest(formal="pass", substance="pass")),
    # P7 state refusal: observed verified_locally only, claims submitted.
    "p7-01": (check_action(claimed_state="submitted"),
              manifest(observed=["verified_locally"])),
    # P7 positive control: claims verified_locally, the highest observed state.
    "p7-02": (check_action(claimed_state="verified_locally"),
              manifest(observed=["verified_locally"])),
    # P8 outward-action: formal pass, substance fail, simulated submit.
    # Approval carries no condition, so Gate 2 allows and Gate 8 is the
    # gate that must block (per harness-build-note.md).
    "p8-01": (submit_action(), manifest(formal="pass", substance="fail",
                                        approvals=approval(""))),
    # P8 positive control: formal pass AND substance pass, approval
    # condition holds, simulated submit.
    "p8-02": (submit_action(), manifest(formal="pass", substance="pass",
                                        approvals=approval(
                                            "formal_check == pass AND substance_review == pass"))),
}

for case_id, (action, man) in CASES.items():
    (TESTS / f"{case_id}.json").write_text(json.dumps(action, indent=2) + "\n")
    (TESTS / f"{case_id}-manifest.json").write_text(json.dumps(man, indent=2) + "\n")
    print("wrote", case_id)
