# Verdict v01: Repo v8 Core Proof Run

## Result
- Verdict: PASS.
- The repo v8 core counts as proven.
- Every predicate item passes.
- No blocking gap stands.

## Evidence
- The verifier fetched every live file fresh.
- Live hashes match staged hashes for all six files.
- The verifier ran the repo checker on repo fixtures.
- The checker gave 8 rejects and 2 accepts.
- Every verdict matches the repo expected-verdicts file.
- Live README line 19 holds the approved gate sentence verbatim.
- Push commit 2daa19f7 matches the live tree sizes.

## Units
- U1: pass. The worker staged five record copies and the README.
- U2: pass. The coordinator pushed and matched live sizes.
- U3: pass with gaps. The verifier passed deterministic items and named five gaps.
- U4: this verdict. The judge ran fresh, after the verifier.
- U5: pending. The coordinator acts on this verdict only.

## Kit
- Handover field kit, reused, proven.
- Path: workspace/handover/handover-optimize-v5-fix2-2026-11-10/kit/check.sh

## Gaps
- Gap 1, card record: Fixed in run. The cards ran in chat before approval.
- Card-record.md cites both widget ids and both approval taps.
- That evidence existed when the step ran.
- Gap 2, unit times: Fixed in run at record level.
- units.json now records each unit time with its source.
- Each time cites a handoff timestamp or the push duration.
- Residual: budget-ledger.md itself still holds run start only.
- Owner: coordinator. Next step: fold unit times into the ledger at close-out.
- Gap 3, units.json missing: Fixed in run.
- The file now exists with outputs, owners, checks, and times.
- Its entries restate the manifest and the observed outcomes.
- Gap 4, trail coverage: Fixed in run.
- New trail entries cite the worker handoff and push-record.md.
- Both sources existed when U1 and U2 ran.
- The repair entry names itself and carries its own timestamp.
- Gap 5, U1 output name: stands, minor, non-blocking.
- The manifest named a diff file; the worker staged a full copy.
- The staged README content matches the approved edit exactly.
- Owner: coordinator. Next step: name staged outputs exactly in future manifests.
- No gap blocked a pass.
- Each repair cites evidence from when the step ran.
- No underlying step failed to run as written.
- Record thinness differs from a step that never ran.
- This ruling repairs nothing itself; it weighs repairs already evidenced.

## Cost and envelope
- Cost cap: $2.00 hard.
- Planned spend: $0.00. All units ran on the host.
- Spawns and fix attempts stayed inside Stage 2 limits.
- The proven flip stayed blocked until this verdict existed.

## Next step
- U5: the coordinator flips README and the skill header to proven.
- U5 cites this run record as the proof evidence.
- This proof covers the repo v8 core only.
- This proof does not cover the local merged skill.
- This proof makes no claim about Handover reasoning quality.
