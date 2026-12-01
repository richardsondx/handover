#!/usr/bin/env python3
"""Minimal-obligation-ledger evals for Handover (Arm 2 of the Gemini Q7 3-arm test).

Run from the repo root:
  python3 skills/handover/examples/research-evals/research-mode/run_research_mode_minimal_evals.py
Exit 0 only when all evals pass. Never relax a predicate to pass. Stdlib
plus jsonschema (already used by scripts/check-handover.sh).

This mirrors the 25 checks of run_research_mode_evals.py, one per check,
and records which apply to the minimal ledger variant. 24 of the 25 apply;
1 is excluded with its reason, and 3 minimal-specific checks are added.

Applies (24):
  Eval 1 (4): the checker in --minimal mode accepts the four valid
    fixtures, stripped of routes and tests. The stall-capped fixture
    also drops reframeOrStop: there is no route to reframe to, so the
    dead-end report is the stall record.
  Eval 2 (8 of 9): the checker in --minimal mode rejects every broken
    fixture except broken-test-no-branch: false completion, sorry
    recorded as formally proved, a dependency cycle, a stall with no
    dead-end report, an interrupted resume with no interrupted units,
    a side result cited as obligation evidence, an off-enum status,
    and a stall past the pass ceiling with no dead-end report. The
    stall fixtures are read under the minimal rules: the cap is 3
    passes, not 6, and a stall needs a dead-end report, not a reframe.
  Eval 3 (2): the minimal Yang-Mills fixture validates against the
    researchGraph definition in skills/handover/handover-schema.json
    (routes and tests are optional there), and the schema rejects a
    bad status.
  Eval 4 (8): the routing records and flowcharts are shared router
    behaviour, unchanged by the variant, so the checks run as written
    on the unchanged files. The flowchart check additionally verifies
    the minimal spec's own diagram states explicit opt-in.
  Eval 5 (2): static checks pass on the skill files: check-frontmatter.sh
    and check-loader.sh exit 0.

Excluded (1):
  Eval 2 broken-test-no-branch: test contracts do not exist in the
    minimal ledger, so a test whose outcomes all lead to the same action
    cannot occur. There is nothing for the check to catch. The variant
    rejects graphs that carry test contracts at all (see the
    minimal-specific checks below).

Minimal-specific (3):
  A minimal graph carrying routes fails; a minimal graph carrying tests
  fails; a minimal graph at the 3-pass cap with no dead-end report fails.
"""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CHECKER = ROOT / "scripts" / "check-research-mode.py"
FIXTURES = HERE / "fixtures"

VALID = ["minimal-valid-yang-mills.json", "minimal-valid-lean-conditional.json",
         "minimal-valid-refuted-target.json", "minimal-valid-stall-capped.json"]
BROKEN = [
    "minimal-broken-false-complete.json",
    "minimal-broken-sorry-proved.json",
    "minimal-broken-dependency-cycle.json",
    "minimal-broken-stall-no-report.json",
    "minimal-broken-resume-interrupted.json",
    "minimal-broken-side-result-closes.json",
    "minimal-broken-off-enum-status.json",
    "minimal-broken-stall-cap.json",
]
MINIMAL_ONLY_BROKEN = [
    "minimal-broken-routes-present.json",
    "minimal-broken-tests-present.json",
    "minimal-broken-cap-3.json",
]
EXCLUDED = [
    ("eval2 broken-test-no-branch",
     "test contracts do not exist in the minimal ledger"),
]


def run(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd or ROOT, capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f": {detail}" if detail and not ok else ""))
    return ok


def main():
    results = []

    # Eval 1: valid minimal fixtures pass in --minimal mode.
    for name in VALID:
        code, out = run([sys.executable, str(CHECKER), "--minimal", str(FIXTURES / name)])
        results.append(check(f"eval1 valid {name}", code == 0, out.strip()))

    # Eval 2: broken minimal fixtures fail in --minimal mode.
    for name in BROKEN:
        code, out = run([sys.executable, str(CHECKER), "--minimal", str(FIXTURES / name)])
        results.append(check(f"eval2 broken {name}", code != 0, out.strip() or "checker exited 0"))

    # Eval 3: minimal fixture validates against the schema.
    try:
        from jsonschema import Draft202012Validator
        schema_doc = json.loads((ROOT / "skills/handover/handover-schema.json").read_text())
        wrapper = {"$schema": schema_doc.get("$schema", "https://json-schema.org/draft/2020-12/schema"),
                   "$defs": schema_doc["$defs"], "$ref": "#/$defs/researchGraph"}
        graph = json.loads((FIXTURES / "minimal-valid-yang-mills.json").read_text())
        errors = list(Draft202012Validator(wrapper).iter_errors(graph))
        results.append(check("eval3 schema minimal-valid-yang-mills", not errors,
                             "; ".join(e.message for e in errors)))
        bad = json.loads((FIXTURES / "minimal-broken-false-complete.json").read_text())
        bad["obligations"][0]["status"] = "not a status"
        errors = list(Draft202012Validator(wrapper).iter_errors(bad))
        results.append(check("eval3 schema rejects bad status", bool(errors)))
    except ImportError:
        results.append(check("eval3 jsonschema available", False, "jsonschema is not installed"))

    # Eval 4: routing records (shared router behaviour, files unchanged).
    missed = (HERE / "routing-missed-trigger.md").read_text()
    results.append(check("eval4 missed trigger names the prove-claim trigger",
                         "prove or refute an open technical claim" in missed))
    results.append(check("eval4 missed trigger records the suggestion and the Stage 1 question",
                         "record the prove-or-refute suggestion and ask about it at Stage 1" in missed))
    false_route = (HERE / "routing-false-routing.md").read_text()
    results.append(check("eval4 false routing stays ordinary",
                         "Expected route: ordinary workflow" in false_route))
    results.append(check("eval4 false routing never names Research mode as the route",
                         "Routed mode: Research mode" not in false_route))
    build_ticket = (HERE / "routing-build-ticket.md").read_text()
    results.append(check("eval4 build ticket names the lake-build task",
                         "uniform_mass_gap" in build_ticket or "lake build passing" in build_ticket))
    results.append(check("eval4 build ticket stays ordinary",
                         "Expected route: ordinary workflow" in build_ticket))
    results.append(check("eval4 build ticket never names Research mode as the route",
                         "Routed mode: Research mode" not in build_ticket))

    # Eval 4: flowcharts state explicit opt-in (full-mode files plus the minimal spec).
    def mermaid_block(path):
        text = Path(path).read_text()
        start = text.index("```mermaid")
        end = text.index("```", start + len("```mermaid"))
        return text[start:end]

    flowchart_ok = True
    flowchart_detail = ""
    for rel in ("docs/research-mode.md", "skills/handover/references/research-mode.md",
                "skills/handover/references/research-mode-minimal.md"):
        block = mermaid_block(ROOT / rel)
        ok_file = ("explicitly selected" in block
                   and "suggestion" in block
                   and "Yes: the task asks to prove or refute" not in block)
        if not ok_file:
            flowchart_ok = False
            flowchart_detail += f"{rel} diagram does not state explicit opt-in; "
    results.append(check("eval4 flowcharts state explicit opt-in",
                         flowchart_ok, flowchart_detail.strip()))

    # Eval 5: static checks on the skill files.
    for script in ("check-frontmatter.sh", "check-loader.sh"):
        code, out = run(["sh", f"scripts/{script}"])
        results.append(check(f"eval5 {script}", code == 0, out.strip()[-300:]))

    # Minimal-specific: routes, tests, and the 3-pass cap are rejected.
    for name in MINIMAL_ONLY_BROKEN:
        code, out = run([sys.executable, str(CHECKER), "--minimal", str(FIXTURES / name)])
        results.append(check(f"minimal-only broken {name}", code != 0,
                             out.strip() or "checker exited 0"))

    for name, reason in EXCLUDED:
        print(f"EXCLUDED {name}: {reason}")

    failed = results.count(False)
    print(f"{len(results) - failed} of {len(results)} minimal-ledger eval checks pass "
          f"({len(EXCLUDED)} of the 25 full-mode checks excluded)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
