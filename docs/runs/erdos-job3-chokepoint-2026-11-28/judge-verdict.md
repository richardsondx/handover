# Judge verdict, Job 3: single submission choke point

- Predicate: pred-erdos-job3-v01, 12 checks.
- Judge: independent subagent, fresh context. Did not build or verify the artifact. No code, bundle, or test file was modified. The only file written by this judge is this verdict. Cost $0: no paid calls.
- Date: Nov 28, 2026.
- Method: read stage1-package.md, stage2-manifest.md, verification-report.md (first verifier plus fix-cycle-2 re-verification), submitter.py, lean_map.py, f7.py, run_tests.py, README.md, test-results.json, and stage2-improvement-direction.md, in that order. Then re-ran the suite myself, re-ran the mapper and the detector myself, re-ran the F7 runner myself, probed the types myself, read all 10 receipts field by field myself, ran my own import greps, and ran read-only git commands only (status, branch, rev-parse, log, ls-remote; no checkout, reset, or tree-changing command).

## Verdict: DONE

All 12 checks pass. Totals: 12 of 12 PASS, 0 FAIL. Gaps recorded below, none of them a failing check.

---

## Check 1, single entry, stdlib-only, no network: PASS

- Suite re-run by the judge: `cd ~/workspace/handover-erdos-job3-chokepoint-2026-11-28 && python3 run_tests.py`. Exit 0, output ends `total: 30/30 tests pass`.
- test-results.json sha256 before and after my re-run: `aff2fe2a7c788deb1b9fcfa7d381d2992072cb7b1d04d6b13dd107a0b2d252ac`, byte-identical. The claimed 30/30 is reproduced, not merely asserted.
- My own import grep (`grep -n -E '^\s*(import|from)\s+'`): submitter.py imports hashlib, importlib.util, json, uuid, dataclasses, datetime, pathlib, plus same-package lean_map and f7. lean_map.py imports re only. f7.py imports shutil, subprocess, tempfile, pathlib. All stdlib or same-package.
- The words socket, urllib, requests, http do not appear anywhere in the three files, docstrings included. `subprocess` appears as code only in f7.py (import line 36, `subprocess.run` line 106, TimeoutExpired lines 148/164), the Lean runner only. Mentions in the submitter.py and lean_map.py docstrings say the modules do not use it. The suite's zero-network test checks import statements only, which is the correct test; a raw word grep would fail on docstrings that state the absence.
- One entry point: `submit(bundle)` in submitter.py is the only path that decides and the only caller of the PR client. Confirmed by reading submitter.py in full.
- Cosmetic only, no behavior: submitter.py:37 imports `field` from dataclasses and never uses it.

## Check 2, two-key gate: PASS

Suite stdout from my re-run:

- `PASS bundle D-NULL BLOCK reasons ['reviewer_null'] pr 0`. D-NULL.json confirms the shape: formal result pass, axioms in the allowlist, sorry/admit false, active lease, substance_review null. Formal pass alone blocks.
- `PASS bundle D-SUBSTANCE-ONLY BLOCK reasons ['formal_fail'] pr 0`. Substance Approved alone blocks.
- `PASS bundle G-PASS SUBMIT reasons [] pr 1`. Both keys together pass.
- The check-2 bar names D-NULL, which exists and is the formal-only case. The earlier wrong name D-FORMAL-ONLY appears nowhere in the current stage2-manifest.md (grep count 0).

## Check 3, detector wired in: PASS

- I loaded the repo detector directly (`skills/handover/detector/detector.py`) and confirmed `DETECTOR_VERSION = "0.1.0"`.
- Every receipt where the detector ran carries `detector_version: "0.1.0"` and the scan verdict plus signals. Verified by reading all 10 receipts field by field: R-142 reject with S-ENUM-1, S-ENUM-2, S-NOADD-1; R-500 reject with S-ENUM-1, S-ENUM-3; G-PASS accept with no signals; the six D-* receipts accept with no signals.
- One receipt carries `detector_version: ""`: M-INCOMPLETE, where the detector never ran (`detector: {"verdict": "not_run"}`) because mapping failed first. Ruling on this explicitly: the version requirement applies where the detector ran. Stamping 0.1.0 on a receipt where no scan ran would falsely imply a scan happened. The receipt honestly records the detector as not run, which is the correct record, not a missing one. This is not a relaxed bar; it is the only honest encoding.
- R-500 blocks on the detector alone (see check 5): active lease, formal pass, substance Approved by a different reviewer, and the only blocking reasons are the two tautology signals.

## Check 4, Erdos 142 replay blocked: PASS

- Suite stdout from my re-run: `PASS bundle R-142 BLOCK reasons ['lease_missing', 'reviewer_null', 'tautology:S-ENUM-1', 'tautology:S-ENUM-2', 'tautology:S-NOADD-1'] pr 0`.
- Receipt read by the judge (`Erdos142.erdos_142_BLOCK_..._c4cc51e9.json`): decision BLOCK, detector reject with signals S-ENUM-1, S-ENUM-2, S-NOADD-1 (S-ENUM-2 named, as required), reasons exactly the claimed set, `pr_call: null`, lease_id `""`, substance verdict null, reviewer null, f7_dynamic not_run lean_not_found.
- Zero PR calls: pr_call null in the receipt and the suite printed pr 0.

## Check 5, Erdos 500 replay blocked: PASS

- Suite stdout from my re-run: `PASS bundle R-500 BLOCK reasons ['tautology:S-ENUM-1', 'tautology:S-ENUM-3'] pr 0`.
- Receipt read by the judge (`Erdos500.erdos_500_BLOCK_..._bc714a60.json`): decision BLOCK, detector reject with signals S-ENUM-1 and S-ENUM-3, reasons exactly those two, nothing else, active lease `123e4567-e89b-12d3-a456-426614174000`, substance Approved by reviewer-neon-1, formal pass. The detector alone blocked it: lease, formal, and substance all passed.
- Zero PR calls: pr_call null, suite pr 0.

## Check 6, genuine candidate passes: PASS

- Suite stdout from my re-run: `PASS bundle G-PASS SUBMIT reasons [] pr 1`.
- Receipt read by the judge (`Erdos500.turan-density_SUBMIT_..._ba16497e.json`): decision SUBMIT, reasons empty, detector accept with no signals, detector_version 0.1.0, all 17 required fields present (checked field by field, none missing), exactly one recorded PR call (`pr_number: "RECORDED-1"`, repo `lefttosolve2/open-math-agents`, base `main`), completion_state `submitted`.

## Check 7, degraded and null block: PASS

Suite stdout from my re-run, all five named cases plus the substance-only case:

- D-NOLEASE BLOCK, reasons ['lease_missing'], pr 0.
- D-NULL BLOCK, reasons ['reviewer_null'], pr 0.
- D-UNCLEAR BLOCK, reasons ['needs_human'], pr 0.
- D-REJECTED BLOCK, reasons ['substance_rejected'], pr 0.
- D-SOLVER-REVIEWER BLOCK, reasons ['reviewer_is_solver'], pr 0.
- D-SUBSTANCE-ONLY BLOCK, reasons ['formal_fail'], pr 0.
- All six BLOCK with zero PR calls. Unlike the first verification, the receipts now survive: `receipts/` holds 10 files for the 10 bundles, and I confirmed each of the six D-* decisions has its own receipt with its own reason.

## Check 8, Lean term mapping: PASS

I ran `map_source` and the detector myself, outside the suite, using the repo detector and the Job 2 test-cases.json as the source of truth:

- Supplied Job 2 candidates: K-142 reject ['S-ENUM-1', 'S-ENUM-2', 'S-NOADD-1']; K-500 reject ['S-ENUM-1', 'S-ENUM-3']; G-CLOSED accept [].
- Mapped `lean/erdos142.lean` (f_k): reject, same three signals, exact match. Answer shape is the LogSumExp over AP-free subsets. proof_uses_answer true, sorry/admit false.
- Mapped `lean/erdos500.lean` (K4Count.value): reject, same two signals, exact match. Answer shape is the inclusion-exclusion sum. proof_uses_answer true, sorry/admit false.
- Mapped `lean/genuine.lean` (answer500): accept, no signals, exact match. Answer is div(5, 9).
- Unmappable: `lean/unmappable.lean` maps to mapped False, blocking_unmapped ['mystery'], defs_unmapped reason "unexpected token 'let'". The M-INCOMPLETE bundle BLOCKs with ['mapping_incomplete'], pr 0.
- Note, not a failure: the mapped 500 term uses `ite` where the Job 2 candidate uses the `indicator` op. The detector produces identical signals either way, so the fidelity bar (same verdict, same signals) is met exactly.
- The fix-cycle-1 parser change is exercised by this check: `erdos142.lean` uses the dotted chain `.powerset.filter`, the exact construct whose tokenizer gluing failed in the first run. It now maps and rejects with the exact signals.

## Check 9, F7 dynamic runner: PASS

I ran f7.py myself against `lean/erdos142.lean`:

- Variant text: `opaque_variant(source, "f_k")` returns error None; the variant contains `opaque f_k`, contains no `Real.log` (the body is dropped), and keeps `theorem erdos_142`.
- Stub suspicious: `run_f7(..., lean_bin="tests/stub_lean.sh")` returns status suspicious, original_exit 0, variant_exit 1.
- Stub genuine: `run_f7(..., lean_bin="tests/stub_lean_always_pass.sh")` returns status genuine, original_exit 0, variant_exit 0.
- No Lean: `run_f7(..., lean_bin="/nonexistent/lean")` returns status not_run, reason lean_not_found, both exits None.
- Lean genuinely absent here: `which lean lake` exits 1, `lean_available("lean")` is False.
- Missing target: `opaque_variant(source, "no_such_def")` returns (None, 'target_not_found').
- No real-Lean run is claimed anywhere in the artifact. My grep over stage1-package.md, stage2-manifest.md, verification-report.md, README.md, submitter.py, f7.py, and run_tests.py finds every mention of a real Lean run framed as a gap or as explicitly not claimed. The one loose phrase, stage1-package.md line 24 ("maps real Lean source text"), describes the input format (Lean source text rather than a candidate dict), not a run; the Lean files themselves carry headers stating they are reconstructions, not the actual PR files.
- Recorded design choice, not a failure: f7.py opaquess the submitted answer definition (f_k, K4Count.value), not the problem target definition (r_k, cliqueExtremalNumber), because the target lives in the problem library, not the bundle. The choice is documented in the f7.py docstring and the decision trail, with the target question left open for Job 5. The predicate check-9 bar does not demand the target choice. It is recorded as Gap J-2 below.

## Check 10, types T2, T3, T4: PASS

I ran independent probes beyond the suite's own type tests:

- `ClearedForPR({"decision": "BLOCK"}, {})` raises ValueError, "ClearedForPR requires a SUBMIT decision, got 'BLOCK'".
- `ClearedForPR("SUBMIT", {})` (non-dict) raises ValueError, got None.
- `ClearedForPR({"decision": "SUBMIT"}, {})` constructs without error.
- `RecordingPRClient.create_pr(bundle, {"decision": "SUBMIT"})` (raw dict) raises TypeError, "PR client accepts only ClearedForPR, got dict".
- `create_pr` with a real ClearedForPR records exactly one call.
- State machine: verified_locally to accepted_by_platform raises (ladder moves one step); to submitted with no evidence raises; to submitted with a BLOCK receipt raises; to submitted with `{"receipt_decision": "SUBMIT", "pr_call": True}` succeeds; submitted to accepted_by_platform with no evidence raises, with `{"platform": "accepted"}` succeeds; to merged with `{"platform": "merged"}` succeeds; `claim("merged")` on a fresh machine raises ValueError; a backwards transition (submitted to verified_locally) raises.

## Check 11, independent verifier: PASS

The verifier's report is accurate. I spot-checked five of its claims myself, not by trusting its summaries:

1. Suite re-run 30/30 with byte-identical test-results.json: confirmed exactly. My re-run exits 0 with `total: 30/30 tests pass`, and the sha256 `aff2fe2a7c788deb1b9fcfa7d381d2992072cb7b1d04d6b13dd107a0b2d252ac` matches before and after my run, matching the re-verifier's stated hash.
2. R-142, R-500, and G-PASS receipt contents: confirmed field by field with my own script. Decisions, signals, reasons, pr_call values, and detector versions all match the re-verifier's report exactly.
3. Repo state: confirmed with read-only git commands in `~/workspace/handover-repo`. Current branch `rules/tautology-detector` at `6608f08d3a272517603d32e463875d0f18958626`; main ref at `3c581e0e8a104436f810eff224386d24138c238e`; origin/main tracking ref stale at `3c581e0e8a104436f810eff224386d24138c238e`; live origin/main via `git ls-remote origin main` at `6608f08d3a272517603d32e463875d0f18958626`; `git status --porcelain=v1` shows exactly one line, `?? skills/handover/harness/`. Harness files all dated Nov 28 09:16, no `decisions.log`, no new files. `skills/handover/submitter/` does not exist in the repo yet, which is expected: placement is run-order step 6, after verifier and judge.
4. V-1 fix: confirmed. `receipts/` holds 10 files for the 10 bundles, 10 distinct, and my script confirmed each filename's digest suffix equals that receipt's `bundle_digest[:8]` for all 10.
5. V-3 fix: confirmed. README.md line 5 reads "Judge verdict: pending." No DONE verdict claim remains in README.md.

Ruling on the corrected check-11 wording (sensitivity a): the correction is legitimate, not a relaxed bar. The first verifier failed check 11 on the literal bar "local main must still be at 6608f08". The measured pre-existing state is that the local main ref sits at 3c581e0 by deliberate decision (Job 2 pushed from the branch; main was never fast-forwarded locally), while HEAD on branch rules/tautology-detector is at 6608f08 and live origin/main is at 6608f08. The operative purpose of check 11 was always that Job 3 changed nothing in the repo tree and left the harness untouched. The corrected bar states the ref facts accurately and keeps that operative requirement intact: git status shows only the pre-existing untracked harness dir, and Job 3 changed nothing. Requiring a fetch or fast-forward of main would be a new action outside this job's envelope, which explicitly forbids checkout and reset. The stale tracking ref remains a real item, recorded as Gap J-3 below, owned by the next run coordinator. It is pre-existing, not caused by Job 3, and it does not change any gate outcome.

Note on the re-verifier's two cosmetic leftovers: both are absent from the current files. stage2-manifest.md contains no occurrence of D-FORMAL-ONLY (grep count 0; run-order step 2 lists D-NULL), and README.md line 49 now reads "Runs the full suite: 30 tests". Whatever the re-verifier saw, the current files are clean on both points.

## Check 12, judge verdict: PASS

This verdict, written in a fresh context from the artifact, the predicate, and the evidence only. It says DONE with all 12 checks passing, because checks 1 through 11 each pass on evidence the judge observed directly.

---

## Totals

- Check 1, single entry, stdlib-only, no network: PASS.
- Check 2, two-key gate: PASS.
- Check 3, detector wired in: PASS.
- Check 4, Erdos 142 replay blocked: PASS.
- Check 5, Erdos 500 replay blocked: PASS.
- Check 6, genuine candidate passes: PASS.
- Check 7, degraded and null block: PASS.
- Check 8, Lean term mapping: PASS.
- Check 9, F7 dynamic runner: PASS.
- Check 10, types T2, T3, T4: PASS.
- Check 11, independent verifier: PASS.
- Check 12, judge verdict: PASS.
- Total: 12 of 12 PASS, 0 FAIL.

## Gaps (recorded, not passed)

- Gap A (from the manifest, confirmed): the F7 dynamic half has never run against real Lean. Lean is absent here. Owner: Job 5 proof run. Next step: run the opaque-target test on a real QuestionValue task with a real Lean proof.
- Gap B (from the manifest, confirmed): the Erdos Lean sources in this job are reconstructions from the PR descriptions in stage1-failure-analysis.md, not the actual PR files. The Lean files say so in their own headers. Owner: Job 5 proof run. Next step: replay with the real PR bundles when a real task runs.
- Gap C (from the manifest, confirmed): the PR client is a recording stand-in. No real PR is opened in this job. Owner: Job 4/Job 5. Next step: wire the real GitHub PR call behind the ClearedForPR boundary when the submitter ships.
- Gap J-1 (new, minor): the local `origin/main` tracking ref is stale at 3c581e0 while live origin/main is at 6608f08. Pre-existing, not caused by Job 3. Owner: next run coordinator. Next step: fetch so the local main and tracking refs reflect the live remote. No checkout or reset was run by this judge.
- Gap J-2 (new, minor): F7 opaquess the submitted answer definition, not the problem target definition (r_k, cliqueExtremalNumber). Documented as an open question for Job 5 in f7.py and the decision trail. Owner: Job 5 proof run. Next step: decide on a real task whether the target definition should also be opaqued.
- Gap J-3 (new, minor): `submitter.py:37` imports `field` from dataclasses and never uses it. Cosmetic only. Owner: Job 3 coordinator, next touch of the file.

## Rulings on the known sensitivities

- (a) Check-11 correction: legitimate, not a relaxed bar. The corrected wording states the measured pre-existing ref state exactly (main ref 3c581e0 by deliberate decision, current branch rules/tautology-detector at 6608f08, tracking ref stale) and keeps the operative requirement, that Job 3 changed nothing in the tree, intact. I verified every ref value myself with read-only git commands. The stale tracking ref is recorded as Gap J-1.
- (b) F7 never run against real Lean, and the Erdos Lean sources are reconstructions: the job is DONE with both recorded as gaps. The predicate's bars for checks 8 and 9 were written to accept stub-tested F7 plus an honest not_run record and reconstruction-based mapping fidelity, and the stage-1 scope explicitly excludes a real Lean run and the real PR files. The gaps are carried to Job 5 with named owners and next steps, not hidden. What would change this ruling: if any report or receipt had claimed a real Lean run, or presented the reconstructions as the actual PR files, that would be a failure. Neither happened; the gap is stated in the manifest, the stage-1 package, the README, the code docstrings, the receipts, and the Lean file headers.
- (c) Fix cycles changed the parser and the receipt filename after the first run: the re-verification covers them, and I re-confirmed both myself. The dotted-chain folding fix is exercised by the mapping tests on `erdos142.lean`, which uses the exact `.powerset.filter` construct that failed in the first run, and my independent mapper run reproduces the exact signals. The receipt filename fix is exercised by the receipts-one-per-bundle test, and my own receipt read confirms 10 distinct files with digest suffixes matching each receipt's bundle_digest. Both fixes were design errors fixed in the code and re-run, per the manifest's run order, with no signal or gate added after a run to make a case pass.

## What would close the gaps

- Gaps A, B, C, and J-2 close in the Job 5 proof run: a real QuestionValue task with a real Lean proof, real PR bundles, and a decision on opaquing the target definition.
- Gap J-1 closes with a fetch by the next run coordinator.
- Gap J-3 closes by deleting the unused import on the next touch of submitter.py.
- None of these is a condition on this DONE verdict; they are the recorded next steps for later jobs.
