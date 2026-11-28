# Stage 1 package, Job 4: degraded mode never submits

- Run: stage2-erdos-job4-no-degraded-2026-11-28-01.
- Predicate: pred-erdos-job4-v01.
- Date: Nov 28, 2026.
- Coordinator: Job 4 coordinator (this run).
- Budget: $2 hard cap. No paid model calls planned. Expected cost $0.00.
- Stage 2 pre-approved by Richardson, Nov 28, 2026, 15:05 EST ("yes").
- Spec source: stage2-improvement-direction.md, fixes A4 and A5 (Job 4 in the rollout), plus Job 3 gaps C and J-3.

## Problem, in one line

Erdos 142 PR 14031 submitted in degraded mode with Lease none and no reviewer, and Job 3 built the gate but left the PR client as a recording stand-in, so no real outward call has ever been gated. Job 4 removes degraded-mode submission entirely and wires the real GitHub PR call behind the ClearedForPR boundary.

## What to build

A hardened submitter, version 0.2.0, plus a real GitHub PR client in a new module pr_client.py, stdlib only. Every degraded signal blocks with a named reason and zero transport calls. A failed PR call fails closed by rewriting the receipt to BLOCK. A genuine candidate still submits through the real client path.

## Units

- U1, lease hardening: an expired lease blocks with lease_expired, a malformed expires_at blocks with lease_expires_malformed, a future expires_at passes. Lease none, malformed id, and inactive keep blocking as in Job 3.
- U2, PR client guard: submit() with a missing or unusable PR client blocks with pr_client_unavailable and writes a receipt, instead of crashing after the receipt is written.
- U3, PR call failure fails closed: when the PR call raises or returns a non-2xx status, the receipt on disk is rewritten from SUBMIT to BLOCK with reason pr_call_failed, the state machine never transitions, and no submission is claimed. No retry: a second attempt could double-open a PR.
- U4, real GitHub PR client: GitHubPRClient accepts only ClearedForPR objects. It verifies the cleared record is bound to a genuine submit() receipt for this exact bundle by matching the receipt bundle_digest, and refuses a fabricated SUBMIT record. It validates the payload (repo owner/name, base, head, title non-empty) before any call. The token comes from a provider callable at call time and never appears in any receipt, record, reason, or PR call record. The transport is injectable; with no transport configured the client refuses to call. The urllib transport is a separate function passed explicitly by production wiring. One attempt, no retry.
- U5, degraded matrix: every degraded signal blocks with its named reason and zero transport calls: lease missing, malformed, inactive, expired, expires malformed; reviewer null, reviewer missing id, reviewer is solver; substance rejected, substance unclear; formal fail, sorry, admit, axiom outside allowlist; mapping incomplete; detector reject; F7 suspicious; detector unavailable; PR client none; invalid bundle; already submitted.
- U6, genuine pass through the real path: a genuine closed-form bundle with head, title, and body submits through GitHubPRClient with a fake transport, exactly one transport call, correct payload and URL, receipt pr_call carrying the returned PR number and URL, completion_state submitted.
- U7, Job 3 regression: the unchanged 30-test Job 3 suite passes against the hardened code, with the same per-bundle decisions as Job 3.
- U8, placement and push: changed files land in skills/handover/submitter/ (submitter.py hardened, pr_client.py new, run_tests_job4.py new, README updated), run records in docs/runs/erdos-job4-no-degraded-2026-11-28/. Commit on branch rules/no-degraded-submit, push via gh_replay.py, verify the branch live. No merge; the merge question goes back to Richardson through the parent.

## Out of scope

- Opening a real PR on GitHub. Tests use a fake transport only. The real client code exists but is never constructed with a live transport in any test.
- A real Lean run. Lean is absent here (checked: lean and lake not found). F7 dynamic stays stub-tested with an honest not_run record.
- Docs D1 to D3 (Job 6).
- The harness prototype in skills/handover/harness/. It stays untouched and uncommitted.
- Removing PR creation from the Codex path itself. Job 4 hardens the Handover submitter; the Codex path is out of this job's control (Stage 2 Gap 3).

## Decisions already made

- ClearedForPR keeps its Job 3 constructor (SUBMIT decision only). The Job 3 type test constructs ClearedForPR({"decision": "SUBMIT"}, {"problem_id": "x"}) and must keep passing, so the digest binding is enforced in the real client, not in the constructor.
- No retry on PR call failure. A retry could double-open a PR after a response was lost. Fail closed instead.
- Token via provider callable, never stored in the module, never logged, never in receipts.
- Transport is required explicitly: GitHubPRClient with no transport refuses to call. There is no default live transport, so no test can accidentally open a real PR.
- Lease expiry is opt-in by presence: a lease without expires_at is judged on active only, as in Job 3. A lease with expires_at must parse and be in the future.
- Submitter version bumps to 0.2.0. Receipt version bumps to 1.1 for the added pr_attempt field. The Job 3 run_tests.py results metadata still says 0.1.0; that file is left byte-identical and the staleness is recorded as a cosmetic gap.
- Local repo state, measured Nov 28 15:06 EST: current branch rules/submission-choke-point at b25a60f, main ref at 3c581e0, origin/main tracking ref stale at 3c581e0, live origin/main at b25a60f (verified by the parent via API). No checkout or reset will be run in this job. The commit is built with plumbing and a temporary index file, never by checking out.

## Predicate

pred-erdos-job4-v01, 12 checks, in stage2-manifest.md. All 12 must pass. Eleven of twelve is not done.

## Envelope

- $2 hard cap for the run. No paid calls.
- No force push, no history rewrite, no push to main. Commit on branch rules/no-degraded-submit only. Merge needs Richardson's explicit go-ahead, through the parent.
- No real PR is opened in any test. No live transport is constructed in any test. The push route uses the approved token helper only, from the coordinator, not from the code under test.
- Run nothing from the flagged Job 2/Job 3 branch content except the detector and the Job 3 submitter, both read in full first and both approved by Richardson. Run no harness prototype code.
