# Judge verdict, Job 4: degraded mode never submits

- Run: stage2-erdos-job4-no-degraded-2026-11-28-01.
- Predicate: pred-erdos-job4-v01, 12 checks.
- Date: Nov 28, 2026.
- Judge: judge subagent, fresh context. Did not build or verify this artifact. No code, bundle, or test file was modified. The only file written by this judge in the run folder is this verdict. Two scratch scripts were written outside the run folder at /tmp/judge_boundary.py (run once) and /tmp/judge_receipts / /tmp/judge_prfail receipt dirs (fresh dirs for my own probes).
- Cost: $0. No paid calls. Only local `python3` runs, file reads, and read-only `git` commands.

## What I did

1. Read stage1-package.md, stage2-manifest.md, verification-report.md, independent-verification-report.md, submitter.py, pr_client.py, run_tests_job4.py, run_tests.py, README.md, and the spec source stage2-improvement-direction.md (fixes A4 and A5) in full.
2. Recorded sha256 hashes before running anything, then re-ran both suites myself and recorded exit codes, totals, and hashes after.
3. Re-ran the real-client boundary myself with my own probe script (/tmp/judge_boundary.py): fabricated SUBMIT with mismatched digest, fabricated SUBMIT with no receipt, genuine submit() record.
4. Read receipts in receipts4/ field by field myself: the genuine SUBMIT receipt, both pr-failure receipts, the R-142 and R-500 receipts, and the payload-validation receipts.
5. Verified the fix cycle 3 rename directly with my own PR-failure runs in a fresh dir: both failure modes, filename on disk, content, and absence of any stale _SUBMIT_ file.
6. Ran my own import greps and my own token grep over the receipts and the run folder.
7. Compared the Job 3 suite file and its bundles, lean sources, and tests against the Job 3 run folder byte by byte, and diffed submitter.py against the Job 3 copy.
8. Checked repo state with read-only git commands only. Did not touch the harness dir. Ran no harness code.
9. Scanned the reports, code, and receipts for any claim that a real PR was opened or a real Lean run happened.

## Hashes, before and after my runs

Before any run (recorded by me):

- test-results.json: aff2fe2a7c788deb1b9fcfa7d381d2992072cb7b1d04d6b13dd107a0b2d252ac
- test-results-job4.json: 1f6fcf0b38437d24ec6d16828de1036f522d0614d178c6177f657ec2c44cc1d8
- run_tests.py: a6053e7c06e9e51035b2b30078630d5c18767f3e369894df351b12bd0ccf92c1
- lean_map.py: 1e010328447b7df0e31d8cf7e0d548eb5be8eb50829100d26662a2ae47636e5e
- f7.py: cd7a66dbca5fbbe3a55e1baec085deb8154b5d034a8b1f51908e7031fba716ca

After my `python3 run_tests_job4.py` run and my `python3 run_tests.py` run, both results hashes are byte-identical to the above. The Job 3 folder copies hash identically: test-results.json aff2fe2a7..., run_tests.py a6053e7c..., lean_map.py 1e010328..., f7.py cd7a66db....

## Suite re-runs (my own runs, exit codes observed)

- `python3 run_tests_job4.py`: exit 0, output ends `total: 41/41 tests pass`. test-results-job4.json reads 41 passed / 41 total, submitter_version 0.2.0, zero failed.
- `python3 run_tests.py` (standalone, after the Job 4 run): exit 0, output ends `total: 30/30 tests pass`. test-results.json reads 30 passed / 30 total, submitter_version 0.1.0 (the known cosmetic staleness, Gap D), zero failed. Per-bundle decisions match Job 3 exactly: R-142 BLOCK with lease_missing, reviewer_null, tautology:S-ENUM-1, tautology:S-ENUM-2, tautology:S-NOADD-1; R-500 BLOCK with tautology:S-ENUM-1, tautology:S-ENUM-3; G-PASS SUBMIT with 1 PR call; all D- bundles BLOCK with their Job 3 reasons.

## The 12 checks

### Check 1, real client boundary: PASS

- Suite output on my run: `refuses-raw-dict` PASS (TypeError), `refuses-raw-bundle` PASS (TypeError), `refuses-fabricated-no-receipt` PASS (ValueError), `refuses-fabricated-bad-digest` PASS (ValueError), `refuses-fabricated-used-receipt` PASS (ValueError), `boundary zero calls after refusals: 0`, `boundary genuine record passes binding, transport calls=1`.
- My own probe script (/tmp/judge_boundary.py, fake transport, token TEST-TOKEN-4): fabricated SUBMIT with bundle_digest `0`*64 raised `ValueError: ClearedForPR receipt digest does not match bundle`, transport calls 0. Fabricated SUBMIT with no receipt raised `ValueError: ClearedForPR is not bound to a SUBMIT receipt`, transport calls still 0. A genuine submit() record (decision SUBMIT, reasons []) passed the binding check: 1 transport call, POST to https://api.github.com/repos/lefttosolve2/open-math-agents/pulls, Authorization header present, returned pr_number 42.
- I also read pr_client.py: the binding check requires a dict record with decision SUBMIT, a dict receipt with decision SUBMIT, receipt bundle_digest equal to the canonical digest of the bundle, completion_state verified_locally, and pr_call still null, before any payload validation or transport use.

### Check 2, genuine pass through the real path: PASS

- Suite output on my run: `genuine real path: SUBMIT, 1 call, pr 42`.
- Receipt read by me, field by field, file `receipts4/Erdos500.turan-density_SUBMIT_2026-11-28T202246u611192p0000_6ae0fa53.json`: decision SUBMIT, reasons [], pr_call transport github, repo lefttosolve2/open-math-agents, base main, head handover/erdos-500-genuine, title "Erdos 500: genuine closed form 5/9", pr_number 42, pr_url https://github.com/lefttosolve2/open-math-agents/pull/42, completion_state submitted, detector_version 0.1.0, submitter_version 0.2.0, receipt_version 1.1, pr_attempt null, bundle_digest 6ae0fa53f129419960e1d72ec9ce6b5510bc87151ab66a3752d1b1ed304b9e73, no TEST-TOKEN-4 string in the file.
- My boundary probe independently confirmed method POST, exact URL https://api.github.com/repos/lefttosolve2/open-math-agents/pulls, Authorization header `Bearer TEST-TOKEN-4`, body title/head/base correct, 1 transport call.

### Check 3, Erdos replays block with zero transport calls: PASS

- Suite output on my run: `erdos-142-replay: BLOCK ['lease_missing', 'reviewer_null', 'tautology:S-ENUM-1', 'tautology:S-ENUM-2', 'tautology:S-NOADD-1'] transport 0`; `erdos-500-replay: BLOCK ['tautology:S-ENUM-1', 'tautology:S-ENUM-3'] transport 0`.
- Receipts read by me: R-142 file `receipts4/Erdos142.erdos_142_BLOCK_2026-11-28T202246u645796p0000_c4cc51e9.json`, decision BLOCK, reasons lease_missing, reviewer_null, tautology:S-ENUM-1, tautology:S-ENUM-2, tautology:S-NOADD-1 (same set as Job 3), pr_call null, completion_state verified_locally. R-500 file `receipts4/Erdos500.erdos_500_BLOCK_2026-11-28T202246u648140p0000_bc714a60.json`, decision BLOCK, reasons exactly [tautology:S-ENUM-1, tautology:S-ENUM-3], pr_call null, completion_state verified_locally.

### Check 4, degraded matrix blocks: PASS

Suite output on my run, every variant BLOCK with its named reason and 0 transport calls (future-expires is the positive control, SUBMIT with 1 call):

- lease-missing [lease_missing], lease-malformed [lease_id_malformed], lease-inactive [lease_inactive], lease-expired [lease_expired], lease-expires-malformed [lease_expires_malformed], lease-future-expires SUBMIT [] transport 1.
- reviewer-null [reviewer_null], reviewer-verdict-null [reviewer_null], reviewer-missing-id [reviewer_missing], reviewer-is-solver [reviewer_is_solver], substance-rejected [substance_rejected], substance-unclear [needs_human].
- formal-fail [formal_fail], sorry-present [sorry_present], admit-present [admit_present], axiom-outside-allowlist [axiom_outside_allowlist:Fake.axiom], mapping-incomplete [mapping_incomplete], f7-suspicious [f7_suspicious], detector-unavailable [detector_unavailable], pr-client-none [pr_client_unavailable], bundle-invalid [invalid_bundle], already-submitted [already_submitted].
- All 24 matrix tests plus the replays passed in the suite; the full Job 4 suite total is 41/41 with zero failures.

### Check 5, PR call failure fails closed: PASS

- Suite output on my run: `pr-failure-raise: BLOCK pr_call_failed`, `pr-failure-500: BLOCK pr_call_failed`.
- Receipts re-read from disk by me: raise case `receipts4/Erdos500.turan-density_BLOCK_2026-11-28T202246u668225p0000_6ae0fa53.json`, decision BLOCK, reasons [pr_call_failed], pr_call null, completion_state verified_locally, pr_attempt {status failed, reason pr_call_failed, detail ConnectionError}. HTTP 500 case `receipts4/Erdos500.turan-density_BLOCK_2026-11-28T202246u670302p0000_6ae0fa53.json`, decision BLOCK, reasons [pr_call_failed], pr_call null, completion_state verified_locally, pr_attempt {status failed, reason pr_call_failed, detail PRClientError}. No PR number is recorded in either receipt. The state machine never transitions: completion_state stays verified_locally in both the receipt file and the returned record.
- Fix cycle 3 rename, verified by my own runs (see the sensitivity ruling below): both failure receipts now carry `_BLOCK_` filenames, and no stale `_SUBMIT_` file for those receipts remains.

### Check 6, payload validation fails closed: PASS

- Suite output on my run: `payload-missing-head: BLOCK ['pr_target_incomplete']`, `payload-missing-title: BLOCK ['pr_target_incomplete']`, `payload-malformed-repo: BLOCK ['pr_target_incomplete']`, all with 0 transport calls (the suite asserts transport calls 0 for each).
- Receipts re-read by me: missing-head receipt pr_attempt {status failed, reason pr_target_incomplete, detail "pr_target head is missing"}; missing-title, detail "pr_target title is missing"; malformed-repo, detail "pr_target repo 'noslash' is not owner/name". All three decision BLOCK, pr_call null, completion_state verified_locally, filenames `_BLOCK_`.

### Check 7, token hygiene: PASS

- `grep -rn "TEST-TOKEN-4" receipts receipts4/` returns no matches.
- `grep -rln "TEST-TOKEN-4"` across the whole run folder matches only run_tests_job4.py (the fake provider value) and verification-report.md and independent-verification-report.md (prose mentions). It matches no receipt file.
- Suite output on my run: `hygiene token in receipts: absent`, PASS. The suite's genuine test also asserts the token is absent from the JSON of the returned record and of pr_call; it passed. My boundary probe confirmed the genuine receipt file has no token string.

### Check 8, Job 3 regression: PASS

- run_tests.py exit 0, 30/30, on my standalone run (output listed above under "Suite re-runs").
- test-results.json sha256 aff2fe2a7c788deb1b9fcfa7d381d2992072cb7b1d04d6b13dd107a0b2d252ac before my runs, after my Job 4 run, and after my standalone Job 3 run, and identical to the Job 3 folder's test-results.json hash. Per-bundle decisions match Job 3 exactly (listed above).
- run_tests.py is byte-identical to the Job 3 copy: sha256 a6053e7c06e9e51035b2b30078630d5c18767f3e369894df351b12bd0ccf92c1 in both folders. lean_map.py and f7.py are also byte-identical to the Job 3 copies, and `diff -r` is clean for bundles/, lean/, and tests/.

### Check 9, import hygiene: PASS

My own greps, not the suite's:

- urllib imports: only pr_client.py lines 37-38 (`import urllib.error`, `import urllib.request`). No urllib import in submitter.py, lean_map.py, f7.py, run_tests.py, or run_tests_job4.py (the word urllib appears in the test files only inside the hygiene check's own string literals).
- No socket, requests, or http imports in any of the six files (checked import-statement lines; the only network-related imports anywhere are the two urllib lines in pr_client.py).
- subprocess import: only f7.py line 36 among the gate package files (submitter.py, lean_map.py, pr_client.py have none). run_tests_job4.py line 36 also imports subprocess, to spawn the Job 3 regression suite (line 648, `subprocess.run([sys.executable, "run_tests.py"], ...)`). That is test-runner plumbing, not gate code; the predicate's "subprocess only in f7.py" scope is the package files, where it holds. See the sensitivity ruling below.
- No eval( or exec( call in any file. The only matches for those strings are the hygiene checks' own string literals in run_tests.py line 346 and run_tests_job4.py line 582 (`for bad in ("eval(", "exec(")`). Excluding those two literal lines, grep finds nothing.
- api.github.com: pr_client.py line 42 (`API_BASE = "https://api.github.com"`) and run_tests_job4.py line 58 (the EXPECTED_URL constant) only, plus the hygiene check's own string literals in run_tests_job4.py lines 604 and 621. No api.github.com in submitter.py, lean_map.py, f7.py, or run_tests.py.
- GitHubPRClient construction: exactly one call site in the code under test, run_tests_job4.py line 124, inside real_client(), which always passes a transport (a FakeTransport by default). No test builds the real client without a fake transport. No test calls urlopen; the only urlopen is pr_client.py's urllib_transport definition, which is never passed as a transport anywhere (grep for `urllib_transport` finds only its own definition).
- Suite output on my run: `hygiene imports: clean`, PASS.

### Check 10, lease expiry: PASS

- Suite output on my run: lease-expired BLOCK [lease_expired], lease-expires-malformed BLOCK [lease_expires_malformed], lease-future-expires SUBMIT [] transport 1.
- I read the code: _parse_expires handles a trailing Z and naive timestamps (treated as UTC); _check_lease blocks with lease_expires_malformed when parsing fails and lease_expired when expires_at is at or before now; a lease with no expires_at is judged on active only, as documented in stage1-package.md. The future case (2099-01-01) submits through the real client path with exactly 1 transport call.

### Check 11, independent verifier: PASS

- The independent verifier report (independent-verification-report.md) confirms all of checks 1 to 10 on evidence it observed itself: its own suite runs (41/41 exit 0, 30/30 exit 0), its own boundary script, its own receipt reads and greps, byte-identical Job 3 files, and repo state (branch rules/submission-choke-point at b25a60f, main ref at 3c581e0, git status showing only the pre-existing untracked skills/handover/harness/ dir).
- I re-derived each of those claims independently rather than trusting the report, and each held: same hashes, same suite totals, same per-test results, same receipt fields (genuine pr 42, pr-failure BLOCK with pr_attempt failed, R-142 and R-500 reasons), same import and token claims, same regression byte-identity, same repo state (verified again below).
- The verifier's report covers the pre-fix code on the fix cycle 3 rename point only, and it flagged that point itself as Observation 1. The judge's own direct check of the rename is recorded under the sensitivity ruling below, not borrowed from the verifier.
- Repo state, read-only git commands only, in ~/workspace/handover-repo, observed by me: current branch rules/submission-choke-point at b25a60f5cace2e995aff4d3470935dcd6edb0f1a; main ref 3c581e0e8a104436f810eff224386d24138c238e; origin/main tracking ref 3c581e0e8a104436f810eff224386d24138c238e (stale, same as main); `git status --porcelain` shows only `?? skills/handover/harness/`, the pre-existing untracked dir. Working tree otherwise clean. I did not touch the harness dir and ran no harness code. No checkout, reset, or tree-changing command was run.

### Check 12, judge verdict: PASS

- This file is the judge verdict in a fresh context, from artifact, predicate, and evidence only. It says DONE with all 12 checks passing, which is the pass bar for check 12.

## Rulings on the known sensitivities

### (a) The two hygiene-test fix cycles changed only the test, not any gate

- Ruled: confirmed. decision-trail.log records fix cycle 1 (the hygiene check flagged its own api.github.com / urlopen lines and the EXPECTED_URL constant) and fix cycle 2 (the corrected check still scanned its own function span, now excluded). I diffed submitter.py against the Job 3 copy myself: the only changes are the documented hardening, version 0.2.0, receipt 1.1, pr_attempt field, removal of the unused `field` import, _parse_expires plus lease expiry enforcement, the PR client guard, the fail-closed PR call path with _block_after_submit, and the docstring note. No extra gate change appears. run_tests.py, lean_map.py, and f7.py are byte-identical to the Job 3 copies. The current hygiene test scans the test file outside its own function span, matching the trail's account. No gate behavior changed after any run as far as the code shows. Limitation, as the independent verifier also noted: the run folder has no version history, so the cycle-by-cycle diff cannot be re-derived from git; the trail log plus the current code shape is the available evidence, and both agree.

### (b) The fix cycle 3 rename landed after independent verification, and whether my own check of it is sufficient

- Ruled: sufficient, and it passes. The rename is a small, directly observable behavior, and I checked it myself rather than trusting any report: I ran a PR-failure case in both modes (transport raise, HTTP 500) in a fresh dir /tmp/judge_prfail with my own script. Both returned BLOCK with reasons [pr_call_failed], pr_call None, completion_state verified_locally. Both receipt files on disk are named `_BLOCK_` (Erdos500.turan-density_BLOCK_2026-11-28T202252u273681p0000_6ae0fa53.json for the raise, ...u275769... for the 500), their content says BLOCK with pr_call_failed and pr_attempt {status failed, reason pr_call_failed, detail ConnectionError / PRClientError}, and no stale `_SUBMIT_` file for either receipt remains in the dir. The suite's own failure tests now assert the `_BLOCK_` filename and the absence of the stale `_SUBMIT_` file, and they pass on my run. The 3 `_SUBMIT_` files left in receipts4/ after my suite runs are genuine SUBMIT receipts (content SUBMIT, completion_state submitted, pr_call present); I checked every receipts4/ file for filename/content mismatch and found none. The code change is confined to _block_after_submit (rename plus returning the new path), both suites re-ran after it at 41/41 and 30/30 with the results hashes unchanged, and the independent verifier's other 10 checks do not touch this path. That is enough to rule the rename done without a second independent verification pass.

### (c) The real client has never made a live GitHub call and the F7 dynamic half has never run against real Lean, both carried as gaps to Job 5

- Ruled: both carried as gaps, not passes, and neither is claimed otherwise anywhere. No report or receipt claims a real PR was opened or a real Lean run happened: my scan of the stage files, verification reports, README, submitter.py, and pr_client.py found only the statement that Lean is absent (lean and lake not found) and F7 stays stub-tested with an honest not_run record. No receipt claims completion_state merged. No test constructs GitHubPRClient without a fake transport, and urllib_transport is defined but never passed as a transport anywhere. `which lean lake` returns nothing in this environment, confirming Lean is absent here. These stay open as Gap A (F7 dynamic never run against real Lean), Gap B (Erdos Lean sources are reconstructions), and Gap E (real client never made a live GitHub call), all owned by Job 5.

## Coordinator's verification-report check

The coordinator's verification-report.md claims match what I observed, with no discrepancy I could find: 41/41 and 30/30, the test-results.json hash, the per-test results, the receipt spot checks (genuine pr 42, pr-failure-500 BLOCK with pr_attempt failed), the import and token claims, the regression byte-identity claim, and the repo state. I re-derived each of those independently rather than trusting the report, and each held. One wording note: the coordinator's report says the 3 `_SUBMIT_` files in receipts4/ are genuine SUBMIT receipts and the 2 pr-failure receipts are `_BLOCK_` files with content BLOCK; after my own suite runs the counts are the same (3 `_SUBMIT_`, all genuine SUBMIT content) and both pr-failure receipts are `_BLOCK_` files with BLOCK content, confirming the fix cycle 3 claim.

## Gaps carried (none is a pass)

- Gap A (from Job 3, carried): F7 dynamic has never run against real Lean. Lean is absent here. Owner: Job 5 proof run. Next step: run the opaque-target test on a real QuestionValue task with a real Lean proof.
- Gap B (from Job 3, carried): the Erdos Lean sources are reconstructions from the PR descriptions, not the actual PR files. Owner: Job 5 proof run. Next step: replay with the real PR bundles when a real task runs.
- Gap E (carried): the real client has never made a live GitHub call. No test constructs it with a live transport. Owner: Job 5 proof run. Next step: a supervised live call behind the gate, with a human watching, on a real task.
- Gap D (carried, cosmetic): run_tests.py results metadata still says submitter_version 0.1.0 while the code is 0.2.0. The file is left byte-identical on purpose. Owner: Job 5. Next step: update the metadata string when the suite is next touched.
- Observation (wording nuance, from the independent verifier, confirmed by me): run_tests_job4.py imports subprocess at line 36 to run the Job 3 regression suite as a subprocess. The predicate's "subprocess only in f7.py" holds for the gate package files (submitter.py, lean_map.py, f7.py, pr_client.py) but not literally for the test runner file. This is test plumbing, not a gate bypass, and the hygiene test as specified passed. Owner: none needed; if check 9 is ever reworded, scope it to the package files explicitly.

## Verdict

**DONE.** All 12 checks pass: 1 PASS, 2 PASS, 3 PASS, 4 PASS, 5 PASS, 6 PASS, 7 PASS, 8 PASS, 9 PASS, 10 PASS, 11 PASS, 12 PASS. No check fails. The carried gaps A, B, D, and E are recorded above with owners and next steps; a gap is not a pass, and none of them blocks this verdict because the predicate's pass bars are all met on evidence observed by this judge.

## What is waiting on others

- Commit and push: branch rules/no-degraded-submit, via gh_replay.py, after this verdict. No merge; the merge question goes back to Richardson through the parent.
- Job 5 proof run owns Gaps A, B, and E; Gap D is cosmetic and owned by Job 5.
