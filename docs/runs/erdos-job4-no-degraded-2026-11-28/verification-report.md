# Verification report, Job 4: degraded mode never submits

- Run: stage2-erdos-job4-no-degraded-2026-11-28-01.
- Predicate: pred-erdos-job4-v01.
- Date: Nov 28, 2026.
- Verifier: Job 4 coordinator (this run). An independent verifier subagent re-checks all of this afterwards; this report is the coordinator's own first verification.

## Result

- Job 4 suite: 41 of 41 tests pass, exit 0.
- Job 3 regression suite: 30 of 30 tests pass, exit 0, test-results.json sha256 aff2fe2a7c788deb1b9fcfa7d381d2992072cb7b1d04d6b13dd107a0b2d252ac, byte-identical to the hash Job 3 recorded.
- No fix cycle changed a gate after a run. Two fix cycles changed the hygiene test only (it flagged its own implementation lines). A third fix cycle, after independent verification, fixed a stale receipt filename on the fail-closed path: _block_after_submit now renames the file from _SUBMIT_ to _BLOCK_. Both suites were re-run after the fix with the same totals, and the Job 4 results hash is unchanged. The independent verifier's report covers the pre-fix code; the judge must verify the rename behavior directly.

## Evidence

- Suite run: `cd ~/workspace/handover-erdos-job4-no-degraded-2026-11-28 && python3 run_tests_job4.py`. Output ends `total: 41/41 tests pass`. test-results-job4.json records 41 passed, 0 failed.
- Per-test results: boundary refuses-raw-dict pass, refuses-raw-bundle pass, refuses-fabricated-no-receipt pass, refuses-fabricated-bad-digest pass, refuses-fabricated-used-receipt pass, boundary zero calls pass, boundary genuine record pass. Genuine real path pass: SUBMIT, 1 transport call, pr 42. Matrix: lease-missing, lease-malformed, lease-inactive, lease-expired, lease-expires-malformed pass with their named reasons and 0 transport calls; lease-future-expires passes as SUBMIT with 1 transport call; reviewer-null, reviewer-verdict-null, reviewer-missing-id, reviewer-is-solver, substance-rejected, substance-unclear pass; formal-fail, sorry-present, admit-present, axiom-outside-allowlist pass; mapping-incomplete pass; erdos-142-replay pass with lease_missing, reviewer_null, and the three tautology reasons; erdos-500-replay pass with the two tautology reasons; f7-suspicious pass; detector-unavailable pass; pr-client-none pass; bundle-invalid pass; already-submitted pass. Failure: pr-failure-raise pass, pr-failure-500 pass, both BLOCK pr_call_failed with the receipt file re-read as BLOCK. Payload: missing-head, missing-title, malformed-repo pass with pr_target_incomplete and 0 transport calls. Hygiene: token absent from receipts, imports clean. Compat: ClearedForPR Job 3 shape constructs. Regression: Job 3 suite 30/30.
- Receipt spot checks (read from receipts4/ by hand): the genuine receipt carries decision SUBMIT, pr_call pr_number 42, pr_url https://github.com/lefttosolve2/open-math-agents/pull/42, completion_state submitted, detector_version 0.1.0, submitter_version 0.2.0, pr_attempt null, and no TEST-TOKEN-4 string anywhere in the file. A pr-failure-500 receipt carries decision BLOCK, reasons [pr_call_failed], pr_call null, completion_state verified_locally, pr_attempt status failed with reason pr_call_failed.
- Import check: grep of the package files shows urllib imported only in pr_client.py. submitter.py, lean_map.py, f7.py import no socket, urllib, requests, or http. subprocess appears only in f7.py. No eval( or exec( in any package file.
- Token check: grep for TEST-TOKEN-4 across receipts4/*.json returns nothing. The token appears only in run_tests_job4.py as the fake provider value and in the fake transport's recorded headers, which are test-only logs, never receipts.
- Regression check: run_tests.py ran unchanged (byte-identical to the Job 3 copy) against the hardened submitter.py and passed 30/30 with the same per-bundle decisions. test-results.json is byte-identical to Job 3's recorded hash.
- Repo state: no repo file was changed by this job before the commit step. Current branch rules/submission-choke-point at b25a60f. Main ref at 3c581e0. Origin/main tracking ref stale at 3c581e0. Live origin/main at b25a60f. Git status shows only the pre-existing untracked skills/handover/harness/ dir. The harness dir was not read for code and not touched.

## Checks

- Check 1, real client boundary: PASS. All six boundary tests pass; transport calls 0 on refusals, 1 on the genuine record.
- Check 2, genuine pass through the real path: PASS. SUBMIT, 1 transport call, method POST, URL exact, payload title, head, base exact, Authorization header present, receipt pr_number 42 and pr_url exact, completion_state submitted.
- Check 3, Erdos replays block with zero transport calls: PASS. R-142 and R-500 BLOCK through the real client path with the Job 3 reasons and 0 transport calls.
- Check 4, degraded matrix blocks: PASS. All 24 matrix tests pass with their named reasons and 0 transport calls (1 for the future-expires positive control, which submits).
- Check 5, PR call failure fails closed: PASS. Both failure tests BLOCK with pr_call_failed; the receipt file on disk, re-read, says BLOCK with completion_state verified_locally and no PR call.
- Check 6, payload validation fails closed: PASS. All three BLOCK with pr_target_incomplete and 0 transport calls.
- Check 7, token hygiene: PASS. The test token is absent from every receipt file and every returned record.
- Check 8, Job 3 regression: PASS. 30/30, exit 0, byte-identical test-results.json hash to Job 3.
- Check 9, import hygiene: PASS. urllib only in pr_client.py; no test builds the real client without a fake transport; api.github.com in pr_client.py and only in the EXPECTED_URL constant in the test file.
- Check 10, lease expiry: PASS. Expired blocks, malformed expires_at blocks, future expires_at submits.
- Check 11, independent verifier: PENDING. A verifier subagent in a fresh context re-runs both suites and re-checks this report.
- Check 12, judge verdict: PENDING. A judge subagent in a fresh context returns DONE or not.

## Gaps carried

- Gap A (Job 3), F7 dynamic never run against real Lean. Owner: Job 5.
- Gap B (Job 3), Erdos Lean sources are reconstructions. Owner: Job 5.
- Gap E (new), the real client has never made a live GitHub call. Owner: Job 5.
- Gap D (new), run_tests.py results metadata still says submitter_version 0.1.0. Cosmetic. Owner: Job 5.
- Fix cycle 3 (post-verification): the independent verifier observed that receipts rewritten to BLOCK kept a _SUBMIT_ filename. _block_after_submit now renames the file from _SUBMIT_ to _BLOCK_ and returns the new path, and the failure tests now assert the _BLOCK_ filename and the absence of the stale _SUBMIT_ file. Both suites re-run after the fix: 41/41 and 30/30, Job 4 results hash unchanged (1f6fcf0b38437d24ec6d16828de1036f522d0614d178c6177f657ec2c44cc1d8). The 3 _SUBMIT_ files left in receipts4/ are genuine SUBMIT receipts (content SUBMIT); the 2 pr-failure receipts are _BLOCK_ files with content BLOCK.
