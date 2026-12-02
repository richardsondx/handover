# Verdict v01: Adaptive Acceptance Gate

Judge: fresh judge subagent, 2026-12-01.
Words keep the fixed meanings from the Handover skill.

## Result

- Result: DONE, under the Stage 1 predicate.
- Every predicate item passes.
- Two minor gaps stay open and stand Queued below.
- This run proves the gate catches its seeded fixtures.
- This run does not prove Handover reasons better in general.

## Evidence

- Gate text item: pass.
- The draft names obligation, check, evidence, status caps, and history parts.
- Three acceptance kinds item: pass.
- Formal correctness, substance, and observed state stay separate in text and fixtures.
- Bad fixture item: pass.
- The judge sweep rejects all eight bad fixtures, each exit 1.
- One note: the question-encoding fixture rejects on self-approved substance review.
- The checker does not detect question encoding itself.
- Good fixture item: pass.
- The judge sweep accepts both good fixtures, each exit 0.
- Proof run item: pass.
- The routine record carries no research machinery and no history nodes.
- The routine record accepts on observed state alone.
- The research record holds obligations, checks, evidence, and all three kinds.
- The research record accepts under the full path.
- Proof outputs sit verbatim in proof-report-v01.md.
- Verification reports v01 and v02 agree with the judge sweep.

## Units

- U1 Astra spec: done per verification reports.
- U2 gate build: done. Checker v2 and draft skill text exist.
- U3 fixtures: done. Ten fixtures plus expected-verdicts.json exist.
- U4 independent check: done. Report v02 records PASS.
- U5 judge and proof run: done. This verdict and proof report exist.

## Kit

- Handover field kit, proven, reused.
- Path: workspace/handover/handover-optimize-v5-fix2-2026-11-10/kit/
- The gate checker is a run deliverable, not a new kit.

## Gaps

- Gap 3: Queued.
- Gap 3 covers the selftest and fixture defect coverage split.
- Owner: fixture author.
- Next step: merge the defect mixes, or state the split in expected-verdicts.json.
- Gap 4: Queued.
- Gap 4 covers one word, stale, for digest and version mismatches.
- Owner: checker author.
- Next step: name digest mismatch and version mismatch as separate reasons.
- No gap became a pass by this ruling.

## Cost and envelope

- Cost cap: $2.00 hard.
- Ledger records $0.00 actual for U2, U3, U4, and U5.
- Ledger marks U1 actual as pending, with one ping near $0.001.
- The judge made no paid calls.
- The draft skill stays unapplied under this run.

## Next step

- Richardson decides whether to apply SKILL-v8-draft.md over the live skill.
- That apply step sits outside this run and needs its own approval.
- Queued Gaps 3 and 4 go into that later job, or a small fix job.
