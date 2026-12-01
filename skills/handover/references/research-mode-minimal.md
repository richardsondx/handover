# Research mode, minimal obligation ledger

This is the minimal variant of Research mode, built for the Gemini Q7 3-arm test (Arm 2). It keeps only the obligation ledger. It is a test treatment on branch `research/minimal-ledger`, not a product change. The full Research mode lives in `research-mode.md`.

## What the variant keeps

- Frozen target, under a version.
- Blocking obligations, kept apart from side results.
- Lean sorry and axiom audit.
- Hard stop, with a pass cap.

## What the variant does NOT have

- No route controller. There are no rival routes, no route statuses, no route proposals, and no route rotation. A graph that records a route is not a minimal-ledger graph.
- No test contracts. There are no written test contracts, no outcome-to-action branches, no inconclusive or execution-error outcome lists, and no discriminating-test selection. A graph that records a test contract is not a minimal-ledger graph.
- No stall-rule route rotation. The full mode's rule ("after two passes with no progress, the next pass must take a different route") cannot run here, because there is no other route to take. In this variant, two passes with no change to any blocking obligation means stop: write a dead-end report and do not run another pass.

## Flow

```mermaid
flowchart TD
    I[Task intake] --> R{Minimal ledger explicitly selected?}
    R -->|No: direct check or routine task| G[Existing Handover task graph]
    R -->|Yes: explicitly selected; a firing trigger is a suggestion the router records<br/>and asks about at Stage 1: the task asks to prove or refute an open technical claim,<br/>the task explicitly continues prior research,<br/>or a cross-run research graph already exists for the target| L[Obligation ledger]
    L --> X[Run existing task units and domain tools]
    X --> U[Update evidence and obligation statuses]
    U --> N{Goal reached, useful work remains, or stop?}
    N -->|Continue| X
    N -->|Stop| O[Report result, uncertainty, and next step]
```

The minimal ledger starts only when the task text or the Stage 1 package explicitly selects it. A firing trigger is a suggestion, not a start: the router records the suggestion and asks about it at Stage 1. Stage 1 records the mode picked (minimal ledger or ordinary workflow) and the reason either way. An ambiguous task with no explicit selection runs the ordinary workflow, recorded as assumed, with the reason.

## Target

- Record the exact statement or acceptance criterion, its source, and any human-reviewed interpretation.
- Freeze it under a version. Changing the target starts a new target version. Old versions stay in the record.
- A target change is an amendment. It needs reapproval and voids old verdicts, like any predicate amendment.
- When a target closes, record how it closed in `target.settlement`: the terminal state of each blocking obligation, and a kind of proved, refuted, or mixed that follows from those states. A target whose obligations were all refuted closes as refuted, not as proved.

## Obligations

- Keep a short list of blocking obligations. Each obligation holds its exact claim, its dependencies, its evidence, and its status.
- An obligation is blocking when the target cannot be called complete while it stays open.
- A target is settled when every blocking obligation is in a terminal settled state: formally proved or refuted within scope. `targetComplete` is true only then. An obligation that is unverified, conditional, a bounded probe, or in any other unsettled state keeps the target incomplete. No result closes a target without every blocking obligation settled.
- `target.settlement` names the terminal state each blocking obligation reached, one entry per obligation, and a kind that follows from those entries: proved when every obligation was formally proved, refuted when every obligation was refuted within scope, mixed when some were proved and some refuted. The kind never says proved for a target with a refuted obligation.
- Keep useful side results in a separate list. A side result never satisfies an obligation. A side result becomes blocker progress only when evidence connects it to a named obligation.
- Example: for Yang-Mills, the coupling divergence lemma is a formally proved side result. The uniform spectral-gap estimate is the unverified blocking obligation. The target stays incomplete while that obligation stays unverified.

## Evidence statuses

Use these exact statuses. Never collapse them into one confidence score. Never use a model rating, such as high leverage or novel, as evidence. These 9 statuses are the single canonical list for the minimal ledger, the same list as full Research mode. No other status may appear in a graph or a checker message, except that a checker message may name a rejected value only to reject it.

- formally proved
- conditional
- bounded probe
- literature support
- empirical observation
- expert judgment
- refuted within scope
- interrupted
- unverified

## Lean sorry and axiom audit

- A Lean unit with sorry true and status formally proved fails. Sorry is a proof defect that keeps the obligation unverified, not a status.
- A Lean unit that claims formally proved on compile-only evidence with no axiom audit fails.
- A Lean unit whose status is sorry, proved, failed, or open fails as off-enum.
- A bounded probe never becomes a proof. A conditional result never becomes unconditional without its conditions discharged.

## Hard stop

- The minimal ledger runs at most 3 passes in total. At 3 passes a dead-end report is mandatory, and no further pass runs. The cap is 3, not the full mode's 6, because there are no routes to rotate through: 3 passes is the whole budget the 3-arm test gives each arm.
- Record the total pass count in `researchPasses`, a non-negative integer counting every pass in the minimal ledger. Record the dead-end report in `deadEndReport`, a non-empty string naming what stopped.
- After two passes with no change to any blocking obligation, stop: write the dead-end report and do not run another pass. There is no different route to take, so a reframe record is not a valid outcome here. A graph that records `reframeOrStop` is not a minimal-ledger graph.
- Progress that resets the stall counter is only one thing: a blocking obligation reaching a new terminal settled state (formally proved or refuted within scope). A cosmetic status change does not reset the counter: moving an obligation from unverified to bounded probe, or any other non-terminal transition, is not progress.
- A dead-end report names what stopped, the true status of every obligation, what was tried, and what would unblock it.
- A justified stop is a good result. More generated lemmas or hypotheses are not evidence of better reasoning.
- The checker cannot prove from the graph alone that a counter reset was legitimate, because the graph holds no obligation history. The reset rule is a coordinator rule. The checker audits it through the cap and the dead-end report: it fails a graph that records 3 or more passes with no dead-end report, and it fails a graph with 2 or more passes without obligation change and no dead-end report.

## Resume

- A resumed run records the prior run's true status first: what finished, what was interrupted, and which obligations changed.
- A resumed run never re-runs a completed unit. It never claims an interrupted pass as done.
- If the saved history does not match the run exactly, the run fails closed with an error instead of guessing.

## Dependency invalidation

- When an assumption changes, mark every dependent decision and unit stale and recheck them.
- Preserve the historical evidence. A stale mark changes the status, not the record.

## Mixed tasks

- For mixed tasks, use research units for the investigation and normal build units for the implementation. Example: researching an audience uses research units, then building the site uses normal build units.
- For a site build, units might be design, content, implementation, checks, and deployment. Each has its own acceptance check and evidence. Publishing stays subject to the existing approval rules.
- For handling a task, units are the actions to complete, with their status, evidence, and any approval needed.
- For open-ended research, units represent claims or proof obligations. The added research fields track dependencies, sources, and whether a result is formal, conditional, or only a toy-model probe.

## How the graph schema differs from full Research mode

The graph file uses the same `researchGraph` definition in `skills/handover/handover-schema.json`. The fields are optional there, so a minimal-ledger graph still validates. The differences are what the variant forbids and what it narrows:

- No `routes` key. Full Research mode allows up to 3 routes. The minimal ledger allows none. A graph with a non-empty `routes` list is rejected by the minimal checker.
- No `tests` key. Full Research mode allows test contracts. The minimal ledger allows none. A graph with a non-empty `tests` list is rejected by the minimal checker.
- No `reframeOrStop` key. Full Research mode uses it to record the different route taken after two stalled passes. The minimal ledger has no route to take, so a graph with a non-empty `reframeOrStop` is rejected by the minimal checker. A stall is recorded with `deadEndReport` instead.
- `researchPasses` cap is 3, not 6. Full Research mode allows 6 passes (2 per route across 3 routes). The minimal ledger allows 3 passes total, and a graph at or over 3 passes with no `deadEndReport` fails.
- `passesWithoutObligationChange` at 2 or more requires a non-empty `deadEndReport`, not a `reframeOrStop` record.
- Kept unchanged: `target` (statement, version, source, settlement), `obligations` (ids, claims, dependencies, evidence, the 9 statuses), `sideResults` (separate list, never closes an obligation), `targetComplete` (true only when every blocking obligation is settled, with a matching settlement record), `priorRunStatus` (resume record), and `leanUnits` (sorry and axiom audit).

## Checker

- Run the minimal checker with `python3 scripts/check-research-mode.py --minimal FILE.json`. It checks the target, obligation links, closure, resume status, and Lean sorry rules exactly as the full checker does. It skips the route and test-contract checks, rejects any graph that carries routes, tests, or a reframe record, and enforces the 3-pass cap and the stop-on-stall rule through the dead-end report.
- The checker is deterministic. It runs on the file, not on the model's account of the run.
- The checker audits the record file, not the run. It cannot prove a stall-reset was legitimate, cannot prove independent adjudication, cannot prove a statement-fidelity review happened, and cannot enforce explicit selection. This spec states these limits.
