# Submission choke point, version 0.1.0

One submitter every outward submission must pass through. Built in
Job 3 of the Erdos mis-stated-proof fix rollout, Nov 28, 2026.
Predicate pred-erdos-job3-v01, 12 checks. Judge verdict: DONE, 12 of 12 checks pass.

## What it does

`submit(bundle)` takes a submission bundle and returns a decision,
SUBMIT or BLOCK, plus a receipt for every decision. The PR client is
called only when the decision is SUBMIT, and only with a
ClearedForPR object. Nothing else here can open a PR.

## The gate, in order

1. Bundle valid. Problem class must be QuestionValue, ProofOnly, or
   Definition. QuestionValue needs an answer symbol and a target
   symbol.
2. Lease. Present, a well-formed UUID, active. Lease none blocks.
   Zero network calls on this path.
3. Formal key. Lean check pass, axioms in the allowlist, no sorry,
   no admit.
4. Mapping, then the detector. When the bundle carries Lean source,
   lean_map.py maps the answer def and helpers into the detector
   candidate format, and the detector scans the mapped candidate.
   A mismatch with the supplied candidate blocks. An unmappable
   answer term blocks with MAPPING_INCOMPLETE.
5. Detector v0.1.0. A reject blocks, with the signal ids in the
   receipt.
6. Substance key. Verdict Approved, reviewer id non-empty, reviewer
   different from the solver. Null blocks by default. Unclear blocks
   and routes to a human. Rejected blocks.
7. F7 dynamic half. When Lean source and an answer def are present
   and Lean is installed, the proof is re-run with the answer
   definition made opaque. A variant that still closes is genuine.
   A variant that fails is suspicious and blocks. When Lean is not
   installed, the receipt records not_run with reason lean_not_found.
8. Receipt, then the PR call only on SUBMIT.

One key alone never submits. Formal pass without substance approval
blocks. Substance approval without a formal pass blocks.

## Run it

```sh
python3 run_tests.py
```

Runs the full suite: 30 tests, exit 0 when all pass. Writes
test-results.json. Receipts go to receipts/, cleared at the start
of each run.

## Files

- `submitter.py`: the gate, the receipt struct, ClearedForPR, the
  recording PR client, the completion-state ladder.
- `lean_map.py`: Lean source text to detector candidate. Supported
  grammar is listed in its docstring. Anything else is unmapped,
  never silently dropped.
- `f7.py`: the opaque-target runner. The only subprocess use in
  this package, and only to invoke the lean binary.
- `bundles/`: ten submission bundles. R-142 and R-500 are the
  Erdos replays. G-PASS is the genuine closed form. The D- cases
  are degraded mode, null reviewer, solver-as-reviewer, rejected,
  unclear, and substance-only. M-INCOMPLETE is the unmappable
  answer.
- `lean/`: reconstructed Lean sources. The Erdos files are
  reconstructions from the PR descriptions, not the actual PR
  files. The genuine file is a plain closed form. The unmappable
  file uses a construct outside the supported grammar.
- `tests/`: stub lean binaries for the F7 runner tests.

## What it does not do

- It does not open a real PR. The PR client records the call that
  would happen. Wiring the real GitHub PR call behind the
  ClearedForPR boundary is Job 4/Job 5 work.
- It does not run Lean. Lean is not installed in this environment.
  The F7 dynamic half is code plus stub tests plus an honest
  not-run record. Running it against real Lean is Job 5 work.
- It does not settle borderline cases. Those go to the independent
  substance reviewer and then to a human, per L7.

## Records

- The full Job 3 run records live in
  docs/runs/erdos-job3-chokepoint-2026-11-28/ in this repo:
  stage1-package.md, stage2-manifest.md, verification-report.md,
  judge-verdict.md, test-results.json, budget-ledger.md,
  decision-trail.log.
- The final report with the push and merge SHAs lives in the
  workspace run folder,
  workspace/handover-erdos-job3-chokepoint-2026-11-28/final-report.md,
  because it records the merge question, which only exists after
  the push.
