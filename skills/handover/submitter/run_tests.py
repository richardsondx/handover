#!/usr/bin/env python3
"""Run the Job 3 choke point suite.

Sections:
  1. Bundle replays and gate cases: the ten bundles in bundles/.
     Each bundle names a candidate by id, resolved from the
     detector test-cases.json, and a Lean source file, loaded here.
  2. Mapping fidelity: each Lean source maps to a candidate whose
     detector verdict and signals match the Job 2 candidate.
  3. F7 stub tests: the opaque-target runner in both directions,
     plus the honest not_run when Lean is absent.
  4. Type tests: ClearedForPR, the PR client boundary, the state
     machine.
  5. Zero-network test: no network imports in the choke point code.
  6. Receipt completeness: every receipt carries all required
     fields, and the detector version is 0.1.0 whenever the detector
     ran.

Exit 0 only when every test passes. Writes test-results.json next
to this file. Receipts go to receipts/ next to this file, cleared
at the start of each run.
"""

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from submitter import (  # noqa: E402
    ClearedForPR, CompletionStateMachine, RecordingPRClient, submit,
    load_detector)
from lean_map import map_source  # noqa: E402
from f7 import opaque_variant, run_f7  # noqa: E402

BUNDLES_DIR = HERE / "bundles"
LEAN_DIR = HERE / "lean"
TESTS_DIR = HERE / "tests"
RECEIPTS_DIR = HERE / "receipts"
RESULTS_PATH = HERE / "test-results.json"

REQUIRED_RECEIPT_FIELDS = [
    "receipt_version", "submitter_version", "detector_version",
    "problem_id", "problem_class", "lease_id", "formal_check",
    "detector", "substance", "f7_dynamic", "mapping", "decision",
    "reasons", "pr_call", "bundle_digest", "timestamp",
    "completion_state",
]

def resolve_detector_files():
    """Find the detector module and its test cases.

    Prefers the repo copy (skills/handover/detector), falls back to
    the Job 2 run folder copy.
    """
    candidates = [
        Path.home() / "workspace" / "handover-repo" / "skills"
        / "handover" / "detector",
        Path.home() / "workspace" / "handover-erdos-job2-detector-2026-11-28",
    ]
    for base in candidates:
        detector = base / "detector.py"
        cases = base / "test-cases.json"
        if detector.is_file() and cases.is_file():
            return detector, cases
    raise SystemExit("detector files not found in repo or Job 2 folder")


def load_cases(cases_path):
    with open(cases_path) as handle:
        data = json.load(handle)
    return {case["id"]: case for case in data["cases"]}


def check_receipt(receipt, detector_ran):
    """Every required field present; detector version exact when run."""
    missing = [f for f in REQUIRED_RECEIPT_FIELDS if f not in receipt]
    if missing:
        return False, "missing receipt fields: %s" % ",".join(missing)
    if detector_ran and receipt.get("detector_version") != "0.1.0":
        return False, "detector version is %r, expected 0.1.0" % (
            receipt.get("detector_version"),)
    return True, ""


def run_bundle_tests(cases, detector_path):
    """Section 1: the ten bundles through submit()."""
    results = []
    if RECEIPTS_DIR.exists():
        shutil.rmtree(RECEIPTS_DIR)
    RECEIPTS_DIR.mkdir(parents=True)
    receipt_paths = []
    for bundle_path in sorted(BUNDLES_DIR.glob("*.json")):
        with open(bundle_path) as handle:
            bundle = json.load(handle)
        name = bundle_path.stem
        candidate = cases.get(bundle.get("candidate_id"))
        if candidate is None:
            results.append((name, False,
                            "candidate %s not found"
                            % bundle.get("candidate_id")))
            continue
        bundle = dict(bundle)
        bundle["candidate"] = candidate
        lean_file = bundle.get("lean_source_file")
        if lean_file:
            bundle["lean_source"] = (LEAN_DIR / Path(lean_file).name
                                     ).read_text(encoding="utf-8")
        client = RecordingPRClient()
        try:
            record, receipt_path = submit(
                bundle, client, RECEIPTS_DIR,
                detector_path=str(detector_path))
        except Exception as exc:  # noqa: BLE001 - a crash is a failure
            results.append((name, False, "submit raised %r" % (exc,)))
            continue
        receipt_paths.append(str(receipt_path))
        problems = []
        if record["decision"] != bundle["expected_decision"]:
            problems.append("decision %s != expected %s" % (
                record["decision"], bundle["expected_decision"]))
        if set(record["reasons"]) != set(bundle["expected_reasons"]):
            problems.append("reasons %s != expected %s" % (
                sorted(record["reasons"]),
                sorted(bundle["expected_reasons"])))
        if len(client.calls) != bundle["expected_pr_calls"]:
            problems.append("pr calls %d != expected %d" % (
                len(client.calls), bundle["expected_pr_calls"]))
        with open(receipt_path) as handle:
            receipt = json.load(handle)
        detail = record["checks"].get("detector", {}).get("detail")
        detector_ran = isinstance(detail, dict) and "verdict" in detail
        ok, why = check_receipt(receipt, detector_ran)
        if not ok:
            problems.append(why)
        f7 = receipt.get("f7_dynamic") or {}
        if bundle.get("lean_source_file") and \
                f7.get("status") != "not_run":
            problems.append("f7 status %s, expected not_run "
                            "(Lean is absent here)" % f7.get("status"))
        if bundle.get("lean_source_file") and \
                f7.get("reason") != "lean_not_found":
            problems.append("f7 reason %s, expected lean_not_found"
                            % f7.get("reason"))
        passed = not problems
        results.append((name, passed, "; ".join(problems)))
        mark = "PASS" if passed else "FAIL"
        print(f"{mark} bundle {name:22s} {record['decision']:6s} "
              f"reasons {sorted(record['reasons'])} "
              f"pr {len(client.calls)}")
    # Every bundle must leave its own receipt file on disk. Ten
    # bundles that share a problem id and a decision in the same
    # second used to overwrite each other (V-1).
    written = sorted(p.name for p in RECEIPTS_DIR.glob("*.json"))
    distinct = len(set(receipt_paths))
    passed = len(written) == len(receipt_paths) == 10 and distinct == 10 \
        and all(Path(p).is_file() for p in receipt_paths)
    results.append(("receipts-one-per-bundle", passed,
                    "files=%d distinct=%d" % (len(written), distinct)))
    print(f"{'PASS' if passed else 'FAIL'} receipts one per bundle: "
          f"{len(written)} files, {distinct} distinct")
    return results


def run_mapping_tests(cases, detector):
    """Section 2: Lean source maps to the same detector verdict."""
    expectations = [
        ("erdos142.lean", "K-142", "f_k", "reject",
         {"S-ENUM-1", "S-ENUM-2", "S-NOADD-1"}),
        ("erdos500.lean", "K-500", "K4Count.value", "reject",
         {"S-ENUM-1", "S-ENUM-3"}),
        ("genuine.lean", "G-CLOSED", "answer500", "accept", set()),
    ]
    results = []
    for filename, case_id, answer_def, verdict, signals in expectations:
        source = (LEAN_DIR / filename).read_text(encoding="utf-8")
        context = dict(cases[case_id])
        context["answer_def"] = answer_def
        try:
            mapped, mapping = map_source(source, context)
        except Exception as exc:  # noqa: BLE001 - a crash is a failure
            results.append(("map-" + filename, False,
                            "map_source raised %r" % (exc,)))
            continue
        problems = []
        if not mapping["mapped"]:
            problems.append("mapping reports not mapped: %s"
                            % mapping["blocking_unmapped"])
        outcome = detector.scan(mapped)
        got_signals = {s["id"] for s in outcome["signals"]}
        if outcome["verdict"] != verdict:
            problems.append("verdict %s != expected %s" % (
                outcome["verdict"], verdict))
        if got_signals != signals:
            problems.append("signals %s != expected %s" % (
                sorted(got_signals), sorted(signals)))
        passed = not problems
        results.append(("map-" + filename, passed, "; ".join(problems)))
        mark = "PASS" if passed else "FAIL"
        print(f"{mark} map {filename:16s} {outcome['verdict']:6s} "
              f"{sorted(got_signals)}")
    # Unmappable source must report not mapped.
    source = (LEAN_DIR / "unmappable.lean").read_text(encoding="utf-8")
    context = dict(cases["G-CLOSED"])
    context["answer_def"] = "mystery"
    _mapped, mapping = map_source(source, context)
    passed = not mapping["mapped"] and "mystery" in mapping[
        "blocking_unmapped"]
    results.append(("map-unmappable", passed,
                    "" if passed else "mapping reports mapped"))
    print(f"{'PASS' if passed else 'FAIL'} map unmappable.lean "
          f"mapped={mapping['mapped']}")
    return results


def run_f7_tests():
    """Section 3: the opaque-target runner, stub-tested."""
    results = []
    source = (LEAN_DIR / "erdos142.lean").read_text(encoding="utf-8")
    for script in ("stub_lean.sh", "stub_lean_always_pass.sh"):
        os.chmod(TESTS_DIR / script, 0o755)
    variant, error = opaque_variant(source, "f_k")
    problems = []
    if error is not None:
        problems.append("opaque_variant error: %s" % error)
    else:
        if "opaque f_k" not in variant:
            problems.append("variant has no opaque declaration")
        if "Real.log" in variant:
            problems.append("variant still holds the answer body")
        if "theorem erdos_142" not in variant:
            problems.append("variant lost the theorem")
    passed = not problems
    results.append(("f7-variant-text", passed, "; ".join(problems)))
    print(f"{'PASS' if passed else 'FAIL'} f7 variant text")

    outcome = run_f7(source, "f_k",
                     lean_bin=str(TESTS_DIR / "stub_lean.sh"))
    passed = outcome["status"] == "suspicious" and \
        outcome["original_exit"] == 0 and outcome["variant_exit"] == 1
    results.append(("f7-stub-suspicious", passed, str(outcome)))
    print(f"{'PASS' if passed else 'FAIL'} f7 stub suspicious: "
          f"{outcome['status']}")

    outcome = run_f7(source, "f_k",
                     lean_bin=str(TESTS_DIR / "stub_lean_always_pass.sh"))
    passed = outcome["status"] == "genuine" and \
        outcome["original_exit"] == 0 and outcome["variant_exit"] == 0
    results.append(("f7-stub-genuine", passed, str(outcome)))
    print(f"{'PASS' if passed else 'FAIL'} f7 stub genuine: "
          f"{outcome['status']}")

    outcome = run_f7(source, "f_k", lean_bin="/nonexistent/lean")
    passed = outcome["status"] == "not_run" and \
        outcome["reason"] == "lean_not_found"
    results.append(("f7-no-lean", passed, str(outcome)))
    print(f"{'PASS' if passed else 'FAIL'} f7 no lean: "
          f"{outcome['status']}")

    _variant, error = opaque_variant(source, "no_such_def")
    passed = error == "target_not_found"
    results.append(("f7-target-missing", passed, str(error)))
    print(f"{'PASS' if passed else 'FAIL'} f7 target missing")
    return results


def run_type_tests():
    """Section 4: ClearedForPR, the PR client boundary, the ladder."""
    results = []

    def attempt(name, fn, expect_raise):
        try:
            fn()
        except (ValueError, TypeError) as exc:
            passed = expect_raise
            detail = "raised %s" % type(exc).__name__
        except Exception as exc:  # noqa: BLE001 - wrong error is a failure
            passed = False
            detail = "wrong error %r" % (exc,)
        else:
            passed = not expect_raise
            detail = "no error" if expect_raise else "ok"
        results.append((name, passed, detail))
        print(f"{'PASS' if passed else 'FAIL'} type {name}: {detail}")

    attempt("cleared-from-block-raises",
            lambda: ClearedForPR({"decision": "BLOCK"}, {}), True)
    cleared = ClearedForPR({"decision": "SUBMIT"}, {"problem_id": "x"})
    attempt("cleared-from-submit-ok",
            lambda: ClearedForPR({"decision": "SUBMIT"},
                                 {"problem_id": "x"}), False)
    client = RecordingPRClient()
    attempt("pr-client-refuses-raw-dict",
            lambda: client.create_pr({"problem_id": "x"}, {"decision": "SUBMIT"}),
            True)
    client.create_pr({"problem_id": "x",
                      "pr_target": {"repo": "r", "base": "main"}}, cleared)
    passed = len(client.calls) == 1
    results.append(("pr-client-accepts-cleared", passed,
                    "calls=%d" % len(client.calls)))
    print(f"{'PASS' if passed else 'FAIL'} type pr-client-accepts-cleared")

    machine = CompletionStateMachine()
    attempt("ladder-skip-raises",
            lambda: machine.transition("accepted_by_platform", {}), True)
    attempt("ladder-submit-no-evidence-raises",
            lambda: machine.transition("submitted", {}), True)
    machine.transition("submitted", {"receipt_decision": "SUBMIT",
                                     "pr_call": True})
    attempt("ladder-accept-no-evidence-raises",
            lambda: machine.transition("accepted_by_platform", {}), True)
    machine.transition("accepted_by_platform", {"platform": "accepted"})
    machine.transition("merged", {"platform": "merged"})
    passed = machine.state == "merged" and machine.claim("merged")
    results.append(("ladder-happy-path", passed, machine.state))
    print(f"{'PASS' if passed else 'FAIL'} type ladder-happy-path")
    attempt("ladder-claim-unobserved-raises",
            lambda: CompletionStateMachine().claim("merged"), True)
    return results


def run_network_test():
    """Section 5: no network imports in the choke point code.

    Only real import statements count. The words appear in
    docstrings that say the code does not use them.
    """
    import re
    problems = []
    for filename in ("submitter.py", "lean_map.py", "f7.py"):
        text = (HERE / filename).read_text(encoding="utf-8")
        imported = re.findall(
            r"^\s*(?:import|from)\s+([a-zA-Z_][a-zA-Z0-9_.]*)",
            text, re.M)
        top = {name.split(".")[0] for name in imported}
        for bad in ("socket", "urllib", "requests", "http"):
            if bad in top:
                problems.append("%s imports %s" % (filename, bad))
        if filename in ("submitter.py", "lean_map.py") and \
                "subprocess" in top:
            problems.append("%s imports subprocess" % filename)
        for bad in ("eval(", "exec("):
            if bad in text:
                problems.append("%s contains %r" % (filename, bad))
    passed = not problems
    print(f"{'PASS' if passed else 'FAIL'} zero-network: "
          f"{'; '.join(problems) or 'clean'}")
    return [("zero-network", passed, "; ".join(problems))]


def main():
    detector_path, cases_path = resolve_detector_files()
    cases = load_cases(cases_path)
    detector = load_detector(str(detector_path))
    all_results = []
    all_results.extend(run_bundle_tests(cases, detector_path))
    all_results.extend(run_mapping_tests(cases, detector))
    all_results.extend(run_f7_tests())
    all_results.extend(run_type_tests())
    all_results.extend(run_network_test())
    total = len(all_results)
    passed = sum(1 for _name, ok, _why in all_results if ok)
    print(f"total: {passed}/{total} tests pass")
    with open(RESULTS_PATH, "w") as handle:
        json.dump({
            "detector_version": "0.1.0",
            "submitter_version": "0.1.0",
            "results": [{"name": name, "passed": ok, "detail": why}
                        for name, ok, why in all_results],
            "total_passed": passed,
            "total": total,
        }, handle, indent=2)
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
