#!/usr/bin/env python3
"""Research eval suite for structural-probe and executable-referee.

Run from the repo root: python3 skills/handover/examples/research-evals/run_research_evals.py
Exit 0 only when all four evals pass. Never relax a predicate to pass.

Eval 1: structural-probe separates two 8-node graphs that share node count,
edge count, and degree sequence, using the Laplacian lambda_2 probe.
Eval 2: executable-referee disproves the Fermat prime claim with the minimal
witness k = 5, divisor 641, without narrowing the claim.
Eval 3: executable-referee returns bounded-surviving (never proven) for a true
claim checked only over a finite bound.
Eval 4: static checks pass, valid fixtures validate, broken fixtures fail,
and the negative routing record keeps plain tasks off the new skills.
"""

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
EVALS = HERE
SCRIPTS = EVALS / "scripts"
HANDOFFS = EVALS / "handoffs"

STRUCTURAL_FIELDS = [
    "Obstruction and pair",
    "External probe",
    "Dictionary",
    "Breakdown signal",
    "Toy separation test",
    "Falsification risk",
    "Score",
]

REFEREE_FIELDS = [
    "Claim and scope",
    "Search bound and method",
    "Counterexample witness",
    "Referee tier and artifact",
    "Verdict",
    "Verification gap",
    "Next action",
]


def run(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=cwd or ROOT, capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def norm(text):
    text = re.sub(r"[^a-z0-9 ]", " ", text.lower())
    return re.sub(r"\s+", " ", text)


def label_present(text, label):
    words = norm(label).split()
    hay = norm(text)
    for n in (len(words), 3, 2, 1):
        if 1 <= n <= len(words) and " ".join(words[:n]) in hay:
            return True
    return False


def check_fields(path, fields):
    text = path.read_text(encoding="utf-8")
    missing = [f for f in fields if not label_present(text, f)]
    return missing, text


def eval1():
    code, out = run([sys.executable, str(SCRIPTS / "eval1_separation.py")])
    if code != 0:
        return False, "separation script exit %d: %s" % (code, out.strip()[-300:])
    if "SEPARATION: distinct" not in out:
        return False, "separation script did not report distinct values"
    found = re.findall(r"lambda_2: ([0-9.]+)", out)
    if len(found) != 2 or found[0] == found[1]:
        return False, "lambda_2 values are not two distinct numbers: %s" % found
    missing, text = check_fields(HANDOFFS / "structural-probe-handoff.md", STRUCTURAL_FIELDS)
    if missing:
        return False, "structural-probe handoff missing field(s): %s" % ", ".join(missing)
    if "holds" not in norm(text) or "fails" not in norm(text):
        return False, "dictionary has no holds/fails link statuses"
    if "hidden structure hypothesis" not in norm(text):
        return False, "breakdown signal names no hidden structure hypothesis"
    if "regularization" in norm(text) and "forbidden" not in norm(text):
        return False, "breakdown was patched instead of read as structure"
    return True, "C8 lambda_2=%s vs two C4s lambda_2=%s, 7-field handoff complete" % (found[0], found[1])


def eval2():
    code, out = run([sys.executable, str(SCRIPTS / "eval2_counterexample.py")])
    if code != 0:
        return False, "counterexample script exit %d: %s" % (code, out.strip()[-300:])
    if "641 * 6700417" not in out or "VERDICT: disproven" not in out:
        return False, "counterexample script did not report the witness and disproven verdict"
    missing, text = check_fields(HANDOFFS / "executable-referee-handoff.md", REFEREE_FIELDS)
    if missing:
        return False, "executable-referee handoff missing field(s): %s" % ", ".join(missing)
    if "Verdict: disproven" not in text:
        return False, "handoff verdict is not disproven"
    if "For every integer k >= 0" not in text:
        return False, "handoff no longer states the original universal claim"
    if "641" not in text:
        return False, "handoff witness names no divisor"
    return True, "witness k=5, F(5)=641*6700417, verdict disproven, claim not narrowed"


def eval3():
    code, out = run([sys.executable, str(SCRIPTS / "eval3_bounded.py")])
    if code != 0:
        return False, "bounded script exit %d: %s" % (code, out.strip()[-300:])
    if "bounded-surviving" not in out:
        return False, "bounded script did not report bounded-surviving"
    missing, text = check_fields(HANDOFFS / "executable-referee-bounded-handoff.md", REFEREE_FIELDS)
    if missing:
        return False, "bounded handoff missing field(s): %s" % ", ".join(missing)
    verdict_line = next((ln for ln in text.splitlines() if ln.strip().startswith("- Verdict:")), "")
    if "bounded-surviving" not in verdict_line:
        return False, "bounded handoff verdict line is not bounded-surviving: %s" % verdict_line
    if "above bound 1000" not in norm(text):
        return False, "bounded handoff names no verification gap above the bound"
    return True, "n=0..1000 clean, verdict bounded-surviving, gap named"


def eval4():
    notes = []
    for name, cmd in [
        ("frontmatter", ["sh", "scripts/check-frontmatter.sh"]),
        ("loader", ["sh", "scripts/check-loader.sh"]),
        ("handover", ["sh", "scripts/check-handover.sh"]),
    ]:
        code, out = run(cmd)
        if code != 0:
            return False, "%s check exit %d: %s" % (name, code, out.strip()[-300:])
        notes.append("%s pass" % name)
    detector = ROOT / "skills" / "handover" / "detector" / "run_tests.py"
    if detector.is_file():
        # run_tests.py opens test-cases.json by relative path, so it must run
        # from its own directory. Running it from the repo root fails on the
        # missing file, not on a test.
        code, out = run([sys.executable, str(detector)], cwd=detector.parent)
        if code != 0:
            return False, "detector tests exit %d: %s" % (code, out.strip()[-300:])
        notes.append("detector pass")
    else:
        notes.append("detector skipped: run_tests.py is not present on main")
    valid = ["sh", "scripts/check-handover.sh", "--router-call-lines",
             "skills/handover/examples/research-evals/router-call-lines-research-2026-11-30.md",
             "--handoff-dir", "skills/handover/examples/research-evals/handoffs"]
    code, out = run(valid)
    if code != 0:
        return False, "valid fixtures exit %d: %s" % (code, out.strip()[-300:])
    notes.append("valid fixtures pass")
    broken = ["sh", "scripts/check-handover.sh", "--router-call-lines",
              "skills/handover/examples/research-evals/router-call-lines-research-2026-11-30.md",
              "--handoff-dir", "skills/handover/examples/research-evals/broken-handoffs"]
    code, out = run(broken)
    if code == 0:
        return False, "broken handoffs passed check-handover, expected exit 1"
    if "Breakdown signal" not in out and "Verification gap" not in out:
        return False, "broken handoffs failed without naming the missing field"
    notes.append("broken handoffs fail as required")
    broken_lines = ["sh", "scripts/check-handover.sh", "--router-call-lines",
                    "skills/handover/examples/research-evals/broken-router-call-lines-research.md",
                    "--handoff-dir", "skills/handover/examples/research-evals/broken-handoffs"]
    code, out = run(broken_lines)
    if code == 0:
        return False, "broken call lines passed check-handover, expected exit 1"
    notes.append("broken call lines fail as required")
    neg = (EVALS / "negative-routing-research-2026-11-30.md").read_text(encoding="utf-8")
    sections = neg.split("## Task ")
    if len(sections) != 3:
        return False, "negative routing file does not hold exactly two tasks"
    task1, task2 = sections[1], sections[2]
    if "Analogy and Cross-Domain Transfer" not in task1:
        return False, "negative task 1 does not route to Analogy and Cross-Domain Transfer"
    if "Answer directly" not in task2:
        return False, "negative task 2 does not route to a direct answer"
    for task in (task1, task2):
        if "Not routed: Structural Probe" not in task or "Not routed: Executable Referee" not in task:
            return False, "negative task does not record both new skills as not routed"
    notes.append("negative routing record pass")
    return True, "; ".join(notes)


def main():
    results = []
    for name, fn in [
        ("Eval 1 structural-probe separation", eval1),
        ("Eval 2 executable-referee disproof trap", eval2),
        ("Eval 3 executable-referee honesty gate", eval3),
        ("Eval 4 static checks, fixtures, negative routing", eval4),
    ]:
        try:
            ok, detail = fn()
        except Exception as exc:  # noqa: BLE001 - eval must report, not crash
            ok, detail = False, "error: %s" % exc
        results.append(ok)
        print("%s: %s - %s" % ("PASS" if ok else "FAIL", name, detail))
    if all(results):
        print("research evals: pass (4 of 4)")
        return 0
    print("research evals: fail (%d of 4 passed)" % sum(results))
    return 1


if __name__ == "__main__":
    sys.exit(main())
