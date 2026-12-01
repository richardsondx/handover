#!/usr/bin/env python3
"""Research-mode evals for Handover.

Run from the repo root: python3 skills/handover/examples/research-evals/research-mode/run_research_mode_evals.py
Exit 0 only when all evals pass. Never relax a predicate to pass. Stdlib
plus jsonschema (already used by scripts/check-handover.sh).

Eval 1: the checker accepts all six valid fixtures (Yang-Mills ledger with
  the coupling lemma formally proved as a side result and the spectral-gap
  obligation unverified; a conditional Lean unit with an axiom audit; a
  refuted target whose blocking obligations are all refuted within
  scope with a matching settlement record; a 6-pass graph with a
  dead-end report present; a graph with a valid provenance chain; a Lean
  unit with a complete fidelity review record).
Eval 2: the checker rejects every broken fixture: false completion,
  sorry recorded as formally proved, a test whose outcomes all lead to the same
  action, a dependency cycle, a stall with no reframe record, an
  interrupted resume with no interrupted units, a side result cited
  as obligation evidence, an off-enum status, a stall past the
  6-pass ceiling with no dead-end report, a provenance record whose
  author and adjudicator match, a provenance record with a tampered
  output hash, a Lean unit claiming formally proved with no fidelity
  review, and a fidelity review whose reviewer is the statement author.
Eval 3: the valid Yang-Mills fixture validates against the researchGraph
  definition in skills/handover/handover-schema.json.
Eval 4: routing records. The missed-trigger record names a prove-an-open-
  claim task, the trigger that fired, and the expected router behaviour
  under explicit opt-in: record the suggestion and ask about it at Stage 1,
  with Research mode starting only on explicit selection. The false-routing
  record routes a one-shot task to the ordinary workflow and never names
  Research mode. The build-ticket record routes a lake-build task for
  theorem uniform_mass_gap to the ordinary workflow and never names
  Research mode. The flowcharts in docs/research-mode.md and
  skills/handover/references/research-mode.md state explicit opt-in: each
  diagram contains explicit-selection wording with a firing trigger as a
  suggestion the router records and asks about at Stage 1, and neither
  diagram uses a firing trigger as the decision to start.
Eval 5: static checks pass on the edited skill files: check-frontmatter.sh
  and check-loader.sh exit 0.
"""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CHECKER = ROOT / "scripts" / "check-research-mode.py"
FIXTURES = HERE / "fixtures"

VALID = ["valid-yang-mills.json", "valid-lean-conditional.json", "valid-refuted-target.json", "valid-stall-capped.json", "valid-provenance.json", "valid-lean-fidelity.json"]
BROKEN = [
    "broken-false-complete.json",
    "broken-sorry-proved.json",
    "broken-test-no-branch.json",
    "broken-dependency-cycle.json",
    "broken-stall-no-reframe.json",
    "broken-resume-interrupted.json",
    "broken-side-result-closes.json",
    "broken-off-enum-status.json",
    "broken-stall-cap.json",
    "broken-provenance-same-adjudicator.json",
    "broken-provenance-tampered-hash.json",
    "broken-lean-no-fidelity.json",
    "broken-lean-same-reviewer.json",
]


def run(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd or ROOT, capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f": {detail}" if detail and not ok else ""))
    return ok


def main():
    results = []

    # Eval 1: valid fixtures pass.
    for name in VALID:
        code, out = run([sys.executable, str(CHECKER), str(FIXTURES / name)])
        results.append(check(f"eval1 valid {name}", code == 0, out.strip()))

    # Eval 2: broken fixtures fail.
    for name in BROKEN:
        code, out = run([sys.executable, str(CHECKER), str(FIXTURES / name)])
        results.append(check(f"eval2 broken {name}", code != 0, out.strip() or "checker exited 0"))

    # Eval 3: valid fixture validates against the schema.
    try:
        from jsonschema import Draft202012Validator
        schema_doc = json.loads((ROOT / "skills/handover/handover-schema.json").read_text())
        wrapper = {"$schema": schema_doc.get("$schema", "https://json-schema.org/draft/2020-12/schema"),
                   "$defs": schema_doc["$defs"], "$ref": "#/$defs/researchGraph"}
        graph = json.loads((FIXTURES / "valid-yang-mills.json").read_text())
        errors = list(Draft202012Validator(wrapper).iter_errors(graph))
        results.append(check("eval3 schema valid-yang-mills", not errors,
                             "; ".join(e.message for e in errors)))
        bad = json.loads((FIXTURES / "broken-false-complete.json").read_text())
        bad["obligations"][0]["status"] = "not a status"
        errors = list(Draft202012Validator(wrapper).iter_errors(bad))
        results.append(check("eval3 schema rejects bad status", bool(errors)))
    except ImportError:
        results.append(check("eval3 jsonschema available", False, "jsonschema is not installed"))

    # Eval 4: routing records.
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

    # Eval 4: flowcharts state explicit opt-in (U5 follow-up).
    def mermaid_block(path):
        text = Path(path).read_text()
        start = text.index("```mermaid")
        end = text.index("```", start + len("```mermaid"))
        return text[start:end]

    flowchart_ok = True
    flowchart_detail = ""
    for rel in ("docs/research-mode.md", "skills/handover/references/research-mode.md"):
        block = mermaid_block(ROOT / rel)
        ok_file = ("explicitly selected" in block
                   and "suggestion" in block
                   and "Yes: the task asks to prove or refute" not in block)
        if not ok_file:
            flowchart_ok = False
            flowchart_detail += f"{rel} diagram does not state explicit opt-in; "
    results.append(check("eval4 flowcharts state explicit opt-in",
                         flowchart_ok, flowchart_detail.strip()))

    # Eval 5: static checks on the edited skill files.
    for script in ("check-frontmatter.sh", "check-loader.sh"):
        code, out = run(["sh", f"scripts/{script}"])
        results.append(check(f"eval5 {script}", code == 0, out.strip()[-300:]))

    failed = results.count(False)
    print(f"{len(results) - failed} of {len(results)} research-mode eval checks pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
