# Stage 2 manifest, Job 4: degraded mode never submits

- Run: stage2-erdos-job4-no-degraded-2026-11-28-01.
- Predicate: pred-erdos-job4-v01.
- Date: Nov 28, 2026.
- Budget: $2 hard cap. Expected cost $0.00.

## How the hardened gate decides

One entry point, `submit(bundle)`, as in Job 3, with these Job 4 changes, in order:

1. Bundle valid (T1, T2). Unchanged from Job 3.
2. PR client guard (new). If the PR client is missing or has no callable create_pr, the submission blocks with pr_client_unavailable and a receipt is written. A missing piece of infrastructure never becomes a crash after a receipt.
3. Lease (A4, hardened). Lease must be present, id a non-empty UUID-format string, active true, and, when expires_at is present, it must parse as ISO 8601 and lie in the future. Expired blocks with lease_expired. Malformed expires_at blocks with lease_expires_malformed. Zero network calls on this path.
4. Formal key (Key 1). Unchanged from Job 3.
5. Mapping, then detector (L1 to L4). Unchanged from Job 3. Detector unavailable blocks with detector_unavailable.
6. Substance key (Key 2). Unchanged from Job 3. Null blocks by default (A5).
7. F7 dynamic. Unchanged from Job 3. Suspicious or error blocks.
8. Receipt (A6). Written before any PR call, as in Job 3. Receipt version 1.1 adds a pr_attempt field, null unless a PR attempt failed.
9. PR call, only on SUBMIT, only through GitHubPRClient with a ClearedForPR. The client verifies the cleared record is bound to a genuine submit() receipt for this exact bundle (receipt decision SUBMIT, receipt bundle_digest equals the canonical digest of the bundle, receipt completion_state verified_locally, receipt pr_call still null). It validates the payload (repo owner/name, base, head, title non-empty) before any call. It refuses to call with no transport configured or no token from the provider. One attempt, no retry.
10. PR call failure fails closed. A raise or a non-2xx status rewrites the receipt on disk from SUBMIT to BLOCK with reason pr_call_failed, the state machine never transitions, and the returned record says BLOCK with pr_call None. No submission is claimed.

## Proof tests

- Real client boundary: the client refuses a raw dict, a raw bundle, a fabricated SUBMIT record with no receipt, a fabricated SUBMIT record with a mismatched digest, and a record whose receipt already has a PR call. Zero transport calls on every refusal. A genuine submit() record passes the binding check and calls the transport once.
- Genuine pass through the real path: G-REAL (G-PASS plus pr_target head, title, body) submits through GitHubPRClient with a fake transport. Exactly one transport call, method POST, URL https://api.github.com/repos/lefttosolve2/open-math-agents/pulls, payload title, head, base, body correct, Authorization header present with the test token. Receipt pr_call carries the returned PR number and URL. Completion_state submitted. The test token appears nowhere in the receipt file, the record, the reasons, or the pr_call.
- Erdos replays through the real path: R-142 and R-500 BLOCK with zero transport calls, receipts naming the reasons.
- Degraded matrix: each variant BLOCKs with its named reason and zero transport calls: lease missing, malformed, inactive, expired, expires malformed; reviewer null, reviewer missing id, reviewer is solver; substance rejected, substance unclear; formal fail, sorry, admit, axiom outside allowlist; mapping incomplete; detector reject; F7 suspicious; detector unavailable; PR client none; invalid bundle; already submitted. A lease with a future expires_at passes the lease check.
- PR call failure: fake transport raises, and fake transport returns HTTP 500. Both BLOCK with pr_call_failed. The receipt file on disk, re-read, says BLOCK with pr_call_failed and completion_state verified_locally. No PR number is recorded anywhere.
- Payload validation: missing head, missing title, malformed repo (no slash) each BLOCK with pr_target_incomplete and zero transport calls.
- Token hygiene: the test token appears in no receipt, record, reason, or pr_call in any test.
- Job 3 regression: run_tests.py runs unchanged against the hardened code, exit 0, 30/30, same per-bundle decisions as Job 3.

## Predicate pred-erdos-job4-v01, 12 checks

- Check 1, real client boundary: only ClearedForPR accepted; raw dict and raw bundle raise; fabricated SUBMIT record with no receipt, with a mismatched digest, or with a receipt that already has a PR call raises at the real client; zero transport calls on every refusal; a genuine submit() record passes the binding check. PASS bar: all boundary tests pass, transport calls 0 on refusals, 1 on the genuine record.
- Check 2, genuine pass through the real path: G-REAL SUBMITs via GitHubPRClient with a fake transport; exactly one transport call; method, URL, and payload correct; Authorization header present; receipt pr_call carries the returned PR number and URL; completion_state submitted. PASS bar: decision SUBMIT, transport calls 1, payload and receipt fields exact.
- Check 3, Erdos replays block with zero transport calls: R-142 and R-500 BLOCK through the real client path, receipts naming the reasons, zero transport calls. PASS bar: both BLOCK, reasons match Job 3, transport calls 0.
- Check 4, degraded matrix blocks: every degraded variant in the proof tests BLOCKs with its named reason and zero transport calls; a future expires_at passes the lease check. PASS bar: all matrix tests pass.
- Check 5, PR call failure fails closed: transport raise and HTTP 500 both BLOCK with pr_call_failed; the receipt file on disk, re-read, says BLOCK with pr_call_failed and completion_state verified_locally; no PR number recorded; the state machine never transitions. PASS bar: both failure tests pass, receipt file verified by re-read.
- Check 6, payload validation fails closed: missing head, missing title, malformed repo each BLOCK with pr_target_incomplete and zero transport calls. PASS bar: all three pass.
- Check 7, token hygiene: the test token appears in no receipt, record, reason, or pr_call in any test. PASS bar: token string absent from every receipt file written by the Job 4 suite and from every returned record.
- Check 8, Job 3 regression: the unchanged 30-test suite passes against the hardened code, exit 0, 30/30, same per-bundle decisions as Job 3. PASS bar: run_tests.py exit 0 with total 30/30.
- Check 9, import hygiene: urllib appears only in pr_client.py; submitter.py, lean_map.py, f7.py remain free of socket, urllib, requests, and http imports and of eval/exec (subprocess only in f7.py); no test constructs GitHubPRClient without a fake transport; api.github.com appears in pr_client.py and only in the EXPECTED_URL constant in run_tests_job4.py. PASS bar: all hygiene tests pass.
- Check 10, lease expiry: expired blocks with lease_expired, malformed expires_at blocks with lease_expires_malformed, future expires_at passes the lease check. PASS bar: all three lease tests pass.
- Check 11, independent verifier: a verifier in a fresh context re-runs both suites, re-reads the code, and confirms every result, the import claims, the receipt contents, and that the repo tree is unchanged except the intended files. Pre-existing state: current branch rules/submission-choke-point at b25a60f, main ref at 3c581e0, origin/main tracking ref stale at 3c581e0, live origin/main at b25a60f, only untracked item the pre-existing skills/handover/harness/ dir. PASS bar: verifier report confirms all, exit 0, and git status shows only the pre-existing untracked harness dir.
- Check 12, judge verdict: a judge in a fresh context, from artifact, predicate, and evidence only, returns DONE. PASS bar: judge-verdict.md says DONE with all 12 checks passing.

## Run order

1. U1 to U4 code: harden submitter.py (lease expiry, PR client guard, PR failure fail-closed, version 0.2.0, receipt 1.1, remove unused field import), new pr_client.py (real GitHub client, injectable transport, no default live transport).
2. U5 to U6 tests: run_tests_job4.py (boundary, genuine real-path pass, degraded matrix, PR failure, payload validation, token hygiene, import hygiene, ClearedForPR compatibility pin), G-REAL constructed in-test from G-PASS plus pr_target head, title, body.
3. U7 regression: run run_tests.py unchanged against the hardened code until 30/30. No signal or gate is added after a run to make a case pass. A failing case is a design error, fixed in the code and re-run.
4. Verifier subagent, independent re-run and checks 1 to 11.
5. Judge subagent, fresh context, check 12.
6. Commit on branch rules/no-degraded-submit, push via gh_replay.py (dry-run first), verify the branch live via API. No merge. The merge question goes back to Richardson through the parent.

## Placement

- Changed files in skills/handover/submitter/: submitter.py (hardened, 0.2.0), pr_client.py (new), run_tests_job4.py (new), README.md (updated to 0.2.0 with the real client and the degraded matrix). Job 3 files run_tests.py, lean_map.py, f7.py, bundles/, lean/, tests/ unchanged.
- Run records in docs/runs/erdos-job4-no-degraded-2026-11-28/.
- Harness dir untouched. Justification: same as Job 3, the harness is a general manifest and action checker, not a submission gate. Job 4 hardens the submitter; it does not touch the harness.

## Gaps already known

- Gap A (from Job 3), F7 dynamic has never run against real Lean. Lean is absent here. Owner: Job 5 proof run. Next step: run the opaque-target test on a real QuestionValue task with a real Lean proof.
- Gap B (from Job 3), the Erdos Lean sources are reconstructions from the PR descriptions, not the actual PR files. Owner: Job 5 proof run. Next step: replay with the real PR bundles when a real task runs.
- Gap C (from Job 3), the PR client was a recording stand-in. Owner: this job. Next step: wire the real GitHub PR call behind the ClearedForPR boundary. This job closes the wiring half; a real PR is still never opened in tests.
- Gap J-3 (from Job 3), submitter.py imports field and never uses it. Owner: this job. Next step: delete the unused import when touching the file. This job closes it.
- Gap D, run_tests.py results metadata still says submitter_version 0.1.0. The file is left byte-identical on purpose so the Job 3 suite runs unchanged. Owner: Job 5. Next step: update the metadata string when the suite is next touched.
- Gap E, the real client has never made a live GitHub call. No test constructs it with a live transport. Owner: Job 5 proof run. Next step: a supervised live call behind the gate, with a human watching, on a real task.
