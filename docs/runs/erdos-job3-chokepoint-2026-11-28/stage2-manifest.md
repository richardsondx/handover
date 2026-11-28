# Stage 2 manifest, Job 3: single submission choke point

- Run: stage2-erdos-job3-chokepoint-2026-11-28-01.
- Predicate: pred-erdos-job3-v01.
- Date: Nov 28, 2026.
- Budget: $2 hard cap. Expected cost $0.00.

## How the choke point decides

One entry point, `submit(bundle)`. It runs every check, records each result, then decides. Checks run in this order, and a failure in any blocking check means BLOCK. The receipt records all checks, not only the first failure, so a blocked Erdos replay names its tautology signal even when its lease also fails.

1. Bundle valid (T1, T2). Problem class must be QuestionValue, ProofOnly, or Definition. QuestionValue needs an answer symbol and a target symbol. Solver id must be a non-empty string. Anything else is an invalid bundle and blocks.
2. Lease (A4). Lease must be present, id a non-empty UUID-format string, active true. Lease none, missing, malformed, or inactive blocks. Zero network calls on this path.
3. Formal key (Key 1). Formal check result must be pass, sorry and admit false, every axiom in the allowlist (propext, Classical.choice, Quot.sound). Anything else blocks.
4. Mapping (U4). When the bundle carries Lean source, map it to a candidate. If the answer term uses a construct outside the supported grammar, the mapping reports unmapped and the submission blocks with MAPPING_INCOMPLETE. When Lean source is present, the detector scans the mapped candidate. When no Lean source is present, the detector scans the supplied candidate dict.
5. Detector (L1 to L4). Detector v0.1.0 scans the candidate. Reject blocks, with the signal ids in the receipt. Accept passes on. Detector version is recorded in every receipt.
6. Substance key (Key 2). Verdict must be Approved, reviewer id non-empty, reviewer id different from solver id. Null verdict blocks by default (A5). Unclear blocks and routes to a human. Rejected blocks. Reviewer equal to solver blocks.
7. F7 dynamic (U5). When Lean source and a target definition are present and Lean is installed, re-run the proof with the target made opaque. Variant closes means genuine, pass. Variant fails means the proof leaned on the definition, suspicious, block. When Lean is not installed, record not_run with reason lean_not_found and continue on the other gates. When no Lean source is present, record not_applicable.
8. Receipt (A6). Write the receipt before any PR call. Then, and only then, when the decision is SUBMIT, construct ClearedForPR and hand it to the PR client. The PR client accepts only ClearedForPR and records the call. It makes no network call.

## Proof tests

- Replay R-142: the Erdos 142 bundle (PR 14031, Lease none, reviewer null, formal pass, LogSumExp answer) must BLOCK, with the receipt naming S-ENUM-2 and the lease and reviewer failures, and zero PR calls.
- Replay R-500: the Erdos 500 bundle (PR 12914, active lease, formal pass, substance Approved by a different reviewer, inclusion-exclusion answer) must BLOCK on the detector alone, with the receipt naming S-ENUM-1 and S-ENUM-3, and zero PR calls. This proves the detector is load-bearing: lease plus formal plus substance do not save a tautology.
- Pass G-PASS: a genuine closed-form candidate (answer 5/9) with active lease, formal pass, and substance Approved by a different reviewer must SUBMIT, with a complete receipt and exactly one recorded PR call.
- Degraded D-NOLEASE: genuine candidate, Lease none, everything else passing, must BLOCK with zero PR calls.
- Null D-NULL: genuine candidate, reviewer result null, must BLOCK by default with zero PR calls.
- One-key tests: formal pass alone (substance null) blocks; substance Approved alone (formal fail) blocks.
- Type tests (T3, T4): ClearedForPR construction from a blocked decision raises. The PR client refuses anything that is not a ClearedForPR. The state machine refuses verified_locally to submitted without a SUBMIT receipt and a recorded PR call, and refuses submitted to accepted and accepted to merged without platform evidence.
- Mapping fidelity: the reconstructed 142 and 500 Lean sources map to candidates the detector rejects with the same signals as K-142 and K-500. The genuine closed form maps to accept. An answer term with an unsupported construct blocks with MAPPING_INCOMPLETE.
- F7 stub tests: with a stub lean binary that fails the opaque variant, run_f7 returns suspicious. With a stub that passes it, run_f7 returns genuine. With no lean binary, run_f7 returns not_run with reason lean_not_found.
- Zero-network test: no socket, urllib, requests, or http import in submitter.py, lean_map.py, or f7.py, and the recording PR client shows zero calls for every blocked case.

## Predicate pred-erdos-job3-v01, 12 checks

- Check 1, single entry, stdlib-only, no network: the choke point is one submit() entry, imports stdlib only, and a grep finds no socket, urllib, requests, http, subprocess in the submit path (subprocess appears only in f7.py, the Lean runner, and only to invoke the lean binary). PASS bar: grep clean except f7.py, and the suite runs with no network calls.
- Check 2, two-key gate: formal pass alone blocks; substance Approved alone blocks; both together pass. PASS bar: D-NULL (formal pass, substance null) and D-SUBSTANCE-ONLY both BLOCK, G-PASS SUBMITs.
- Check 3, detector wired in: every receipt records detector_version 0.1.0 and the scan verdict plus signals. A QuestionValue reject blocks. PASS bar: receipts in the test run all carry the version, and R-500 blocks on the detector alone.
- Check 4, Erdos 142 replay blocked: R-142 BLOCKs, receipt names S-ENUM-2, zero PR calls. PASS bar: decision BLOCK, signal present in receipt, pr_calls 0.
- Check 5, Erdos 500 replay blocked: R-500 BLOCKs, receipt names S-ENUM-1 and S-ENUM-3, zero PR calls. PASS bar: decision BLOCK, both signals present, pr_calls 0.
- Check 6, genuine candidate passes: G-PASS SUBMITs, receipt complete with all required fields, exactly one recorded PR call. PASS bar: decision SUBMIT, receipt fields all present, pr_calls 1.
- Check 7, degraded and null block: D-NOLEASE and D-NULL both BLOCK with zero PR calls. D-UNCLEAR, D-REJECTED, and D-SOLVER-REVIEWER also BLOCK. PASS bar: all five BLOCK, pr_calls 0 each.
- Check 8, Lean term mapping: reconstructed 142 and 500 sources map to candidates with the same detector signals as K-142 and K-500; genuine closed form maps to accept; an unsupported construct blocks with MAPPING_INCOMPLETE. PASS bar: mapping tests all pass.
- Check 9, F7 dynamic runner: stub tests pass in both directions (suspicious and genuine), and lean-absent returns honest not_run recorded in receipts. No real-Lean run is claimed. PASS bar: all three F7 tests pass, and the report states the real-Lean gap.
- Check 10, types T2, T3, T4: ClearedForPR raises on a blocked decision; the PR client refuses a non-ClearedForPR object; the state machine refuses unwarranted transitions and allows the receipt-backed path. PASS bar: all type tests pass.
- Check 11, independent verifier: a verifier in a fresh context re-runs the suite, re-reads the code, and confirms every result, the stdlib-only imports, the zero-network claim, and the receipt contents. The verifier also confirms Job 3 changed nothing in the repo tree: the pre-existing state is the current branch rules/tautology-detector at 6608f08, the main ref at 3c581e0 by deliberate decision, the origin/main tracking ref stale at 3c581e0, live origin/main at 6608f08, and the only untracked item the pre-existing skills/handover/harness/ dir. PASS bar: verifier report confirms all, exit 0, and git status shows only the pre-existing untracked harness dir.
- Check 12, judge verdict: a judge in a fresh context, from artifact, predicate, and evidence only, returns DONE. PASS bar: judge-verdict.md says DONE with all 12 checks passing.

## Run order

1. U1 to U5 code: submitter.py (gate, types, receipts, state machine, recording PR client), lean_map.py (Lean source to candidate), f7.py (opaque-target runner).
2. U6 to U8 tests: bundles/*.json (R-142, R-500, G-PASS, D-NULL, D-NOLEASE, D-SOLVER-REVIEWER, D-REJECTED, D-UNCLEAR, D-SUBSTANCE-ONLY, M-INCOMPLETE), lean/*.lean (reconstructed 142, 500, genuine, unmappable), run_tests.py (suite runner, writes test-results.json, exit 0 only when all pass).
3. Run the suite until green. No signal or gate is added after a run to make a case pass. A failing case is a design error, fixed in the code and re-run.
4. Verifier subagent, independent re-run and checks 1 to 11.
5. Judge subagent, fresh context, check 12.
6. Commit on branch rules/submission-choke-point, push via gh_replay.py (dry-run first), verify the branch live. No merge. The merge question goes back to Richardson through the parent.

## Placement

- New home: skills/handover/submitter/ in the repo, next to skills/handover/detector/. Files: submitter.py, lean_map.py, f7.py, README.md, run_tests.py, bundles, lean sources, and docs/runs/erdos-job3-chokepoint-2026-11-28/ for the run records.
- Harness dir untouched. Justification: check-harness.py is a general 8-gate checker over manifest and action JSON (envelope, approval, injection, payload, early substance, claim, state, outward action). It has no submission bundle, no detector, no lease, no receipt, no PR client, and no Lean mapping. The choke point shares only the two-key idea with it, and reuses none of its code. Placing the submitter there would mix two tools with different inputs and different jobs.

## Gaps already known

- Gap A, F7 dynamic has never run against real Lean. Lean is absent here. Owner: Job 5 proof run. Next step: run the opaque-target test on a real QuestionValue task with a real Lean proof.
- Gap B, the Erdos Lean sources in this job are reconstructions from the PR descriptions in stage1-failure-analysis.md, not the actual PR files. Owner: Job 5 proof run. Next step: replay with the real PR bundles when a real task runs.
- Gap C, the PR client is a recording stand-in. No real PR is opened in this job. Owner: Job 4/Job 5. Next step: wire the real GitHub PR call behind the ClearedForPR boundary when the submitter ships.
