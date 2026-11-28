#!/usr/bin/env python3
"""Single submission choke point.

Every outward submission passes through submit(). It returns a
decision (SUBMIT or BLOCK) and writes a receipt for every decision,
pass or block. The PR client is called only when the decision is
SUBMIT, and only with a ClearedForPR object. Nothing else in this
file can open a PR.

Two-key gate: Key 1 is the formal check pass. Key 2 is the
independent substance review Approved, by a reviewer who is not the
solver, with a non-null result. One key alone never submits.

Checks, in order, all recorded in the receipt:
  1. bundle valid (T1, T2)
  2. lease present, well-formed, active (A4)
  3. formal key (Lean pass, axioms in the allowlist, no sorry/admit)
  4. Lean term mapping, then the detector scan (L1 to L4)
  5. substance key (A5, S2)
  6. F7 dynamic half, when Lean is available
  7. receipt, then the PR call only on SUBMIT (A6)

Degraded mode never submits. A null reviewer blocks by default.
A missing lease blocks. The detector is v0.1.0, loaded from the
repo copy at skills/handover/detector/detector.py unless a path is
given. That file was read in full before any test ran it.

Version 0.2.0 (Job 4): lease expiry is enforced, a missing or
unusable PR client blocks instead of crashing, and a failed PR call
fails closed by rewriting the receipt to BLOCK. The real GitHub PR
client lives in pr_client.py and is only ever reached with a
ClearedForPR object.

Stdlib only. No network calls, no GitHub token, no subprocess.
The only subprocess use in this package is f7.py, which invokes the
lean binary for the opaque-target test.
"""

import hashlib
import importlib.util
import json
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

SUBMITTER_VERSION = "0.2.0"
RECEIPT_VERSION = "1.1"
AXIOM_ALLOWLIST = {"propext", "Classical.choice", "Quot.sound"}
PROBLEM_CLASSES = {"QuestionValue", "ProofOnly", "Definition"}
STATE_LADDER = ["verified_locally", "submitted", "accepted_by_platform",
                "merged"]

try:
    from lean_map import map_source
    from f7 import run_f7
except ImportError:  # pragma: no cover - repo layout fallback
    def _load_local(name):
        spec = importlib.util.spec_from_file_location(
            name, Path(__file__).resolve().parent / (name + ".py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    map_source = _load_local("lean_map").map_source
    run_f7 = _load_local("f7").run_f7


class DetectorUnavailable(Exception):
    """Raised when the detector cannot be loaded."""


def default_detector_path():
    """Locate the detector: repo layout first, same dir second."""
    here = Path(__file__).resolve().parent
    candidates = [
        here.parent / "detector" / "detector.py",
        here / "detector.py",
    ]
    for path in candidates:
        if path.is_file():
            return path
    return candidates[0]


def load_detector(detector_path=None):
    """Load the detector module from a file path. Returns the module."""
    path = Path(detector_path) if detector_path else default_detector_path()
    if not path.is_file():
        raise DetectorUnavailable("detector not found at %s" % path)
    spec = importlib.util.spec_from_file_location("tautology_detector", path)
    if spec is None or spec.loader is None:
        raise DetectorUnavailable("cannot load detector at %s" % path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _canonical_digest(bundle):
    blob = json.dumps(bundle, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, default=str).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


@dataclass
class SubmissionReceipt:
    """The receipt struct (T2). One is written for every decision."""
    problem_id: str
    problem_class: str
    lease_id: str
    formal_check: dict
    detector: dict
    substance: dict
    f7_dynamic: dict
    mapping: dict
    decision: str
    reasons: list
    pr_call: object
    bundle_digest: str
    timestamp: str
    receipt_version: str = RECEIPT_VERSION
    submitter_version: str = SUBMITTER_VERSION
    detector_version: str = ""
    completion_state: str = "verified_locally"
    pr_attempt: object = None

    def __post_init__(self):
        if self.problem_class not in PROBLEM_CLASSES:
            raise ValueError("unknown problem class %r" % self.problem_class)
        if self.decision not in ("SUBMIT", "BLOCK"):
            raise ValueError("unknown decision %r" % self.decision)
        if not isinstance(self.detector_version, str):
            raise ValueError("detector version must be a string")
        if self.completion_state not in STATE_LADDER:
            raise ValueError("unknown state %r" % self.completion_state)

    def to_dict(self):
        return {
            "receipt_version": self.receipt_version,
            "submitter_version": self.submitter_version,
            "detector_version": self.detector_version,
            "problem_id": self.problem_id,
            "problem_class": self.problem_class,
            "lease_id": self.lease_id,
            "formal_check": self.formal_check,
            "detector": self.detector,
            "substance": self.substance,
            "f7_dynamic": self.f7_dynamic,
            "mapping": self.mapping,
            "decision": self.decision,
            "reasons": self.reasons,
            "pr_call": self.pr_call,
            "bundle_digest": self.bundle_digest,
            "timestamp": self.timestamp,
            "completion_state": self.completion_state,
            "pr_attempt": self.pr_attempt,
        }


class ClearedForPR:
    """The type passed to the PR client (T3).

    Only constructible from a SUBMIT decision. A blocked decision
    raises here, at the type boundary, before any network call.
    """

    def __init__(self, decision_record, bundle):
        if not isinstance(decision_record, dict) or \
                decision_record.get("decision") != "SUBMIT":
            raise ValueError(
                "ClearedForPR requires a SUBMIT decision, got %r"
                % (decision_record.get("decision")
                   if isinstance(decision_record, dict) else None))
        self.decision = decision_record
        self.bundle = bundle


class RecordingPRClient:
    """A PR client that records calls and makes no network call.

    It accepts only ClearedForPR objects. Anything else raises
    before anything is recorded.
    """

    def __init__(self):
        self.calls = []

    def create_pr(self, bundle, cleared):
        if not isinstance(cleared, ClearedForPR):
            raise TypeError(
                "PR client accepts only ClearedForPR, got %s"
                % type(cleared).__name__)
        call = {
            "recorded": True,
            "problem_id": bundle.get("problem_id"),
            "repo": (bundle.get("pr_target") or {}).get("repo"),
            "base": (bundle.get("pr_target") or {}).get("base"),
            "pr_number": "RECORDED-%d" % (len(self.calls) + 1),
        }
        self.calls.append(call)
        return call


class CompletionStateMachine:
    """The completion-state ladder as a state machine (T4).

    verified_locally -> submitted -> accepted_by_platform -> merged.
    Each transition needs its evidence. A local pass never counts as
    a submission, an acceptance, or a merge.
    """

    def __init__(self, state="verified_locally"):
        if state not in STATE_LADDER:
            raise ValueError("unknown state %r" % state)
        self.state = state

    def transition(self, target, evidence):
        if target not in STATE_LADDER:
            raise ValueError("unknown state %r" % target)
        current_index = STATE_LADDER.index(self.state)
        target_index = STATE_LADDER.index(target)
        if target_index != current_index + 1:
            raise ValueError(
                "cannot move from %s to %s, ladder moves one step"
                % (self.state, target))
        if target == "submitted":
            if not isinstance(evidence, dict) or \
                    evidence.get("receipt_decision") != "SUBMIT" or \
                    not evidence.get("pr_call"):
                raise ValueError(
                    "submitted needs a SUBMIT receipt and a PR call")
        elif target == "accepted_by_platform":
            if not isinstance(evidence, dict) or \
                    evidence.get("platform") != "accepted":
                raise ValueError(
                    "accepted needs platform acceptance evidence")
        elif target == "merged":
            if not isinstance(evidence, dict) or \
                    evidence.get("platform") != "merged":
                raise ValueError("merged needs platform merge evidence")
        self.state = target
        return self.state

    def claim(self, state):
        """True when the state was observed, else raises."""
        if state not in STATE_LADDER:
            raise ValueError("unknown state %r" % state)
        if STATE_LADDER.index(state) > STATE_LADDER.index(self.state):
            raise ValueError(
                "state %s not observed, current state is %s"
                % (state, self.state))
        return True


def _validate_bundle(bundle):
    """Return a list of invalid-bundle reasons, empty when valid."""
    errors = []
    if not isinstance(bundle, dict):
        return ["invalid_bundle"]
    if not isinstance(bundle.get("problem_id"), str) or \
            not bundle.get("problem_id"):
        errors.append("invalid_bundle")
    problem_class = bundle.get("problem_class")
    if problem_class not in PROBLEM_CLASSES:
        errors.append("invalid_bundle")
    if problem_class == "QuestionValue":
        if not bundle.get("answer_symbol") or \
                not isinstance(bundle.get("answer_symbol"), str):
            errors.append("invalid_bundle")
        if not bundle.get("target_symbol") or \
                not isinstance(bundle.get("target_symbol"), str):
            errors.append("invalid_bundle")
    if not isinstance(bundle.get("solver_id"), str) or \
            not bundle.get("solver_id"):
        errors.append("invalid_bundle")
    if bundle.get("candidate") is None and not bundle.get("lean_source"):
        errors.append("invalid_bundle")
    return errors


def _parse_expires(value):
    """Parse an ISO 8601 timestamp. Returns (datetime, True) or (None, False)."""
    if not isinstance(value, str):
        return None, False
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None, False
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed, True


def _check_lease(bundle):
    """Return (status, reason or None, lease_id)."""
    lease = bundle.get("lease")
    if lease is None:
        return "block", "lease_missing", None
    if not isinstance(lease, dict):
        return "block", "lease_missing", None
    lease_id = lease.get("id")
    if not lease_id or not isinstance(lease_id, str):
        return "block", "lease_id_missing", None
    try:
        uuid.UUID(lease_id)
    except (ValueError, AttributeError, TypeError):
        return "block", "lease_id_malformed", lease_id
    if lease.get("active") is not True:
        return "block", "lease_inactive", lease_id
    if "expires_at" in lease and lease.get("expires_at") is not None:
        expires, ok = _parse_expires(lease.get("expires_at"))
        if not ok:
            return "block", "lease_expires_malformed", lease_id
        if expires <= datetime.now(timezone.utc):
            return "block", "lease_expired", lease_id
    return "pass", None, lease_id


def _check_formal(bundle):
    """Return (status, reasons)."""
    formal = bundle.get("formal_check") or {}
    reasons = []
    if formal.get("result") != "pass":
        reasons.append("formal_fail")
    if formal.get("sorry"):
        reasons.append("sorry_present")
    if formal.get("admit"):
        reasons.append("admit_present")
    for axiom in formal.get("axioms") or []:
        if axiom not in AXIOM_ALLOWLIST:
            reasons.append("axiom_outside_allowlist:%s" % axiom)
    if reasons:
        return "block", reasons
    return "pass", []


def _check_substance(bundle):
    """Return (status, reason or None)."""
    review = bundle.get("substance_review")
    if review is None:
        return "block", "reviewer_null"
    verdict = review.get("verdict")
    if verdict is None:
        return "block", "reviewer_null"
    if verdict == "Rejected":
        return "block", "substance_rejected"
    if verdict == "Unclear":
        return "block", "needs_human"
    if verdict != "Approved":
        return "block", "reviewer_null"
    reviewer_id = review.get("reviewer_id")
    if not reviewer_id or not isinstance(reviewer_id, str):
        return "block", "reviewer_missing"
    if reviewer_id == bundle.get("solver_id"):
        return "block", "reviewer_is_solver"
    return "pass", None


def submit(bundle, pr_client, receipt_dir, detector_path=None,
           lean_bin="lean"):
    """Run one submission bundle through the choke point.

    Returns (decision_record, receipt_path). The receipt is written
    before any PR call. The PR client is called only on SUBMIT.
    """
    receipt_dir = Path(receipt_dir)
    receipt_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).isoformat(timespec="microseconds")
    checks = {}
    reasons = []
    problem_id = bundle.get("problem_id") if isinstance(bundle, dict) \
        else "unknown"
    problem_class = bundle.get("problem_class") \
        if isinstance(bundle, dict) else "unknown"

    # 1. Bundle valid.
    bundle_errors = _validate_bundle(bundle)
    if bundle_errors:
        checks["bundle_valid"] = {"status": "block",
                                  "detail": bundle_errors}
        reasons.extend(bundle_errors)
        return _finish(bundle, pr_client, receipt_dir, timestamp, checks,
                       reasons, detector_version="", lease_id=None,
                       formal={}, detector={}, substance={},
                       f7_dynamic={"status": "not_applicable",
                                   "reason": "bundle_invalid"},
                       mapping={"status": "not_applicable",
                                "reason": "bundle_invalid"},
                       decision="BLOCK")

    # PR client guard. A missing or unusable PR client blocks with a
    # receipt instead of crashing after a receipt is written. Missing
    # infrastructure never becomes a submission.
    if pr_client is None or not callable(
            getattr(pr_client, "create_pr", None)):
        checks["pr_client"] = {"status": "block",
                               "detail": "pr_client_unavailable"}
        reasons.append("pr_client_unavailable")
        return _finish(bundle, pr_client, receipt_dir, timestamp, checks,
                       reasons, detector_version="", lease_id=None,
                       formal=bundle.get("formal_check") or {},
                       detector={}, substance={},
                       f7_dynamic={"status": "not_applicable",
                                   "reason": "pr_client_unavailable"},
                       mapping={"status": "not_applicable",
                                "reason": "pr_client_unavailable"},
                       decision="BLOCK")

    # State machine: a bundle already past verified_locally is not
    # submitted again.
    machine = CompletionStateMachine(
        bundle.get("current_state") or "verified_locally")
    if machine.state != "verified_locally":
        checks["state"] = {"status": "block",
                           "detail": "already_" + machine.state}
        reasons.append("already_submitted")
        return _finish(bundle, pr_client, receipt_dir, timestamp, checks,
                       reasons, detector_version="", lease_id=None,
                       formal=bundle.get("formal_check") or {},
                       detector={}, substance={},
                       f7_dynamic={"status": "not_applicable",
                                   "reason": "already_submitted"},
                       mapping={"status": "not_applicable",
                                "reason": "already_submitted"},
                       decision="BLOCK")

    # 2. Lease.
    lease_status, lease_reason, lease_id = _check_lease(bundle)
    checks["lease"] = {"status": lease_status,
                       "detail": lease_reason or "active lease"}
    if lease_status == "block":
        reasons.append(lease_reason)

    # 3. Formal key.
    formal_status, formal_reasons = _check_formal(bundle)
    checks["formal"] = {"status": formal_status,
                        "detail": formal_reasons or "formal pass"}
    reasons.extend(formal_reasons)

    # 4. Mapping, then detector. The detector runs on the mapped
    # candidate when Lean source is present, else on the supplied
    # candidate. A mismatch between the two blocks.
    lean_source = bundle.get("lean_source")
    candidate = bundle.get("candidate")
    detector_version = ""
    detector_result = {"verdict": "not_run", "signals": []}
    mapping_report = {"status": "not_applicable", "reason": "no_lean_source"}
    mapping_fidelity = None
    if lean_source:
        context = dict(candidate or {})
        context["id"] = problem_id
        context["answer_def"] = bundle.get("answer_def")
        try:
            mapped, mapping = map_source(lean_source, context)
            mapping_report = {"status": "mapped" if mapping["mapped"]
                              else "incomplete",
                              "answer_def": mapping["answer_def"],
                              "blocking_unmapped":
                                  mapping["blocking_unmapped"],
                              "defs_unmapped": mapping["defs_unmapped"],
                              "source_target_consts":
                                  mapping["source_target_consts"]}
            if not mapping["mapped"]:
                checks["mapping"] = {"status": "block",
                                     "detail": mapping_report}
                reasons.append("mapping_incomplete")
                candidate_for_scan = None
            else:
                checks["mapping"] = {"status": "pass",
                                     "detail": mapping_report}
                candidate_for_scan = mapped
        except Exception as exc:  # noqa: BLE001 - mapping must fail closed
            mapping_report = {"status": "incomplete",
                              "reason": "mapping_error: %s" % exc}
            checks["mapping"] = {"status": "block",
                                 "detail": mapping_report}
            reasons.append("mapping_incomplete")
            candidate_for_scan = None
    else:
        checks["mapping"] = {"status": "not_applicable",
                             "detail": mapping_report}
        candidate_for_scan = candidate

    if candidate_for_scan is not None:
        try:
            detector = load_detector(detector_path)
            detector_version = getattr(detector, "DETECTOR_VERSION", "")
            result = detector.scan(candidate_for_scan)
            detector_result = {
                "verdict": result["verdict"],
                "signals": [s["id"] for s in result["signals"]],
                "detail": result["signals"],
            }
            if result["verdict"] == "reject":
                checks["detector"] = {"status": "block",
                                      "detail": detector_result}
                for signal in result["signals"]:
                    reasons.append("tautology:%s" % signal["id"])
            else:
                checks["detector"] = {"status": "pass",
                                      "detail": detector_result}
            if lean_source and candidate is not None:
                cross = detector.scan(candidate)
                mapping_fidelity = {
                    "mapped_verdict": result["verdict"],
                    "supplied_verdict": cross["verdict"],
                    "mapped_signals": [s["id"] for s in result["signals"]],
                    "supplied_signals":
                        [s["id"] for s in cross["signals"]],
                }
                if cross["verdict"] != result["verdict"]:
                    checks["mapping_fidelity"] = {
                        "status": "block", "detail": mapping_fidelity}
                    reasons.append("mapping_mismatch")
                else:
                    checks["mapping_fidelity"] = {
                        "status": "pass", "detail": mapping_fidelity}
        except DetectorUnavailable:
            checks["detector"] = {"status": "block",
                                  "detail": "detector_unavailable"}
            reasons.append("detector_unavailable")
    else:
        checks["detector"] = {"status": "block",
                              "detail": "no candidate to scan"}
        if "mapping_incomplete" not in reasons:
            reasons.append("mapping_incomplete")

    # 5. Substance key.
    substance_status, substance_reason = _check_substance(bundle)
    checks["substance"] = {"status": substance_status,
                           "detail": substance_reason or "Approved"}
    if substance_status == "block":
        reasons.append(substance_reason)

    # 6. F7 dynamic half.
    f7_result = {"status": "not_applicable",
                 "reason": "no_lean_source"}
    if lean_source and bundle.get("answer_def"):
        f7_result = run_f7(lean_source, bundle["answer_def"],
                           lean_bin=lean_bin)
        if f7_result["status"] == "suspicious":
            checks["f7_dynamic"] = {"status": "block", "detail": f7_result}
            reasons.append("f7_suspicious")
        elif f7_result["status"] == "error":
            checks["f7_dynamic"] = {"status": "block", "detail": f7_result}
            reasons.append("f7_error")
        else:
            checks["f7_dynamic"] = {"status": f7_result["status"],
                                    "detail": f7_result}
    else:
        checks["f7_dynamic"] = {"status": "not_applicable",
                                "detail": f7_result}

    decision = "SUBMIT" if not reasons else "BLOCK"
    record, receipt_path = _finish(
        bundle, pr_client, receipt_dir, timestamp, checks, reasons,
        detector_version=detector_version,
        lease_id=lease_id,
        formal=bundle.get("formal_check") or {},
        detector=detector_result,
        substance={"verdict": (bundle.get("substance_review") or {}).get(
            "verdict"),
                   "reviewer_id": (bundle.get("substance_review") or {}).get(
                       "reviewer_id")},
        f7_dynamic=f7_result,
        mapping=mapping_report,
        decision=decision)
    record["mapping_fidelity"] = mapping_fidelity
    if decision == "SUBMIT":
        try:
            cleared = ClearedForPR(record, bundle)
        except (ValueError, TypeError) as exc:
            return _block_after_submit(
                record, receipt_path, "clearance_failed", str(exc))
        try:
            pr_call = pr_client.create_pr(bundle, cleared)
        except (ValueError, TypeError) as exc:
            return _block_after_submit(
                record, receipt_path, "pr_target_incomplete", str(exc))
        except Exception as exc:  # noqa: BLE001 - any PR failure fails closed
            return _block_after_submit(
                record, receipt_path, "pr_call_failed",
                type(exc).__name__)
        record["pr_call"] = pr_call
        machine.transition("submitted", {
            "receipt_decision": "SUBMIT", "pr_call": True})
        record["completion_state"] = machine.state
        _rewrite_receipt_pr_call(receipt_path, pr_call, machine.state)
    return record, receipt_path


def _block_after_submit(record, receipt_path, reason, detail):
    """Rewrite a SUBMIT receipt to BLOCK after a failed PR step.

    The receipt on disk is updated first, then the returned record,
    so the file and the record agree: BLOCK, the new reason, no PR
    call, completion_state verified_locally. The state machine never
    transitions. A failed PR call never leaves a SUBMIT receipt
    behind. The file is also renamed from _SUBMIT_ to _BLOCK_ so the
    filename never claims a submission the content denies.
    """
    path = Path(receipt_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    reasons = list(data.get("reasons") or [])
    if reason not in reasons:
        reasons.append(reason)
    data["decision"] = "BLOCK"
    data["reasons"] = reasons
    data["pr_call"] = None
    data["completion_state"] = "verified_locally"
    data["pr_attempt"] = {"status": "failed", "reason": reason,
                          "detail": detail}
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    new_path = path.with_name(path.name.replace("_SUBMIT_", "_BLOCK_"))
    if new_path != path:
        path.rename(new_path)
        path = new_path
    record["decision"] = "BLOCK"
    record["reasons"] = reasons
    record["pr_call"] = None
    record["completion_state"] = "verified_locally"
    record["receipt"] = data
    record["receipt_path"] = str(path)
    record.setdefault("checks", {})["pr_call"] = {
        "status": "block", "detail": detail}
    return record, path


def _finish(bundle, pr_client, receipt_dir, timestamp, checks, reasons,
            detector_version, lease_id, formal, detector, substance,
            f7_dynamic, mapping, decision):
    """Build the decision record and write the receipt."""
    problem_id = bundle.get("problem_id") if isinstance(bundle, dict) \
        else "unknown"
    problem_class = bundle.get("problem_class") \
        if isinstance(bundle, dict) else "unknown"
    receipt = SubmissionReceipt(
        problem_id=problem_id if isinstance(problem_id, str) else "unknown",
        problem_class=problem_class
        if problem_class in PROBLEM_CLASSES else "QuestionValue",
        lease_id=lease_id or "",
        formal_check=formal,
        detector=detector,
        substance=substance,
        f7_dynamic=f7_dynamic,
        mapping=mapping,
        decision=decision,
        reasons=list(reasons),
        pr_call=None,
        bundle_digest=_canonical_digest(
            bundle if isinstance(bundle, dict) else {}),
        timestamp=timestamp,
        detector_version=detector_version,
        completion_state="verified_locally",
    )
    safe_id = "".join(c if c.isalnum() or c in "._-" else "_"
                      for c in str(receipt.problem_id))
    stamp = timestamp.replace(":", "").replace("+", "p").replace(".", "u")
    receipt_path = Path(receipt_dir) / ("%s_%s_%s_%s.json" % (
        safe_id, decision, stamp, receipt.bundle_digest[:8]))
    receipt_path.write_text(json.dumps(receipt.to_dict(), indent=2),
                            encoding="utf-8")
    record = {
        "decision": decision,
        "reasons": list(reasons),
        "checks": checks,
        "receipt": receipt.to_dict(),
        "pr_call": None,
        "completion_state": "verified_locally",
        "receipt_path": str(receipt_path),
    }
    return record, receipt_path


def _rewrite_receipt_pr_call(receipt_path, pr_call, state):
    """Update the written receipt with the PR call and new state."""
    path = Path(receipt_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["pr_call"] = pr_call
    data["completion_state"] = state
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
