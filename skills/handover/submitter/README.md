# Submission choke point, version 0.2.0

One submitter every outward submission must pass through. Built in
Job 3 of the Erdos mis-stated-proof fix rollout and hardened in
Job 4, Nov 28, 2026. Predicate pred-erdos-job4-v01, 12 checks.
Judge verdict: DONE, 12 of 12 checks pass.

## What it does

`submit(bundle)` takes a submission bundle and returns a decision,
SUBMIT or BLOCK, plus a receipt for every decision. The PR client is
called only when the decision is SUBMIT, and only with a
ClearedForPR object. Nothing else here can open a PR.

Degraded mode never submits. A missing lease, an expired lease, a
null reviewer, or a failed PR call all block with a named reason and
zero completed PR calls.

## The gate, in order

1. Bundle valid. Problem class must be QuestionValue, ProofOnly, or
   Definition. QuestionValue needs an answer symbol and a target
   symbol.
2. PR client guard. A missing or unusable PR client blocks with
   pr_client_unavailable and a receipt, instead of crashing.
3. Lease. Present, a well-formed UUID, active. When expires_at is
   present it must parse and lie in the future. Lease none, expired,
   or malformed blocks. Zero network calls on this path.
4. Formal key. Lean check pass, axioms in the allowlist, no sorry,
   no admit.
5. Mapping, then the detector. When the bundle carries Lean source,
   lean_map.py maps the answer def and helpers into the detector
   candidate format, and the detector scans the mapped candidate.
   A mismatch with the supplied candidate blocks. An unmappable
   answer term blocks with MAPPING_INCOMPLETE.
6. Detector v0.1.0. A reject blocks, with the signal ids in the
   receipt.
7. Substance key. Verdict Approved, reviewer id non-empty, reviewer
   different from the solver. Null blocks by default. Unclear blocks
   and routes to a human. Rejected blocks.
8. F7 dynamic half. When Lean source and an answer def are present
   and Lean is installed, the proof is re-run with the answer
   definition made opaque. A variant that still closes is genuine.
   A variant that fails is suspicious and blocks. When Lean is not
   installed, the receipt records not_run with reason lean_not_found.
9. Receipt, then the PR call only on SUBMIT, through the real
   GitHub client in pr_client.py. The client verifies the cleared
   record is bound to a genuine submit() receipt for this exact
   bundle, validates the payload, and calls once. A failed call
   rewrites the receipt to BLOCK with reason pr_call_failed. No
   retry: a second attempt could double-open a PR.

One key alone never submits. Formal pass without substance approval
blocks. Substance approval without a formal pass blocks.

## Run it

```sh
python3 run_tests.py
python3 run_tests_job4.py
```

run_tests.py runs the Job 3 suite: 30 tests, exit 0 when all pass.
run_tests_job4.py runs the Job 4 suite: 41 tests, exit 0 when all
pass. It writes test-results-job4.json. Receipts go to receipts4/,
cleared at the start of each run. No test opens a real PR: the real
client is always built with a fake transport that records calls and
returns canned responses.

## Files

- `submitter.py`: the gate, the receipt struct, ClearedForPR, the
  recording PR client, the completion-state ladder. Version 0.2.0.
- `pr_client.py`: the real GitHub PR client. The only module in
  the package that imports urllib. Accepts only ClearedForPR,
  verifies the receipt binding, validates the payload, takes its
  token from a provider callable, never records the token. The
  transport is injectable; with no transport it refuses to call.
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

- It does not open a real PR in any test. The real client code
  exists and is tested behind a fake transport. The first live
  call is Job 5 work, supervised, with a human watching.
- It does not run Lean. Lean is not installed in this environment.
  The F7 dynamic half is code plus stub tests plus an honest
  not-run record. Running it against real Lean is Job 5 work.
- It does not settle borderline cases. Those go to the independent
  substance reviewer and then to a human, per L7.

## Records

- The full Job 4 run records live in
  docs/runs/erdos-job4-no-degraded-2026-11-28/ in this repo:
  stage1-package.md, stage2-manifest.md, verification-report.md,
  judge-verdict.md, test-results-job4.json, budget-ledger.md,
  decision-trail.log.
- The final report with the push and merge SHAs lives in the
  workspace run folder,
  workspace/handover-erdos-job4-no-degraded-2026-11-28/final-report.md,
  because it records the merge question, which only exists after
  the push.
