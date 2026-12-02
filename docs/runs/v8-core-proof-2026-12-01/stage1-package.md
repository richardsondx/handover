# Stage 1 Package v01: Proof Run for the Repo v8 Core

Date: 2026-12-01
Subject under proof: richardsondx/handover, skills/handover/SKILL.md, Version 8 (draft), Nov 19, 2026, with the Dec 1 research mode change and the Dec 1 acceptance gate port.
Repo skill copy held for the run: repo-v8-SKILL.md, sha256 46c9908aaf3c412a20dc6664a54c4c094c53417d8e401e7978e492b2f8287058.

## 1. Intent and audience
- Outcome: One real task runs end to end under the repo v8 core text, exactly as written.
- A fresh verifier and a fresh judge rule on the run.
- A pass flips the repo core from draft to proven, with the run record as evidence.
- User: Richardson.

## 2. Deliverable (the real task used as the proof vehicle)
- Publish tonight's gate run record into the repo under docs/runs/adaptive-gate-2026-12-01/: stage1 package, stage2 manifest, verdict, proof report, final report.
- Add the README gate note Richardson already approved: gate proven, core status as this run rules.
- Push via the token route. Verify in the live tree.

## Bottleneck first
- Bottleneck: The v8 core text has never run a full task under its own rules since the Nov 19 rewrite.
- Failing example today: README line 19 and the skill header both state the proof run is still open, so every claim about v8 stays draft.
- Novelty tier: Tier 1. A proof run is a known procedure.
- What this step unblocks: A pass lets the repo call v8 proven and closes the oldest open item in the README honest limits list.

## 3. Finish predicate (proof of done)
- The run follows the repo v8 core as written:
  - Result: Two stage approvals from Richardson, card first
  - Result: Units each hold one output, one owner, one check
  - Result: Decision trail and budget ledger kept
  - Result: Worker, fresh verifier, and fresh judge stay separate
- Deterministic checks pass on the real artifacts:
  - Result: scripts/check-acceptance-gate.py from the repo accepts the 2 good fixtures and rejects the 8 bad fixtures in scripts/fixtures-acceptance-gate/
  - Result: The pushed run record files exist in the live tree with sizes matching the local copies
  - Result: README gate note text matches the approved wording
- Judge rules PASS on every predicate item, or names the gap.
- Pass example: The record sits in docs/runs/, the verifier matched every file in the live tree, and the judge rules the core proven.
- Fail example: A step in the v8 text cannot run as written, or a check fails, and the core stays draft with the gap named.

## 4. Constraints and assumptions
- The repo v8 text runs as written. A step that fails as written is a finding, never a silent workaround.
- Local skill v8 and repo v8 stay separate. This run proves the repo core only.
- README core wording flips to proven only on a judge PASS. The gate note wording stays as approved either way, with core status set by the verdict.

## 5. Authority envelope
- Cost cap: $2.00 hard.
- Spawns: at most 5.
- Fix attempts: at most 5, shared.
- Allowed: read repo files via the GitHub tools, write in this workspace, build the README edit, push the named files to richardsondx/handover main via gh_push.py, run local checkers.
- Blocked: any other repo change, force push, delete, send, pay. A push that would flip the core to proven before the judge rules stays blocked until the verdict exists.

## 6. Plan and routing (graph)
- Kit: Case A. Handover field kit, proven, workspace/handover/handover-optimize-v5-fix2-2026-11-10/kit/check.sh.
- Units:
  - U1: Run record pack. Output: 5 files staged for docs/runs/adaptive-gate-2026-12-01/ plus the README edit. Owner: worker. Check: files match tonight's run record, README diff shows only the gate note and, pending verdict, core lines held apart.
  - U2: Push and live check. Output: push record with commit SHAs. Owner: coordinator. Depends on U1. Check: live tree lists each file with matching size.
  - U3: Independent check. Output: verification report. Owner: fresh verifier. Depends on U2. Check: repo checker passes 10 of 10 fixtures from repo copies, live files match, v8 steps each marked ran-as-written or failed-as-written.
  - U4: Final ruling. Output: verdict and proof report. Owner: fresh judge. Depends on U3. Check: judge rules on each predicate item.
  - U5: Proven flip, only on PASS. Output: README and skill header updated to proven, pushed, verified. Owner: coordinator. Depends on U4 PASS. Check: live README status line and skill header show proven with the proof date.

## 7. Verification
- Verifier gets the repo v8 text, the predicate, and the artifacts. Verifier never gets worker reasoning.
- Judge runs fresh. A gap never becomes a pass by ruling.

## 8. Iteration and stopping
- Stuck ladder order: retry with corrected input, switch route, split unit, replace method, hold unit.
- Dead end: 3 distinct approaches for one failure class, or the $2 cap spent.
- A FAIL verdict ends the run with the core still draft and the gap named. That is a valid proof outcome.

## 9. Operations
- Decision trail: decision-trail.tsv in this workspace.
- Budget ledger: budget-ledger.md in this workspace.
- Every unit records time.

## 10. Approval
- Approve or reject the whole package, version stage1-package-v01, with Stage 2 run plan stage2-manifest-v01 to follow.
