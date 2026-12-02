# Final Report v01: Adaptive Acceptance Gate for Handover

## Result
- Done under predicate pred-adaptive-gate-v01.
- The gate catches its seeded fixtures.
- This run does not prove Handover reasons better in general.

## Evidence
- Astra spec: gate-spec-v01.md, sha256 1d458f07c2104a67595ce0eb53640ef3db8d60b1ea9d3592f4c52e7e1e505baa.
- Verification report v01: 8 of 8 fixture verdicts correct, 2 checker gaps found by probes.
- Verification report v02: v2 checker passes 10 of 10 fixtures and both v01 probes now reject.
- Proof report v01: routine light path accepts on observed state alone.
- Proof report v01: research full path accepts with all three acceptance kinds present.
- Verdict v01: DONE, judge fresh, gaps Queued with owners.

## Units
- U1: pass. Astra architect spec, 846 words, 9 parts.
- U2: pass. Skill v8 draft plus checker v1, self-test 8 of 8.
- U3: pass. Fixture files valid, expected verdicts recorded.
- U4: pass after 1 fix attempt. Checker v2 fixes scope widening and hidden routine overhead.
- U5: pass. Judge ran both proof paths and ruled DONE.

## Kit
- Handover field kit, reused, proven, workspace/handover/handover-optimize-v5-fix2-2026-11-10/kit/
- No new kit was created in this run.
- The gate checker is a run deliverable inside the skill folder.

## Gaps
- Queued: self-test and file fixtures split defect coverage. Owner: fixture author. Next step: merge the defect mixes or state the split in expected-verdicts.json.
- Queued: digest mismatch and version mismatch share the word stale in checker reasons. Owner: checker author. Next step: name the two reasons apart.
- Queued: SKILL-v8-draft.md does not yet replace the live skill. Owner: Richardson. Next step: approve the apply step as its own run.

## Cost and envelope
- Cap: $2.00 hard.
- Spend: U2 to U5 cost $0.00. U1 used 3 short OpenRouter calls; the helper does not meter cost. Total stays far under the cap.
- Spawns: 6 of 6 used.
- Fix attempts: 1 of 5 used.
- Blocked actions held: no push, no publish, no deploy, no send, no delete.

## Next step
- Richardson approves or rejects the apply step: SKILL-v8-draft.md over the live SKILL.md, with check-acceptance-gate-v2.py as the named checker.
