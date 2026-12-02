# Stage 2 Run Plan v01: Proof Run for the Repo v8 Core

Date: 2026-12-01
Stage 1: stage1-package-v01.md, sha256 83db81a2966a2d5f9ae895c67fe8a0c9725373f0556314f129f5f0bf4b3744f1, approved by Richardson 2026-12-01 23:39 EST.
Predicate: pred-v8-core-proof-v01, fixed in Stage 1 section 3.
Subject: repo-v8-SKILL.md sha256 46c9908aaf3c412a20dc6664a54c4c094c53417d8e401e7978e492b2f8287058 (live skills/handover/SKILL.md at run start, 30,377 bytes, gate port included).
Kit: Handover field kit check.sh sha256 28126f26ec29e9882644c32779e2217a0ea010efc436f68fe6fe987f7f7f6674.

## Allowed tools and targets, with risk
- Read richardsondx/handover files via gh_read.py. Risk: low.
- Write files under ~/workspace/handover-v8-core-proof-2026-12-01/. Risk: low.
- Push with gh_push.py to richardsondx/handover main, only these paths: docs/runs/adaptive-gate-2026-12-01/ (5 record files), README.md. Risk: medium, listed exactly here.
- Push with gh_push.py, only on a judge PASS in U4: README.md and skills/handover/SKILL.md, limited to the proven-status lines. Risk: medium. This push stays blocked until the verdict file exists.
- Run local python3 checkers on repo copies. Risk: low.
- Spawn subagents: at most 5, depth at most 2. Risk: medium.

## Still blocked
- Force push, delete, any other repo path, any other repo: blocked.
- Editing the repo v8 skill text beyond the proven-status header lines in U5: blocked.
- Claiming the local merged skill is proven by this run: blocked. This run proves the repo core only.

## Limits
- Cost cap: $2.00 hard. No paid model calls are planned; subagents run on the host.
- Fix attempts: at most 5, shared.
- Failure threshold: same tool fails 3 times in a row, stop and escalate.
- Timebox: 3 hours. A timebox hit gives a checkpoint report, never a success claim.
- Cheap units: none.

## Units
[
  {"unit": "U1", "output": "staged/ folder: 5 run record files plus README-gate-note.md diff file", "owner": "worker subagent", "check": "Record files byte-match tonight's gate run files; README diff holds the gate note only, core lines untouched", "passes": false},
  {"unit": "U2", "output": "push-record.md with commit SHAs", "owner": "coordinator", "check": "Live tree lists docs/runs/adaptive-gate-2026-12-01/ files with sizes matching staged copies", "passes": false},
  {"unit": "U3", "output": "verification-report-v01.md", "owner": "fresh verifier subagent", "check": "Repo checker on repo fixture copies gives 8 rejects and 2 accepts; live files match staged; each v8 run step marked ran-as-written or failed-as-written", "passes": false},
  {"unit": "U4", "output": "verdict-v01.md and proof-report-v01.md", "owner": "fresh judge subagent", "check": "Judge rules on every predicate item; PASS or named gap", "passes": false},
  {"unit": "U5", "output": "proven-flip-record.md", "owner": "coordinator", "check": "Only on PASS: README status line, badge, honest limits line, and skill header show v8 proven with date Dec 1, 2026 and a link to this run record; live tree verified", "passes": false}
]
- Links: U2 needs U1. U3 needs U2. U4 needs U3. U5 needs U4 PASS.

## Budget ledger
- All units: $0.00 planned paid spend. Cap $2.00 hard held as the envelope.
- decision-trail.tsv, budget-ledger.md, units.json in this workspace.

## What changed since Stage 1
- Nothing changed in goal, proof, scope, or cost.
- This file adds digests, exact push paths, risk ratings, and the U5 gate on the verdict.
