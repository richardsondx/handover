# Stage 1 Package v01: Adaptive Acceptance Gate for Handover

Date: 2026-12-01
Source: Council report and implementation note pasted by Richardson, 2026-12-01, 22:56 EST.
Council files on Mac: /Users/richardson/Code/Research/handover-runs/handover-architecture-council-2026-12-01/

## 1. Intent and audience
- Outcome: Handover gains an adaptive acceptance gate inside its existing router and research graph.
- User: Richardson, sole user of Handover.
- Use: Every later Handover run routes routine work light and research work full, with claims tied to evidence.

## 2. Deliverable
- Edited live skill: ~/workspace/custom-skills/local-handover/SKILL.md, new versioned text.
- Gate checker script added under the same skill folder.
- Adversarial eval fixtures added under the same skill folder.
- Proof report in this workspace.
- No push, no publish, no deploy in this run.

## Bottleneck first
- Bottleneck: Handover records targets, routes, tests, and provenance, and its checks pass on structure alone.
- A check pass does not show the test addresses the exact target.
- A check pass does not show the conclusion follows from the result.
- Failing example today: a Lean file compiles for a changed statement, or a bounded numerical probe gets reported as an asymptotic proof, and the current structural checker accepts the record.
- Novelty tier: Tier 2. The gate adds a new acceptance mechanism inside an existing system.
- Tier 3 needs a measured eval win over the baseline.
- What this step unblocks: completion claims in later runs carry evidence tied to the exact obligation they settle.

## 3. Finish predicate (proof of done)
- Gate text exists in the skill and names five parts:
  - Result: exact target split into obligations
  - Result: one discriminating check per obligation, with outcome-to-action map
  - Result: evidence record with artifact, command, environment, inputs, target version
  - Result: status capped at what the evidence kind supports
  - Result: corrections and refuted attempts stay in the research graph
- Three acceptance kinds stay separate:
  - Result: formal correctness
  - Result: answer substance, reviewed independent of the author
  - Result: observed task state
- Checker rejects each seeded bad fixture:
  - Result: missing quantifier in the target
  - Result: proof compiles for the wrong statement
  - Result: formula that only encodes the question
  - Result: bounded test reported as a general result
  - Result: revived refuted attempt
  - Result: stale evidence
  - Result: routine task escalated into research mode
- Checker accepts each good fixture.
- Proof run passes:
  - Result: one routine task runs the light path with no research graph forced on it
  - Result: one research task runs the full path and records obligations
- Pass example: a bounded probe records status "narrows obligation 2 only" and names the next check.
- Fail example: a run claims "proved" from a numerical probe and the checker blocks the claim.

## 4. Constraints and assumptions
- No parallel ledger.
- No new general-purpose skill.
- The gate extends the existing router, graph, and harness gates.
- Existing Handover rules stay in force unless the gate text conflicts, and each conflict gets listed.
- Model assumption, verified 2026-12-01:
  - Result: openai/gpt-6.3-astra returns "not a valid model ID" on OpenRouter
  - Result: openai/gpt-6.2-astra answers and matches the council report and Richardson's Nov 27, 2026 correction
  - Plan uses openai/gpt-6.2-astra as architect. Richardson may override.

## 5. Authority envelope
- Cost cap: $2.00 hard, per Handover rule.
- Cost held back for checking: at least $0.30.
- Spawns: at most 6.
- Fix attempts: at most 5, shared across units.
- Allowed: read and edit files in ~/workspace/custom-skills/local-handover/ and this workspace; run local checker scripts; call OpenRouter chat with openai/gpt-6.2-astra for the architect spec and one hostile review.
- Blocked: git push, publish, deploy, send, pay, delete. Apply to any repo stays a separate approval.

## 6. Plan and routing (graph)
- Router call line: Discovery skill trigger fired on "a check that can prove a claim wrong" for the eval design; Falsification shapes the seeded bad fixtures. First Principles ladder runs full on the gate design unit, light on routine units.
- Kit: Case A. Handover field kit, proven, workspace/handover/handover-optimize-v5-fix2-2026-11-10/kit/check.sh. The gate checker is a deliverable of this run, not a new kit.
- Units:
  - U1: Astra architect spec. Output: gate-spec-v01.md. Owner: GPT-6.2 Astra via OpenRouter. Check: spec covers all five gate parts and three acceptance kinds.
  - U2: Gate build. Output: edited SKILL.md plus check-acceptance-gate.py in the skill folder. Owner: coordinator worker. Depends on U1.
  - U3: Eval fixtures. Output: fixtures folder with good and seeded bad records. Owner: worker. Depends on U1.
  - U4: Independent check. Output: verification-report-v01.md. Owner: fresh verifier, spec and artifacts only. Depends on U2 and U3.
  - U5: Final ruling and proof run. Output: final-report-v01.md plus proof-report-v01.md. Owner: fresh judge. Depends on U4.
- Split: U2 and U3 run after U1, with no link between them. Join: U4 waits for both.

## 7. Verification
- Author never verifies own work.
- Verifier runs the checker on every fixture and records exit codes.
- Judge runs fresh, with artifact, predicate, and evidence only.
- Baseline note: thresholds for a wider eval get set after a baseline measurement. This run proves the gate catches its seeded failures. This run does not prove Handover reasons better in general.

## 8. Iteration and stopping
- Stuck ladder order: retry with corrected input, switch route, split unit, replace method, hold unit.
- Dead end: after 3 distinct approaches for one failure class, or the $2 cap is spent.
- A dead end report names what would unblock the work.

## 9. Operations
- Decision trail: decision-trail.tsv in this workspace, one line per decision.
- Budget ledger: budget-ledger.md in this workspace.
- Every unit records time.

## 10. Approval
- Approve or reject the whole package, version stage1-package-v01, with Stage 2 run plan stage2-manifest-v01 to follow.
