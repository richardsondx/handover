# Stage 2 Run Plan v01: Adaptive Acceptance Gate for Handover

Date: 2026-12-01
Stage 1: stage1-package-v01.md, sha256 ecc5ab78cebf9ee80a0cc669604d09eda013abec3b65533e5fa5340635c0bd6d, approved by Richardson 2026-12-01 23:06 EST.
Predicate: pred-adaptive-gate-v01, fixed in Stage 1 section 3. Any change makes pred-adaptive-gate-v02 and needs reapproval.

## Digests
- Skill before edit: SKILL.md sha256 ed1f661a3fde50756721262fe0491bd22072545fa95ec7e8376df37f2dbd76b1
- Kit: Handover field kit check.sh sha256 28126f26ec29e9882644c32779e2217a0ea010efc436f68fe6fe987f7f7f6674, path workspace/handover/handover-optimize-v5-fix2-2026-11-10/kit/check.sh

## Allowed tools and targets, with risk
- Read files under ~/workspace/custom-skills/local-handover/ and ~/workspace/handover-adaptive-gate-2026-12-01/. Risk: low.
- Write files under ~/workspace/handover-adaptive-gate-2026-12-01/. Risk: low.
- Edit ~/workspace/custom-skills/local-handover/SKILL.md by writing a new versioned copy first, then applying after the checker passes on fixtures. Risk: medium. The pre-edit digest above is the rollback point.
- Add check-acceptance-gate.py and fixtures under ~/workspace/custom-skills/local-handover/. Risk: medium.
- Run local python3 scripts and the kit check.sh. Risk: low.
- Call OpenRouter chat, model openai/gpt-6.2-astra only, via ~/workspace/custom-connectors/custom.openrouter-chat/bin/or_chat.py. Risk: medium, cost-bearing. Per-call cap: $0.50 estimated, max tokens set per call.
- Spawn subagents: at most 6 total, depth at most 2. Risk: medium.

## Still blocked
- Git push, publish, deploy, send, pay, delete: blocked.
- Any other OpenRouter model for the architect unit: blocked. A model failure is a gap, never a silent swap.
- Edits outside the two paths above: blocked.
- Presenting this run as proof that Handover reasons better in general: blocked. This run proves only that the gate catches its seeded fixtures and passes its proof run.

## Limits
- Cost cap: $2.00 hard.
- Cost held back for U4 and U5: at least $0.30.
- Fix attempts: at most 5, shared across units.
- Failure threshold: same tool fails 3 times in a row, stop and escalate.
- Timebox: 3 hours wall time for the run. A timebox hit gives a checkpoint report, never a success claim.
- Cheap units: none. Every unit gets its named check. U4 is the independent check for U2 and U3.

## Units
[
  {"unit": "U1", "output": "gate-spec-v01.md in this workspace", "owner": "GPT-6.2 Astra via OpenRouter, briefed by coordinator", "check": "Spec covers five gate parts, three acceptance kinds, and an outcome-to-action map per check", "passes": false, "commit": "versioned file, no git repo"},
  {"unit": "U2", "output": "SKILL.md new version plus check-acceptance-gate.py in ~/workspace/custom-skills/local-handover/", "owner": "worker subagent", "check": "Checker runs and the skill text names the gate as part of the existing router and graph", "passes": false, "commit": "versioned file names recorded in units.json"},
  {"unit": "U3", "output": "fixtures/ folder in ~/workspace/custom-skills/local-handover/ with good and seeded bad records", "owner": "worker subagent", "check": "Each Stage 1 seeded failure has one fixture and each good case has one fixture", "passes": false, "commit": "versioned file names recorded in units.json"},
  {"unit": "U4", "output": "verification-report-v01.md in this workspace", "owner": "fresh verifier subagent, spec and artifacts only", "check": "Checker rejects every bad fixture, accepts every good fixture, exit codes recorded", "passes": false, "commit": "versioned file"},
  {"unit": "U5", "output": "final-report-v01.md and proof-report-v01.md in this workspace", "owner": "fresh judge subagent", "check": "Proof run passes on one routine task, light path, and one research task, full path; final report follows the fixed order", "passes": false, "commit": "versioned file"}
]
- Links: U2 needs U1. U3 needs U1. U4 needs U2 and U3. U5 needs U4.
- Split: U2 and U3 have no link between them. Join: U4.

## Budget ledger
- U1 Astra spec: $0.50 reserved
- U2 build: $0.30 reserved
- U3 fixtures: $0.30 reserved
- U4 verification: $0.30 held back
- U5 judge and proof: $0.30 held back, judge portion inside the verification holdback rule
- Buffer: $0.30
- Total reserved: $2.00

## Decision trail and records
- decision-trail.tsv, budget-ledger.md, units.json in this workspace.
- Coordinator owns the ledger. Every spawn reserves cost before it runs.

## What changed since Stage 1
- Nothing changed in goal, proof, scope, or cost.
- This file adds digests, tool risk ratings, unit owners, and the budget split.
