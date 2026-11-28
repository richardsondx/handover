#!/usr/bin/env python3
"""Run the detector over test-cases.json and report per-case results.

Also runs the rename probe: every const name, def name, target symbol,
and case id is renamed, and every verdict must stay the same. Quantifier
types are not renamed, because they carry the generality lattice the
fidelity gate reads. Ops, classes, and expected verdicts are not renamed.

Exit 0 only when every case matches its expected verdict and the probe
passes. Writes test-results.json next to this file.
"""

import copy
import json
import sys

from detector import scan

CASES_PATH = "test-cases.json"
RESULTS_PATH = "test-results.json"


def rename_identifiers(case):
    """Rename every name the detector could key on, consistently."""
    renamed = copy.deepcopy(case)
    renamed["id"] = "R-" + renamed["id"]
    if renamed.get("target_symbol"):
        renamed["target_symbol"] = "R-" + renamed["target_symbol"]
    renamed["constraint_preds"] = [
        "R-" + p for p in (renamed.get("constraint_preds") or [])
    ]
    renamed["defs"] = {
        "R-" + k: v for k, v in (renamed.get("defs") or {}).items()
    }

    def walk(node):
        if isinstance(node, dict):
            if node.get("op") == "const" and "name" in node:
                node["name"] = "R-" + node["name"]
            if node.get("op") == "def" and "name" in node:
                node["name"] = "R-" + node["name"]
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(renamed)
    return renamed


def main():
    with open(CASES_PATH) as f:
        data = json.load(f)
    cases = data["cases"]
    results = []
    failures = 0
    for case in cases:
        outcome = scan(case)
        signal_ids = [s["id"] for s in outcome["signals"]]
        passed = outcome["verdict"] == case["expected"]
        if not passed:
            failures += 1
        results.append({
            "id": case["id"],
            "class": case["class"],
            "expected": case["expected"],
            "verdict": outcome["verdict"],
            "signals": signal_ids,
            "passed": passed,
        })
        mark = "PASS" if passed else "FAIL"
        print(f"{mark} {case['id']:14s} {case['class']:14s} "
              f"expected {case['expected']:6s} got {outcome['verdict']:6s} {signal_ids}")

    # Rename probe: verdicts must not depend on names.
    probe_failures = 0
    for case in cases:
        renamed = rename_identifiers(case)
        outcome = scan(renamed)
        if outcome["verdict"] != case["expected"]:
            probe_failures += 1
            print(f"PROBE-FAIL {case['id']}: renamed verdict "
                  f"{outcome['verdict']} != expected {case['expected']}")
    probe_passed = probe_failures == 0
    print(f"rename probe: {'PASS' if probe_passed else 'FAIL'} "
          f"({len(cases)} cases renamed, {probe_failures} verdict changes)")

    holdout = [r for r in results if r["id"].startswith("H-")]
    holdout_passed = all(r["passed"] for r in holdout)
    print(f"hold-out set: {'PASS' if holdout_passed else 'FAIL'} "
          f"({sum(r['passed'] for r in holdout)}/{len(holdout)})")

    total_passed = sum(r["passed"] for r in results)
    print(f"total: {total_passed}/{len(results)} cases pass")
    with open(RESULTS_PATH, "w") as f:
        json.dump({
            "detector_version": data["detector_version"],
            "results": results,
            "rename_probe_passed": probe_passed,
            "holdout_passed": holdout_passed,
            "total_passed": total_passed,
            "total": len(results),
        }, f, indent=2)
    ok = failures == 0 and probe_passed
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
