---
name: executable-referee
description: Validate or disprove a conjecture, invariant, or formal claim by running a disproof-first executable counterexample search and an independent machine check, never trusting prose reasoning alone.
---

# Executable Referee

## What this skill does

This skill tests a conjecture, algorithm property, mathematical claim, or structural probe with an executable referee before accepting it as true. You formalize the claim with exact scope and quantifiers. You try to break it first with a fast bounded counterexample script. If a counterexample appears, you record the exact witness and mark the claim disproven (or report the exact boundary where it broke, without silently moving the goalpost). If it survives bounded disproof, you run an independent machine check (formal proof assistant, SMT solver, symbolic algebra check, or deterministic oracle) and state the exact verification boundary.

A claim passes only on a source, a number, or a concrete test. Reasoning alone is not a check. Reasoning drafts the conjecture and search strategy. Only the executed referee produces a verdict.

## Input

This skill receives a single claim, conjecture, or invariant to validate, plus its stated scope (domain, quantifiers, and boundary conditions). If the claim has no stated domain or no concrete falsification condition, stop and state both first. Do not run a referee on an unstated or unfalsifiable claim.

## Guard: light check or full use

Pick one before you start. Judge by impact plus reversibility, never by reversibility alone. Full framework: `skills/handover/router/router-rules.md`.

- Light check. Quick sanity check on a local lemma or small heuristic, low impact, easy reversal. Do Steps 1 to 3 only, then state the bounded check result and stop.
- Full use. Claim that governs a proof, algorithm, pricing/safety rule, invention predicate, or publication, or any high-impact or hard-to-reverse decision. Run all steps.

Ask these three questions to pick.

- Does a downstream decision, theorem, or build depend on this claim holding?
- Could an undetected edge-case failure cost time, money, or trust?
- Would a counterexample or tighter scope change what I do next?

If no decision follows, answer directly.

## Steps in order

Work the steps in order. Write each result down before you move on. Do not skip Step 2. Always attempt disproof before attempting proof: killing a false claim in seconds saves hours of flawed proof work.

### Step 1: Formalize the claim and scope

Rewrite the claim so a machine can test it with zero ambiguity.

- Claim: the exact universal, existential, or separation statement.
- Domain and quantifiers: the exact set of inputs over which the claim is asserted.
- Boundary conditions: explicit assumptions (for example connected, finite, positive, acyclic).
- Disproof condition: what single witness proves the claim false.
- Proof condition: what check would establish the claim (bounded verification vs. full formal proof).

### Step 2: Run a disproof-first counterexample search

Write and run a self-contained script (for example Python, SymPy, Hypothesis/fuzzing, or Z3) to search small, adversarial, and boundary instances for a witness that breaks the claim.

**Authority split for this test.**

- (a) Authorized execution. Run the script only when local read-only / sandboxed code execution is authorized in the Stage 2 manifest. The script must not modify external state, call paid APIs, or touch files outside the scratch/eval envelope.
- (b) Test specification or proposal. When execution is outside the manifest, do not run it. Write the complete self-contained script, its exact search bound, pass condition, and fail condition, plus a manifest proposal. Mark Observation as not run and verdict as untested.

Record the search honestly:

- Search method and bound: exhaustive up to N, randomized trials K, or SMT domain.
- Adversarial cases included: explicit edge cases (empty, zero, disconnected, degenerate, symmetric, max boundary).
- Output: either the exact minimal counterexample witness, or "no counterexample found within bound".

If a counterexample is found, do not relax the original claim silently to declare victory. Mark the original claim disproven, record the minimal witness, and optionally propose a new scoped conjecture for a separate pass (or hand the counterexample to `structural-probe` to see what hidden invariant it exposes).

### Step 3: Run an independent verification check

Only if the claim survives Step 2, check it with an independent referee that receives only the formalized claim and the proof/check artifact, never the author's prose rationale.

Pick the strongest available referee tier and name it explicitly:
- Tier 1 (Formal proof): Lean, Rocq, Isabelle, or SMT unsat proof over the full stated domain.
- Tier 2 (Exact symbolic check): SymPy / CAS algebraic identity or exhaustive finite-domain enumeration covering 100 percent of the stated domain.
- Tier 3 (Bounded empirical check): finite search or property-based test over an explicitly bounded subset of an infinite domain.

Tier 3 NEVER yields a verdict of "proven"; it can only yield bounded-surviving with the exact bound named.

### Step 4: Audit the verdict and name the verification gap

State the exact verdict using one of four canonical labels:

- disproven: a reproducible counterexample witness broke the claim.
- proven: Tier 1 formal proof or Tier 2 100 percent domain check passed independently.
- bounded-surviving: survived Step 2 up to a stated finite bound, not yet proven for the full domain.
- untested: execution was not authorized or referee tool was unavailable.

Name the exact verification gap: what the referee did not check (for example instances above bound N, floating-point precision, unverified axioms, or external assumptions).

### Step 5: Hand the referee record on

Hand on the record with all seven fields below. A handoff missing any field is not complete.

- Claim and scope: the formalized claim, domain, quantifiers, and boundary conditions.
- Search bound and method: what Step 2 searched, including adversarial edge cases.
- Counterexample witness: the minimal reproducing witness if disproven, or "none within bound".
- Referee tier and artifact: Tier 1, 2, or 3, plus the exact script/checker command and output.
- Verdict: disproven, proven, bounded-surviving, or untested.
- Verification gap: what remains unproven or unchecked, in one or two sentences.
- Next action: keep as proven, refine scope as a new claim, hand breakdown to `structural-probe`, or declare dead end.

## Stop rule

Set the limit before the work starts. The maximum is 3 counterexample search strategies per claim and 1 independent referee pass per strategy. Do not keep tweaking a broken claim inside the same pass to hide a disproof; a disproven claim ends that claim's verdict immediately.

If compute or time budget expires before the bound completes, record the actual bound reached, mark the verdict as bounded-surviving or untested accordingly, and stop. See `skills/handover/router/router-rules.md` for the no-splitting and time rules.

## When this skill does not apply

Do not use this skill for pure operational or subjective questions that cannot be formalized into an executable check. Use `falsification` or `consilience` instead.
Do not use this skill to claim a full proof from a finite sample; a finite test without exhaustive coverage is always bounded-surviving, never proven.
Do not use this skill to skip an independent verifier by grading prose reasoning as a pass.

## Worked example: disproof-first test of a prime-generating polynomial

Claim and scope: For every integer `n >= 0`, `f(n) = n^2 + n + 41` is prime. Domain: all non-negative integers `n in {0, 1, 2, ...}`. Disproof condition: any integer `n >= 0` where `f(n)` has a non-trivial divisor. Proof condition: formal proof over all integers `n >= 0`.

Search bound and method: Local Python script exhaustively tests `n` from `0` to `1000` with deterministic trial division, plus boundary check `n = 0` and algebraic edge `n = 40, 41`.

Observation: `f(n)` is prime for all `n` from `0` to `39` (40 consecutive primes). At `n = 40`, `f(40) = 40^2 + 40 + 41 = 1681 = 41 * 41`, which is composite.

Referee tier and artifact: Tier 2 exact arithmetic witness (`40**2 + 40 + 41 == 1681 == 41 * 41`), verified by standalone Python command.

Verdict: disproven.

Verification gap: None for the disproof of the universal claim; the exact finite claim "prime for all `0 <= n <= 39`" would be a separate claim and is not substituted silently.

Next action: Record universal claim as disproven; if the scoped finite range `0 <= n <= 39` is useful, propose it as a new claim in a separate pass.

Handoff record:
- Claim and scope: `n^2 + n + 41` is prime for all integers `n >= 0`.
- Search bound and method: Exhaustive Python primality check for `0 <= n <= 1000` with boundary checks `n = 0, 40, 41`.
- Counterexample witness: `n = 40`, `f(40) = 1681 = 41 * 41`.
- Referee tier and artifact: Tier 2 exact arithmetic check via local Python script, exit 0 on witness verification.
- Verdict: disproven.
- Verification gap: None for the universal claim; bounded sub-range `0 <= n <= 39` is a separate claim.
- Next action: Close universal claim as disproven; hand off witness.

## Commands

- "show claim" emits the formalized claim, quantifiers, and proof/disproof conditions.
- "show witness" emits the minimal counterexample or the exact search bound survived.
- "show record" emits the handoff record from Step 5.
- "save state" emits the claim, search bound, referee output, and handoff record together.
- "resume from:" restores a saved handoff record and continues the work.
