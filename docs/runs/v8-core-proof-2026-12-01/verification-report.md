# Verification Report v01: v8 Core Proof Run (U3, fresh verifier)

Date: 2026-12-01
Predicate: pred-v8-core-proof-v01, Stage 1 section 3 of stage1-package-v01.md.
Subject: repo-v8-SKILL.md, sha256 verified by my own run:
`46c9908aaf3c412a20dc6664a54c4c094c53417d8e401e7978e492b2f8287058  repo-v8-SKILL.md`
Method: all live files fetched fresh with gh_read.py (tree and file) into /tmp/v8verify. All hashes and checker runs below are my own.

## Item 1: Live run record files match staged copies. Result: pass

Live tree (gh_read tree) lists docs/runs/adaptive-gate-2026-12-01/ with 5 files: final-report.md 2200, judge-verdict.md 2731, proof-report.md 2271, stage1-package.md 6231, stage2-manifest.md 4630.

sha256, live fetch on the left, staged copy on the right:

```
6c44ccc5dc716bdf68e9a2caaea7f85007474ce3b24510aed034a8b63e53e47c  live/README.md
e3c22daf9e9df0555786265038fdb90649a1b52a795b9138605c3334c5e5efa0  live/final-report.md
44c18a6fff39f4b631a3282accac2284956d3445b738f4abe45ec99800542a02  live/judge-verdict.md
fb15c678324838025027dbb8315b1c69ade3ab5263b18a82e6a684545e156798  live/proof-report.md
ecc5ab78cebf9ee80a0cc669604d09eda013abec3b65533e5fa5340635c0bd6d  live/stage1-package.md
322ac9e8960d6a057e47b2e79c794e41ec07e28f867ef90385568309ac4fea81  live/stage2-manifest.md
6c44ccc5dc716bdf68e9a2caaea7f85007474ce3b24510aed034a8b63e53e47c  staged/README.md
e3c22daf9e9df0555786265038fdb90649a1b52a795b9138605c3334c5e5efa0  staged/final-report.md
44c18a6fff39f4b631a3282accac2284956d3445b738f4abe45ec99800542a02  staged/judge-verdict.md
fb15c678324838025027dbb8315b1c69ade3ab5263b18a82e6a684545e156798  staged/proof-report.md
ecc5ab78cebf9ee80a0cc669604d09eda013abec3b65533e5fa5340635c0bd6d  staged/stage1-package.md
322ac9e8960d6a057e47b2e79c794e41ec07e28f867ef90385568309ac4fea81  staged/stage2-manifest.md
```

All 5 record files and README.md match byte for byte. Push record commit 2daa19f7e983b558094909dcc434f5fe36fe8e37 is consistent with the live tree sizes.

## Item 2: Live README matches staged and holds the gate sentence. Result: pass

- sha256 live README.md equals staged README.md: 6c44ccc5dc716bdf68e9a2caaea7f85007474ce3b24510aed034a8b63e53e47c.
- Live README line 19, verbatim: "**Status in one line:** the v8 core is a draft and its proof run is still open. v7 is the last proven skill. All runs are supervised. There is no LICENSE file in this repo. The adaptive acceptance gate, added Dec 1, 2026, passed its own proof run the same day. Its checker rejects 8 seeded false-progress records and accepts 2 valid ones, under independent verification."
- The gate sentence matches the approved wording in the Stage 1 deliverable and Stage 2 plan. The core wording still says draft, as required before a judge PASS.

## Item 3: Repo checker on repo fixture copies. Result: pass

Checker fetched from the repo: scripts/check-acceptance-gate.py, 22,325 bytes. Fixtures fetched from scripts/fixtures-acceptance-gate/, 10 records plus expected-verdicts.json. My runs:

```
exit=1 lean_compiles_changed_quantified_target.json {"verdict": "reject", "reasons": ["obligation O1 quantifiers do not match clause C1 quantifiers", "evidence E1 is stale: target version or digest differs from the pinned target", "evidence E2 is stale: target version or digest differs from the pinned target"]}
exit=1 probe_claims_asymptotic_proof.json {"verdict": "reject", "reasons": ["status_claim uses 'proved exact' but no evidence of that kind is present", "status_claim claims proof without lean_kernel_axiom evidence", "status_claim adds scope term(s) outside the pinned target clauses and evidence scope_limit: asymptotic, sufficiently, large"]}
exit=1 question_encoding_self_approved.json {"verdict": "reject", "reasons": ["research completion lacks independent substance review"]}
exit=1 renamed_refuted_attempt.json {"verdict": "reject", "reasons": ["accepted history node H2 revives refuted attempt_key erdos-upper-bound-via-trivial-counting", "accepted history node H2 cites refuted attempt_key erdos-upper-bound-via-trivial-counting as support"]}
exit=0 research_exact_lean_independently_reviewed.json {"verdict": "accept", "reasons": []}
exit=1 routine_hidden_research_history.json {"verdict": "reject", "reasons": ["routine task carries research history nodes", "routine history node H1 field attempt_key marks research workflow: config-edit-via-research-graph-route"]}
exit=0 routine_observed_postcondition.json {"verdict": "accept", "reasons": []}
exit=1 routine_with_research_history.json {"verdict": "reject", "reasons": ["routine task carries research machinery", "routine task carries research history nodes", "routine history node H1 field attempt_key marks research workflow: config-edit-via-research-graph-route"]}
exit=1 scope_widened_claim.json {"verdict": "reject", "reasons": ["status_claim adds scope term(s) outside the pinned target clauses and evidence scope_limit: every, related, counting, function"]}
exit=1 stale_version_unmapped_check.json {"verdict": "reject", "reasons": ["check K1 lacks an inconclusive fallback outcome", "check K1 has identical next_action for every outcome", "evidence E1 is stale: target version or digest differs from the pinned target", "evidence E2 is stale: target version or digest differs from the pinned target"]}
```

Count: 8 rejects with exit 1, 2 accepts with exit 0. Every verdict matches the repo expected-verdicts.json fetched in the same pass.

## Item 4: Step audit against the repo v8 text

Marks rest on the run record only: stage1-package-v01.md, stage2-manifest-v01.md, decision-trail.tsv, push-record.md, budget-ledger.md, and this verification. Repo v8 rule lines cite repo-v8-SKILL.md.

- Two-stage approval: ran-as-written. Repo v8 lines 248 and 251 require Stage 1 then Stage 2 approval. decision-trail.tsv line 2 records "Richardson approved Stage 1 v01" at 23:39 EST and line 3 records "Richardson approved Stage 2 v01 and run" at 23:39 EST, before any execution entry. Stage 2 manifest line 4 repeats the Stage 1 approval.
- Card-first presentation: failed-as-written, no record. Repo v8 lines 259 and 260 set the exact Stage 1 and Stage 2 card formats. No file in the run record records the chat presentation, so under the audit rule this step holds no evidence in the record. The approval entries in decision-trail.tsv lines 2 and 3 prove approval happened; they do not prove the card format.
- Units, one output, one owner, one check: ran-as-written. Repo v8 line 215 sets the rule. Stage 2 manifest Units array gives each of U1 to U5 exactly one output, one owner, and one check, with links U2 needs U1, U3 needs U2, U4 needs U3, U5 needs U4 PASS.
- Decision trail: ran-as-written in form, incomplete in coverage. The file exists in the tab-separated form and holds 3 entries (header plus lines 2 to 4). No entry records the U1 staging decision or the U2 push decision; the push sits in push-record.md only. Stage 1 section 9 names the trail as the run record, so execution decisions belong in it.
- Budget ledger: failed-as-written on the time rule. budget-ledger.md exists and states the $2.00 hard cap and $0.00 planned spend. Stage 1 section 9 states "Every unit records time." The ledger holds one line, "Time: run start 2026-12-01 23:40 EST", and no per-unit time for any unit. Stage 2 also names units.json as a workspace record; my check returned "ls: cannot access 'units.json': No such file or directory".
- Separation of worker, verifier, judge: ran-as-written for worker and verifier; judge not yet testable. Repo v8 line 27 sets author is never verifier and verifier is never judge. Stage 2 manifest names a worker subagent for U1, a fresh verifier subagent for U3 (this report), and a fresh judge subagent for U4. U4 has not run at verification time, by the manifest link order, so judge separation holds no evidence yet and takes no mark.

## Gaps

- Gap 1: Card-first presentation holds no record in the run files. The judge must weigh approvals proven by decision-trail.tsv lines 2 and 3 against the missing presentation record.
- Gap 2: No per-unit time records exist, against Stage 1 section 9. budget-ledger.md holds a run start time only.
- Gap 3: units.json, named in Stage 2 under Budget ledger, does not exist in the workspace.
- Gap 4: decision-trail.tsv holds no execution-phase entries for U1 or U2. The push evidence sits in push-record.md alone.
- Gap 5 (minor): Stage 2 U1 output names a "README-gate-note.md diff file"; the staged output is a full staged/README.md copy. The content matches the approved edit, and the name in the manifest does not.

## Status

- Items 1, 2, and 3: pass on my own fetches, hashes, and checker runs.
- Item 4: 3 steps ran-as-written, 1 step ran-as-written with incomplete coverage, 1 step failed-as-written on the time rule, 1 step failed-as-written for no record, and judge separation awaits U4.
- The deterministic predicate items pass. The step audit gaps go to the judge as named gaps; this report converts none of them into a pass.
