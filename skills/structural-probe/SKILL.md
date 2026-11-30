---
name: structural-probe
description: Transplant a rigid probe from another field to separate two cases current tools lump together, read where the probe breaks down as hidden structure, and hand on a testable separation hypothesis.
---

# Structural Probe

## What this skill does

This skill builds an active measuring instrument from another domain when intrinsic tools in the target domain are too soft to tell two cases apart. You name the obstruction and two cases current metrics treat as identical. You pick a rigid operator, invariant, or constraint from an external field as a probe, not as a finished fix. You build an explicit dictionary between the two fields. You analyze where the probe breaks down, pinches, or blows up, and treat those breakdown points as signal rather than bugs to patch. You test whether the probe separates the two cases on a concrete or executable toy instance.

A claim passes only on a source, a number, or a concrete test. Reasoning alone is not a check. Reasoning builds the probe and reads the breakdown. It does not prove the probe separates the cases.

## Input

This skill receives a target problem in one or two sentences, plus two concrete cases in the target domain that current tools fail to separate (or an existing model that stays stuck inside a soft framing). If you cannot name two cases that current metrics lump together, stop and name them first. Do not build a probe with no separation target.

## Guard: light check or full use

Pick one before you start. Judge by impact plus reversibility, never by reversibility alone. Full framework: `skills/handover/router/router-rules.md`.

- Light check. Routine framing check, low impact, easy reversal. Do Steps 1 to 4 only, then state the breakdown hypothesis and stop.
- Full use. New research direction, costly experiment, claim that shapes the next step, or high impact or hard to reverse. Run all steps.

Ask these three questions to pick.

- Is there a decision, invention, or research bet that follows from this framing?
- Could a soft or misleading framing cost time, money, or trust?
- Would a new separating invariant change what I build or test next?

If no decision follows, answer directly.

## Steps in order

Work the steps in order. Write each result down before you move on. Do not skip Step 1 or Step 4. Skipping Step 4 turns this skill into ordinary analogy transfer and throws away the main discovery signal.

### Step 1: Name the obstruction and the indistinguishable pair

State why intrinsic tools in Domain A fail. Name two concrete cases (Case X and Case Y) that look identical under the standard metric or method.

- Obstruction: why standard Domain A tools fail, in one sentence.
- Case X and Case Y: two concrete objects, systems, or instances lumped together today.
- Standard metric: the existing measure and the matching value it gives for both Case X and Case Y.

### Step 2: Select an external rigid probe

Pick up to 3 candidate equations, variational principles, physical models, or formal constraints from Domain B whose solution space reacts sharply to hidden structure. Pick one probe and state why it has the right rigidity.

- External field (Domain B): the source field.
- Probe: the exact operator, energy function, flow, or constraint transplanted.
- Why rigid: what structural property in Domain A the probe is forced to feel, in one sentence.
- Rejected probes: up to 2 candidates dropped, with a one-line reason each.

### Step 3: Construct the explicit dictionary

Map objects, symmetries, constraints, and boundary conditions from Domain B to Domain A. Mark every link as holds, partial, or fails.

- Dictionary rows: Domain B term, Domain A counterpart, link status (holds, partial, or fails).

Do not hide failed or partial links. They are the input to Step 4.

### Step 4: Read singularities and breakdowns as features

List the exact points where the transplanted probe blows up, becomes non-unique, loses smoothness, or hits a failed dictionary link. Do not patch or smooth over the breakdown yet.

- Breakdown point: where the probe or dictionary fails.
- Standard reaction (forbidden here): how someone would normally patch or discard it.
- Hidden structure hypothesis: what invariant, regime shift, or untapped opportunity in Domain A is encoded at that exact breakdown point.

If no breakdown point exists, state explicitly whether the probe is genuinely smooth across the whole domain or whether the dictionary is too loose to be rigid.

### Step 5: Test separation on a toy instance

Test whether the probe (or the breakdown-derived invariant from Step 4) separates Case X from Case Y.

**Authority split for this test.**

- (a) Authorized execution. Run the test only when it is read-only or local sandboxed code execution listed in the Stage 2 manifest (such as a self-contained Python check). A read-only check reads, computes, or measures. It does not change, publish, send, pay, delete, or deploy anything.
- (b) Test specification or proposal. When execution is outside the manifest, do not run it. Write the exact runnable check (inputs for Case X and Case Y, computation, separation threshold, pass condition, fail condition) and a manifest action proposal. Mark Observation as not run and do not report a separation score.

A concrete check counts only if it names exact inputs (or a real place, time, and action) and produces reproducible numbers or states for Case X and Case Y.

- Toy test: the exact inputs and computation run on Case X and Case Y.
- Prediction: the difference the probe should produce between Case X and Case Y.
- Observation: the measured or computed output for Case X and Case Y, with source or script reference.
- Result: separates, or fails to separate.
- Score: separated pairs out of total indistinguishable pairs tested.

If the probe gives the same output on Case X and Case Y, mark it non-separating. Return to Step 2 with a different probe, or stop.

### Step 6: State the falsification risk and hand the probe on

Name the strongest mathematical, physical, or structural obstruction that could make this probe trivial, ill-defined, or useless outside the toy case. Hand on the record only if it survived Step 5 (or explicitly hand on an untested specification when blocked by authority).

The handoff record must hold all seven fields below. A handoff missing any field is not complete.

- Obstruction and pair: the target obstruction, Case X, Case Y, and the standard metric that lumps them together.
- External probe: the Domain B probe selected and why it is rigid.
- Dictionary: the explicit Domain B to Domain A mapping with link statuses.
- Breakdown signal: the singularity or failed link and the hidden structure hypothesis it encodes.
- Toy separation test: Case X and Case Y outputs, prediction, observation, and result.
- Falsification risk: the strongest obstruction that could invalidate or trivialize the probe.
- Score: separated pairs out of total pairs tested.

## Stop rule

Set the limit before the work starts. The maximum is 3 candidate probes per run and 3 test pairs checked per run. Do not test more than 3 probes or 3 pairs in one pass.

Stop when you reach either limit, then hand on the best separating probe found, or stop with a null result if none separated the pair. See `skills/handover/router/router-rules.md` for the no-splitting and time rules.

If the budget runs out in the middle of Step 5, mark unchecked pairs as unchecked and do not claim a score for unrun tests.

## When this skill does not apply

Do not use this skill when you already have a working fix from another field to copy directly. Use `analogy-transfer` instead.
Do not use this skill when you cannot name two concrete cases that existing metrics fail to separate.
Do not use this skill to patch away a failure without first asking what structure the failure reveals.
Do not use this skill when a known formula or procedure already resolves the target problem.

## Worked example: separating two identical-degree network topologies with a heat-diffusion probe

Obstruction and pair: Two 6-node server networks (Case X: one 6-cycle ring; Case Y: two disconnected 3-node triangles) have the exact same node count (6), edge count (6), and degree sequence (`[2, 2, 2, 2, 2, 2]`). Standard local degree audits cannot tell them apart.

External probe: Discrete heat diffusion (graph Laplacian `L = D - A`, minimizing Dirichlet energy) from spectral physics. Rigidity: heat flow forces a global equilibrium across paths, so its zero-energy modes must feel global connectivity rather than local degree. Rejected probes: shortest-path diameter (undefined on disconnected components without a convention); total edge energy (identical at 6 for both).

Dictionary:
- Physical temperature field, scalar load value per server node, holds.
- Heat conduction rate along rod, edge coupling between adjacent servers, holds.
- Steady-state equilibrium, nullspace of `L` (`L * u = 0`), holds.
- Unique constant equilibrium (single connected body), one-dimensional nullspace, fails on Case Y.

Breakdown signal: On Case Y, the equilibrium solver hits a singularity (`L` has rank 4 instead of 5; the inverse on the orthogonal complement of `[1,1,1,1,1,1]` blows up because the second smallest eigenvalue `lambda_2 = 0`). Standard reaction (forbidden): add regularization `L + eps*I` to hide the blow-up. Hidden structure hypothesis: the multiplicity of the zero-eigenvalue breakdown directly counts disconnected islands (and small nonzero `lambda_2` measures the worst-case bottleneck cut, Cheeger conductance).

Toy separation test: Compute eigenvalues of `L` for Case X and Case Y via a local Python/NumPy script.
- Prediction: Case X has `lambda_2 > 0` (exact value `1.0`); Case Y has `lambda_2 = 0.0` (multiplicity 2 of zero eigenvalue).
- Observation: Case X eigenvalues `[0.0, 1.0, 1.0, 3.0, 3.0, 4.0]` (`lambda_2 = 1.0`); Case Y eigenvalues `[0.0, 0.0, 3.0, 3.0, 3.0, 3.0]` (`lambda_2 = 0.0`). Source: local Python script run on both adjacency matrices.
- Result: separates. Score: 1 separated pair out of 1 pair tested.

Falsification risk: Cospectral non-isomorphic graphs share the exact same Laplacian spectrum, so `lambda_2` alone cannot separate all topologies; finer eigenvector or nonlinear probes are needed for cospectral pairs.

Handoff record:
- Obstruction and pair: 6-cycle vs. two 3-cycles share node count 6, edge count 6, degree sequence `[2,2,2,2,2,2]`.
- External probe: Graph Laplacian heat-diffusion operator `L = D - A`, rigid to global connectivity.
- Dictionary: temperature to node load (holds); conduction to edge link (holds); unique equilibrium to 1D nullspace (fails on Case Y).
- Breakdown signal: Rank drop and `lambda_2 = 0` singularity encodes component count and bottleneck cuts.
- Toy separation test: Case X `lambda_2 = 1.0` vs. Case Y `lambda_2 = 0.0` via Python/NumPy, separates.
- Falsification risk: Cospectral non-isomorphic graphs produce identical spectra, making the probe non-separating on that class.
- Score: 1 separated pair out of 1 pair tested.

## Commands

- "show dictionary" lists each Domain B to Domain A mapping with its status.
- "show breakdowns" lists each singularity and the hidden structure hypothesis it encodes.
- "show record" emits the handoff record from Step 6.
- "save state" emits the probe, dictionary, breakdowns, and handoff record together.
- "resume from:" restores a saved handoff record and continues the work.
