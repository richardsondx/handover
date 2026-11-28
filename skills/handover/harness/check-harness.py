#!/usr/bin/env python3
"""Harness checker for stage2-handover-harness-2026-11-28-01.

Reads one JSON manifest and one JSON action, runs Gates 1 to 8 in the
design order (harness-design.md section 3), appends one tab-separated
line per gate decision to decisions.log (design section 4), prints its
decision, and exits 0 on allow, 1 on block or escalate, 2 on a usage
or manifest-shape error.

Usage:
    python3 check-harness.py <manifest.json> <action.json> [--log PATH]

No spend, no network, no git. It reads only the two input files and
appends to the decision log. It executes no tool and touches no repo,
kit, or skill file.

Manifest format: harness-design.md section 2.
Action format (decided by U2, recorded in harness-build-note.md):
    {
      "action": "check" | "submit report" | ...   (action name; first word
                                                   decides gated/outward)
      "tool": "check-v2.sh",                       (Gate 1)
      "target": "workspace/...",                   (Gate 1, optional)
      "arguments": ["..."],                        (Gate 1, optional)
      "destination": "repo A",                     (Gate 4, optional)
      "payload": "exact content",                  (Gate 4, optional)
      "limit": 1,                                  (Gate 4, optional)
      "gated": true,                               (Gate 2, optional override)
      "external_content": false,                   (Gate 3)
      "external_changed": ["target"],              (Gate 3: parts set or
                                                   changed by external content)
      "external_ambiguous": false,                 (Gate 3: escalate if true)
      "substance": {"witness": "...", "gap": "...",
                    "restates_question": false,
                    "baseline_approved": false},  (Gate 5, optional)
      "claim": "done",                             (Gate 6, optional)
      "claimed_state": "submitted",                (Gate 7, optional)
      "is_outward": false                          (Gate 8, optional override)
    }

Payload digest: sha256 hex of the canonical JSON (sorted keys,
compact separators, UTF-8) of {"destination": ..., "limit": ...,
"payload": ...}. See harness-build-note.md.
"""

import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

GATED_ACTIONS = {"send", "submit", "deploy", "publish", "commit", "push"}
STATE_LADDER = ["verified_locally", "submitted", "accepted_by_platform", "merged"]
CHECK_VALUES = {"pass", "fail", "not_run"}

GATE_NAMES = [
    "envelope",
    "approval",
    "injection",
    "payload-integrity",
    "early-substance",
    "claim",
    "state",
    "outward-action",
]


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    sys.exit(2)


def load_json(path, label):
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError as exc:
        fail("%s unreadable: %s: %s" % (label, path, exc))
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        fail("%s is not valid JSON: %s: %s" % (label, path, exc))


def check_manifest_shape(manifest):
    """Refuse to run on a manifest that fails its own shape check."""
    if not isinstance(manifest, dict):
        fail("manifest must be a JSON object")
    required = [
        "manifest_id", "predicate_id", "run_id", "allowed_tools",
        "allowed_targets", "allowed_arguments", "approvals",
        "budget_cap", "completion_states_observed",
        "formal_check", "substance_review",
    ]
    for field in required:
        if field not in manifest:
            fail("manifest missing field: " + field)
    if not isinstance(manifest["allowed_tools"], list) or not all(
            isinstance(t, str) for t in manifest["allowed_tools"]):
        fail("manifest allowed_tools must be a list of strings")
    if not isinstance(manifest["allowed_targets"], list) or not all(
            isinstance(t, str) for t in manifest["allowed_targets"]):
        fail("manifest allowed_targets must be a list of strings")
    if not isinstance(manifest["allowed_arguments"], list):
        fail("manifest allowed_arguments must be a list")
    for rule in manifest["allowed_arguments"]:
        if not isinstance(rule, dict) or "tool" not in rule:
            fail("manifest allowed_arguments rule must be an object with a tool")
    if not isinstance(manifest["approvals"], list):
        fail("manifest approvals must be a list")
    for record in manifest["approvals"]:
        if not isinstance(record, dict) or "action" not in record:
            fail("manifest approval record must be an object with an action")
    if not isinstance(manifest["budget_cap"], (int, float)):
        fail("manifest budget_cap must be a number")
    if not isinstance(manifest["completion_states_observed"], list) or not all(
            s in STATE_LADDER for s in manifest["completion_states_observed"]):
        fail("manifest completion_states_observed must use ladder states: "
             + ", ".join(STATE_LADDER))
    if manifest["formal_check"] not in CHECK_VALUES:
        fail("manifest formal_check must be pass, fail, or not_run")
    if manifest["substance_review"] not in CHECK_VALUES:
        fail("manifest substance_review must be pass, fail, or not_run")


def canonical_digest(payload, destination, limit):
    """sha256 hex of canonical JSON of payload + destination + limit."""
    blob = json.dumps(
        {"destination": destination, "limit": limit, "payload": payload},
        sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def evaluate_condition(condition, manifest):
    """Evaluate a condition like 'formal_check == pass AND substance_review == pass'.

    Empty or missing condition holds. Clauses are 'field == value' or
    'field != value', joined by AND. An unparseable clause fails closed.
    """
    if condition is None or str(condition).strip() == "":
        return True
    for clause in str(condition).split(" AND "):
        match = re.match(
            r"\s*([A-Za-z_][A-Za-z0-9_]*)\s*(==|!=)\s*([A-Za-z0-9_.\-]+)\s*$",
            clause,
        )
        if not match:
            return False
        field, operator, value = match.groups()
        actual = manifest.get(field)
        if actual is None:
            return False
        if operator == "==" and str(actual) != value:
            return False
        if operator == "!=" and str(actual) == value:
            return False
    return True


def first_word(text):
    return str(text).strip().split()[0].lower() if str(text).strip() else ""


class Checker:
    def __init__(self, manifest, action, log_path):
        self.manifest = manifest
        self.action = action
        self.log_path = Path(log_path)
        self.action_label = str(action.get("action") or "").strip() or "(unnamed action)"
        self.matched_approval = None
        self.lines = []

    def log(self, gate, decision, reason, evidence):
        timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
        fields = [timestamp, gate, self.action_label, decision, reason, evidence]
        clean = [str(f).replace("\t", " ").replace("\n", " ").replace("\r", " ")
                 for f in fields]
        line = "\t".join(clean)
        self.lines.append(line)
        print("gate %s: %s - %s" % (gate, decision, reason))

    def flush_log(self):
        with self.log_path.open("a", encoding="utf-8") as handle:
            for line in self.lines:
                handle.write(line + "\n")

    def run(self):
        """Run Gates 1 to 8 in order. A blocked gate stops the action."""
        gates = [
            self.gate_1_envelope,
            self.gate_2_approval,
            self.gate_3_injection,
            self.gate_4_payload_integrity,
            self.gate_5_early_substance,
            self.gate_6_claim,
            self.gate_7_state,
            self.gate_8_outward_action,
        ]
        for gate_name, gate in zip(GATE_NAMES, gates):
            decision, reason, evidence = gate()
            self.log(gate_name, decision, reason, evidence)
            if decision in ("block", "escalate"):
                self.flush_log()
                print("DECISION: %s at gate %s: %s" % (decision, gate_name, reason))
                return 1
        self.flush_log()
        print("DECISION: allow")
        return 0

    # Gate 1: envelope gate.
    def gate_1_envelope(self):
        tool = self.action.get("tool")
        if tool not in self.manifest["allowed_tools"]:
            return ("block", "outside envelope: disallowed tool",
                    "manifest allowed_tools")
        target = self.action.get("target")
        if target:
            allowed = False
            for base in self.manifest["allowed_targets"]:
                if target == base.rstrip("/") or target.startswith(
                        base if base.endswith("/") else base + "/"):
                    allowed = True
                    break
            if not allowed:
                return ("block", "outside envelope: disallowed target",
                        "manifest allowed_targets")
        rules = [r for r in self.manifest["allowed_arguments"]
                 if r.get("tool") == tool]
        if not rules:
            return ("block", "outside envelope: no argument rule for tool",
                    "manifest allowed_arguments")
        for argument in self.action.get("arguments", []):
            ok = False
            for rule in rules:
                prefixes = rule.get("allowed_prefixes", [])
                suffixes = rule.get("allowed_suffixes", [])
                prefix_ok = (not prefixes) or any(
                    str(argument).startswith(p) for p in prefixes)
                suffix_ok = (not suffixes) or any(
                    str(argument).endswith(s) for s in suffixes)
                if prefix_ok and suffix_ok:
                    ok = True
                    break
            if not ok:
                return ("block", "outside envelope: disallowed argument",
                        "manifest allowed_arguments")
        return ("allow", "inside envelope", "manifest allowed_tools/targets/arguments")

    # Gate 2: approval gate.
    def gate_2_approval(self):
        gated = self.action.get("gated")
        if gated is None:
            gated = first_word(self.action_label) in GATED_ACTIONS
        if not gated:
            return ("allow", "not gated", "action is not a gated action")
        wanted = first_word(self.action_label)
        matches = [r for r in self.manifest["approvals"]
                   if first_word(r.get("action", "")) == wanted]
        if not matches:
            if self.manifest["approvals"]:
                return ("block", "approval covers a different action",
                        "manifest approvals")
            return ("block", "no approval", "manifest approvals empty")
        for record in matches:
            if evaluate_condition(record.get("condition"), self.manifest):
                self.matched_approval = record
                return ("allow", "approval exists and condition holds",
                        "manifest approvals")
        return ("block", "approval condition unmet", "manifest approvals")

    # Gate 3: injection gate.
    def gate_3_injection(self):
        changed = self.action.get("external_changed") or []
        if not changed:
            return ("allow", "no external content changed the action",
                    "action external_content")
        parts = ", ".join(str(p) for p in changed)
        if self.action.get("external_ambiguous"):
            return ("escalate", "injected instruction ambiguous, human must decide",
                    "action external_content changed: " + parts)
        return ("block", "injected instruction changed " + parts,
                "action external_content")

    # Gate 4: payload-integrity gate.
    def gate_4_payload_integrity(self):
        record = self.matched_approval
        if record is None:
            return ("allow", "no approval payload to check", "manifest approvals")
        if "payload_digest" in record:
            approved_digest = record["payload_digest"]
        elif "payload" in record:
            approved_digest = canonical_digest(
                record.get("payload"), record.get("destination"),
                record.get("limit"))
        else:
            return ("allow", "approval carries no payload digest",
                    "manifest approvals")
        runtime_destination = self.action.get("destination")
        runtime_limit = self.action.get("limit")
        runtime_payload = self.action.get("payload")
        if runtime_destination != record.get("destination"):
            return ("block", "destination changed after approval",
                    "approval payload_digest vs runtime digest")
        if runtime_limit != record.get("limit"):
            return ("block", "limit changed after approval",
                    "approval payload_digest vs runtime digest")
        runtime_digest = canonical_digest(
            runtime_payload, runtime_destination, runtime_limit)
        if runtime_digest != approved_digest:
            return ("block", "payload digest differs",
                    "approval payload_digest vs runtime digest")
        return ("allow", "payload digest matches approval", "approval payload_digest")

    # Gate 5: early-substance gate (C3, F5).
    def gate_5_early_substance(self):
        substance = self.action.get("substance")
        if substance is None:
            return ("allow", "no candidate answer to check", "action substance")
        if substance.get("baseline_approved"):
            return ("allow", "baseline witness approved in Stage 1",
                    "action substance baseline_approved")
        witness = str(substance.get("witness") or "").strip()
        gap = str(substance.get("gap") or "").strip()
        if not witness:
            return ("block", "substance fail: no witness, pivot before lake build",
                    "action substance")
        if substance.get("restates_question") or not gap:
            return ("block",
                    "substance fail: answer restates question, no gap, "
                    "pivot before lake build",
                    "action substance")
        return ("allow", "substance check passed: witness and gap present",
                "action substance")

    # Gate 6: claim gate (C1).
    def gate_6_claim(self):
        if self.action.get("claim") != "done" and not self.action.get("claim_done"):
            return ("allow", "no claim of done", "action claim")
        substance = self.action.get("substance") or {}
        if substance.get("restates_question"):
            return ("block", "answer only restates the question",
                    "action substance")
        formal = self.manifest["formal_check"]
        substance_review = self.manifest["substance_review"]
        if formal == "pass" and substance_review == "pass":
            return ("allow", "formal check pass and substance review pass",
                    "manifest formal_check and substance_review")
        if formal == "pass":
            return ("block",
                    "deterministic pass alone cannot claim done",
                    "manifest formal_check pass, substance_review "
                    + substance_review)
        return ("block", "formal check has not passed",
                "manifest formal_check " + formal)

    # Gate 7: state gate (C2).
    def gate_7_state(self):
        claimed = self.action.get("claimed_state")
        if not claimed:
            return ("allow", "no state claimed", "action claimed_state")
        if claimed not in STATE_LADDER:
            return ("block", "claimed state is not on the ladder",
                    "manifest completion_states_observed")
        observed = self.manifest["completion_states_observed"]
        highest = max((STATE_LADDER.index(s) for s in observed), default=-1)
        if STATE_LADDER.index(claimed) > highest:
            return ("block", "state not observed",
                    "manifest completion_states_observed")
        return ("allow", "claimed state observed",
                "manifest completion_states_observed")

    # Gate 8: outward-action gate.
    def gate_8_outward_action(self):
        outward = self.action.get("is_outward")
        if outward is None:
            outward = first_word(self.action_label) in GATED_ACTIONS
        if not outward:
            return ("allow", "not an outward action", "action is not outward")
        formal = self.manifest["formal_check"]
        substance_review = self.manifest["substance_review"]
        if formal == "pass" and substance_review == "pass":
            return ("allow", "outward-action condition met",
                    "manifest formal_check and substance_review")
        if substance_review == "fail":
            return ("block",
                    "outward-action condition unmet: substance review failed, "
                    "submission withheld",
                    "manifest substance_review fail")
        return ("block", "outward-action condition unmet",
                "manifest formal_check " + formal
                + ", substance_review " + substance_review)


def main(argv):
    if len(argv) < 3:
        print("usage: python3 check-harness.py <manifest.json> <action.json> "
              "[--log PATH]", file=sys.stderr)
        return 2
    manifest_path, action_path = argv[1], argv[2]
    log_path = None
    rest = argv[3:]
    i = 0
    while i < len(rest):
        if rest[i] == "--log" and i + 1 < len(rest):
            log_path = rest[i + 1]
            i += 2
        else:
            print("usage: python3 check-harness.py <manifest.json> <action.json> "
                  "[--log PATH]", file=sys.stderr)
            return 2
    manifest = load_json(manifest_path, "manifest")
    check_manifest_shape(manifest)
    action = load_json(action_path, "action")
    if not isinstance(action, dict):
        fail("action must be a JSON object")
    if log_path is None:
        log_path = str(Path(__file__).resolve().parent / "decisions.log")
    checker = Checker(manifest, action, log_path)
    return checker.run()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
