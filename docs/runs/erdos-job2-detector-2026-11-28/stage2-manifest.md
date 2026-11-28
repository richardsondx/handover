# Stage 2 manifest, Job 2: build the deterministic tautology detector

- Run: stage2-erdos-job2-detector-2026-11-28-01.
- Predicate: pred-erdos-job2-v01, unchanged from Stage 1.
- Date: Nov 28, 2026.
- Stage 1: stage1-package.md in this folder.

## Kit

- Kit: no kit was created or used. No field kit applies to a detector build.

## Tools and targets allowlist

- Python 3, stdlib only, in this run folder only. No pip, no network.
- Read tools, in workspace/handover-erdos-misstated-analysis-2026-11-28, workspace/handover-erdos-job1-commit-2026-11-28, and workspace/handover-repo/skills/handover/references/verification.md only.
- Write tools, in this run folder only.
- Risk: running local Python is low, no network call, no file change outside this folder.

## Failure threshold

- N is 3. When the same tool fails 3 times in a row, stop retrying it and escalate to the human.

## Predicate version

- pred-erdos-job2-v01. Checks 1 to 9, all must pass.

## Limits

- Cost: $2 hard cap. $0.30 held back for verification and the dead-end report.
- Timebox: 1 hour wall.
- Fix attempts: 5, shared across units.
- Spawns: 2, one verifier and one judge.
- Commit: denied. Push: denied. Merge: denied. Branch creation: denied. Network calls: denied. Paid model calls: denied.

## Budget ledger

- Ledger file: budget-ledger.md in this folder.
- Spend to date: $0.00.

## Per-unit list

- Unit 1, test set first: output test-cases.json, owner coordinator, check: 20 cases, known plus hold-out, written before detector code, passes: failing until verifier confirms. (Corrected Nov 28, 13:44 EST: the count was 19 in this manifest before H-MAX was added. The suite holds 20 cases.)
- Unit 2, detector: output detector.py, owner coordinator, check: verdict is a pure function of candidate structure, passes: failing until suite runs.
- Unit 3, suite run: output test results in verification-report.md, owner coordinator, check: every case verdict matches its expected verdict, passes: failing until all 20 match. (Corrected Nov 28, 13:44 EST: was 18, suite holds 20.)
- Unit 4, rename probe: output probe result in verification-report.md, owner coordinator, check: verdicts unchanged after renaming symbols and ids, passes: failing until probe runs.
- Unit 5, fresh verifier: output verification-report.md, owner verifier, check: rerun the suite and the probe independently, passes: failing until done.
- Unit 6, judge: output judge-verdict.md, owner judge, check: verdict from artifact, predicate, and evidence only, passes: failing until done.

## Decision trail

- Trail file: decision-trail.log in this folder. One line per decision, tab separated: timestamp, phase, decision, why, evidence pointer, result.
