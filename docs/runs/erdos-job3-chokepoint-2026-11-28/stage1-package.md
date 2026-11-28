# Stage 1 package, Job 3: single submission choke point

- Run: stage2-erdos-job3-chokepoint-2026-11-28-01.
- Predicate: pred-erdos-job3-v01.
- Date: Nov 28, 2026.
- Coordinator: Job 3 coordinator (this run).
- Budget: $2 hard cap. No paid model calls planned. Expected cost $0.00.
- Stage 2 pre-approved by Richardson, Nov 28, 2026, 14:18 EST ("of course go ahead!").
- Spec source: stage2-improvement-direction.md, fixes A1 to A6 and types T1 to T4, proof tests in that file, plus Job 2 gaps 1, 2, 3, 6.

## Problem, in one line

Two Lean-verified proofs of mis-stated versions (Erdos 142 PR 14031, Erdos 500 PR 12914) reached the platform because no enforced gate stood between Lean acceptance and the PR. The fix is one choke point every submission must pass through.

## What to build

One submitter, stdlib-only Python, no network calls of its own. It takes a submission bundle and returns a decision (SUBMIT or BLOCK) plus a receipt for every decision. It calls the PR client only when the decision is SUBMIT, and only with a ClearedForPR object the type boundary constructed.

## Units

- U1, bundle and types: SubmissionReceipt struct with typed fields (T2), problem-class tagging with answer and target symbols for QuestionValue (T1), ClearedForPR constructible only on a SUBMIT decision (T3), completion-state ladder as a state machine (T4).
- U2, two-key gate: Key 1 is the formal check pass (Lean kernel pass, axioms in the allowlist, no sorry, no admit). Key 2 is the independent substance review Approved, by a reviewer who is not the solver, with a non-null result. One key alone never submits.
- U3, detector wired in: detector v0.1.0 scans the candidate. Its verdict and version are recorded in every receipt. A reject blocks. The detector is loaded from the repo copy at skills/handover/detector/detector.py. That file was read in full before any test ran it.
- U4, Lean term mapping: lean_map.py maps real Lean source text (def and theorem, binders, hypotheses, conclusion, sorry/admit, proof use of the answer) into the detector candidate format. Unsupported constructs are reported as unmapped, never silently dropped. An unmappable answer term blocks with reason MAPPING_INCOMPLETE.
- U5, F7 dynamic half: f7.py re-runs a proof with the target definition made opaque and reads the exit code. Lean is not installed in this environment (checked: lean and lake not found), so no real-Lean run is claimed. The runner logic is tested with a stub lean binary. Receipts record not_run with reason lean_not_found when Lean is absent. This is a recorded gap, not a faked pass.
- U6, degraded mode and null reviewer: Lease none blocks with zero network calls. A null reviewer result blocks by default. Unclear blocks and routes to a human. Rejected blocks. Reviewer equal to solver blocks.
- U7, receipts: every decision writes a receipt JSON with problem id, lease id, formal result, detector verdict plus signals plus version, substance verdict, reviewer id, F7 dynamic status, mapping status, decision, reasons, and the PR call record. No receipt means no submission happened.
- U8, replays and pass case: the Erdos 142 bundle and the Erdos 500 bundle replayed through the choke point must both block, with receipts naming the tautology signal, and zero PR calls. One genuine closed-form candidate must pass the gate.
- U9, placement: the choke point lives in a new home, skills/handover/submitter/, next to skills/handover/detector/. The harness prototype in skills/handover/harness/ stays untouched: it is a general 8-gate manifest and action checker, not a submission gate, and it has no detector, lease, receipt, or PR wiring. No harness prototype file is committed in this job.

## Out of scope

- Removing PR creation from degraded mode on the Codex path itself (Job 4).
- A real PR opened on GitHub. The PR client in this job is a recording stand-in: it records the call that would happen, with no network call.
- A real Lean run. Lean is absent here. The F7 dynamic half is code plus stub tests plus an honest not-run record.
- Docs D1 to D3 (Job 6).

## Predicate

pred-erdos-job3-v01, 12 checks, in stage2-manifest.md. All 12 must pass. Eleven of twelve is not done.

## Envelope

- $2 hard cap for the run. No paid calls.
- No force push, no history rewrite, no push to main. Commit on branch rules/submission-choke-point only. Merge needs Richardson's explicit go-ahead, through the parent.
- No network calls from the choke point code. No GitHub token use inside the choke point. The push route uses the approved token helper only, from the coordinator, not from the code under test.
- Run nothing from the flagged Job 2 branch content except the detector, which was read in full first and which Richardson approved. Run no harness prototype code.

## Decisions already made

- Placement: new home skills/handover/submitter/, not the harness dir. Justification in U9 and in the final report.
- Local main state, corrected twice: the parent brief said local main was at 3c581e0, one behind origin. First check (Nov 28 14:19 EST) read HEAD at 6608f08 and origin/main at 6608f08 and called them in sync. That was wrong: HEAD is 6608f08 because the current branch is rules/tautology-detector. The main ref is at 3c581e0 by deliberate decision, the origin/main tracking ref is stale at 3c581e0, live origin/main is 6608f08. No checkout or reset was run by this job, and none will be.
- Lean state, checked Nov 28 14:19 EST: lean and lake are not installed in this environment. F7 dynamic is stub-tested and honestly recorded as not_run.
