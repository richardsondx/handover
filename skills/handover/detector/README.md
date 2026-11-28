# Tautology detector, version 0.1.0

Deterministic, rule-based detector that flags a mis-stated Lean proof
before submission. Built in Job 2 of the Erdos mis-stated-proof fix
rollout, Nov 28, 2026. Judge verdict DONE, all 9 checks in
pred-erdos-job2-v01 pass.

## Run it

- `python3 run_tests.py` runs the full suite: 20 cases, exit 0 when all pass.
- `python3 detector.py test-cases.json` prints one verdict line per case.
- Stdlib only. No model calls, no network calls. The verdict is a pure
  function of the candidate structure.

## What it checks

- Three general principles, never a case name and never a problem name:
  P1 circularity, P2 enumeration of the question, P3 no added content.
- General gates for all classes: L5 statement fidelity (source vs
  submitted vs proved, binder by binder), vacuity (contradictory
  hypotheses, sorry, admit, axioms outside propext, Classical.choice,
  Quot.sound), and the Definition-class trivial-model check.
- The detector unfolds every local helper definition before scanning,
  so a helper cannot hide a restatement.
- Length and computational form are never a rejection reason, per F4.
  Term size is never consulted.

## Input

- One candidate dict, as defined in test-cases.json: problem class,
  target symbol, feasible set, answer term, local helper definitions,
  source, submitted, and proved statements, hypotheses, axioms, sorry
  and admit flags. The candidate is a structured model of an elaborated
  Lean answer constant. Mapping real elaborated terms into this format
  is Job 3 work.

## What it does not do

- The dynamic half of the counterfactual gate (F7): re-running a proof
  with the target definition made opaque needs Lean. That belongs to
  Job 3, the submission choke point, which wires this detector in.
- Borderline cases still go to the independent substance reviewer and
  then to a human, per L7.

## Signal list

- The versioned signal list lives in detector.py, SIGNALS. Signals are
  instances of the three principles. A new exploit shape adds a signal
  and a must-reject test. Signals never live in the rule text.

## Records

- The full Job 2 run records live in docs/runs/erdos-job2-detector-2026-11-28/
  in this repo: stage1-package.md, stage2-manifest.md,
  verification-report.md, judge-verdict.md, test-results.json,
  budget-ledger.md, decision-trail.log.
- The final report with the merge SHAs lives in the workspace run
  folder, workspace/handover-erdos-job2-detector-2026-11-28/final-report.md,
  because it records the merge, which only exists after the merge.
