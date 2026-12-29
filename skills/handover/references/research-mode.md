# Research mode

For open research, apply the [progress check](../../../PROGRESS.md) before choosing work and before reporting credit. Resume the project history across agents, carry forward open assumptions and stop retired routes.

Research mode is an optional route inside Discovery. It runs on the existing Handover task graph. It adds records to that graph. It adds no new reasoning skill and no second graph.

## Flow

```mermaid
flowchart TD
    A["Router makes a suggestion"] --> B{"Research mode explicitly selected?"}
    B -->|No| C["Use the standard workflow"]
    B -->|Yes| D["Check prior work and compare up to three routes"]
    D --> E["Plan a test and the next action for each outcome"]
    E --> F["Run the test and review the evidence independently"]
    F --> G{"What did we learn?"}
    G -->|More to test| E
    G -->|Goal settled or limit reached| H["Report findings and gaps"]
```

## Research checks

For multi-batch Forge campaigns, use [campaign review](campaign.md) before adopting a new route or carrying evidence across runs.

Apply [Frontier Audit and Posterior Ambiguity Attack](research-checks.md) inside the approved envelope. Use the audit before committing to a route and the attack before adopting a decision-changing inference. Neither check changes the frozen target or expands permissions.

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

## Routes

- Keep up to 3 rival routes alive. Each route records its rationale, assumptions, dependencies, bottleneck, failure condition, and status.
- Status values: active, stalled, abandoned, done. A route is abandoned only when its load-bearing premise fails, with the evidence named.
- Merge paraphrased routes that depend on the same untested step. Two wordings of one bet are one route.
- Existing skills propose and challenge routes. Discovery and First Principles generate them. Inversion, Falsification, Structural Probe, and Executable Referee help construct and check tests.

## Tests

- Every test carries a written contract before it runs: the routes it distinguishes, the protocol, the cost cap, the scope, the possible outcomes, and the action for each outcome.
- Outcomes must include inconclusive and execution error. An outcome with no action is not a contract.
- A test whose meaningful outcomes all lead to the same next action is low value. It does not run.
- Prefer feasible tests that discriminate live routes or settle a shared blocker, while checking that the result applies to the actual target.
- Allow "no informative test available" as a legitimate result. It is a finding, not a failure.
- Use no invented probability scores. Compare routes by which result would change the next decision, with the evidence named.

## Adjudication

- A separate checker evaluates the test specification, artifact, sources, and environment. The checker is never the author of the test.
- The checker updates only the routes that depend on the result. Other routes keep their status.
- An inconclusive result does not refute a route.
- A toy counterexample rejects only the intermediate claim it actually tests. It does not reject the target.
- A bounded probe never becomes a proof. A conditional result never becomes unconditional without its conditions discharged.
- The biomedical adapter is DRAFT and EXPERIMENTAL, pending its own proof run. No claim in it is proven.

## Provenance

- Every test that runs records provenance in `provenance`, one record per executed test. A record holds the frozen test spec, the raw runner output, the adjudicator identity, and the run log reference.
- The test spec holds the command and the input commit or artifact SHA, plus `testSpecHash`, the sha256 of the canonical JSON of the spec. Canonical JSON means keys sorted, no spaces, UTF-8.
- The runner output holds the raw stdout, the exit code, the environment and tool versions, and the output artifact hashes, plus `runnerOutputHash`, the sha256 of the canonical JSON of the output.
- The record names an author identity and an adjudicator identity. The two must differ. The author is the identity that wrote the test. The adjudicator is the identity that wrote the verdict.
- The run log reference names the append-only run log entry for the execution.
- The checker recomputes both hashes from the raw fields carried in the record and compares them with the stored hashes. A hash changed without its content, or content changed without its hash, fails. A missing hash, a missing identity, or matching author and adjudicator identities fails.
- The runner now ships in the repo: scripts/run-test.py. It copies the declared inputs into a fresh temp dir, hashes each one, appends a sealed start record to a JSONL run log before execution, runs the command with a scrubbed environment (shell=False, timeout), hashes the declared artifacts, and appends a sealed finish record after. Each record carries a seq, a prevHash chain link, a recordHash, and an HMAC-SHA256 under a per-run key the supervisor holds outside the agent's tree. The start record freezes two spec hashes: specSha over the runner's frozen spec form, and graphSpecSha over the graph form of the spec (command string plus input hash).
- The supervisor anchor: the runner requires --expected-prev-head on every call and refuses to append to a log whose verified head differs. The supervisor launches the runner, reads the printed HEAD line, and holds it outside the log. The checker requires that head back as --expected-head.
- Executed tests: a test marked with "executed": true, or an "execution" object, is an executed claim. The checker then requires --run-log, --hmac-key-file, and --expected-head, and fails unless every executed test binds to exactly one finish record (spec hash frozen before the run, output hash equal, runLogRef resolving to the finish record) and every finish record binds back to exactly one graph record. One attempt per test per log. An executed claim with no log, a missing record, an edited or reordered or truncated log, a fabricated record, and a spec changed after the run all fail the checker.
- Legacy path: a graph with no executed test keeps the record-level checks above, and its hand-written records stay records, not execution proof. The run report must state which path a graph took.
- Trust limits, stated plainly. Whoever holds the HMAC key or controls the machine can forge a log; on a single-user machine a worker that reads the supervisor's key file holds the key, and the head anchor is the control that survives that case, only when the supervisor holds the head outside the worker's control. The temp dir is not hermetic: the command runs under the same user, can read undeclared files by absolute path, and can reach the network; only declared inputs are hashed. Runs an agent makes outside the runner stay invisible; the log accounts for every run inside it, never for every experiment. Author and adjudicator are label checks; the checker cannot prove two identities are really separate people or sessions. Provenance proves which bytes ran and what bytes came out. It does not prove the test means what it claims.

## Statement fidelity

- A Lean unit that claims formally proved must carry a fidelity review record. The record is defined in the Lean adapter. It names the statement author and a reviewer who is not the statement author, hashes the theorem statement plus its transitive custom definitions, and records both mandatory sanity lemmas by name and statement.
- The checker enforces the presence and shape of the record, recomputes its hash, and checks that the reviewer differs from the statement author. The checker does not judge the mathematics. It cannot tell whether the statement captures the intended problem, whether a witness is really non-trivial, or whether a definition really trivializes the theorem. Those judgments belong to the reviewer, and the record is the evidence that the review happened.

## Evidence statuses

Use these exact statuses. Never collapse them into one confidence score. Never use a model rating, such as high leverage or novel, as evidence. These 9 statuses are the single canonical list for Research mode. No other status may appear in a graph, an adapter, or a checker message, except that a checker message may name a rejected value only to reject it.

- formally proved
- conditional
- bounded probe
- literature support
- empirical observation
- expert judgment
- refuted within scope
- interrupted
- unverified

## Stall, reframe, stop

- Research mode runs at most 6 passes in total: 2 passes per route across at most 3 routes. At 6 passes a dead-end report is mandatory, and no further pass runs.
- Record the total pass count in `researchPasses`, a non-negative integer counting every pass in Research mode. Record the dead-end report in `deadEndReport`, a non-empty string naming what stopped.
- After two passes with no progress, the next pass must take a different route or produce a dead-end report.
- Progress that resets the stall counter is only one of these two things: a blocking obligation reaching a new terminal settled state (formally proved or refuted within scope), or a new route opening with a discriminating test. A cosmetic status change does not reset the counter: moving an obligation from unverified to bounded probe, or any other non-terminal transition, is not progress.
- A dead-end report names what stopped, the true status of every obligation, what was tried, and what would unblock it.
- A justified stop is a good result. More generated lemmas or hypotheses are not evidence of better reasoning.
- The checker cannot prove from the graph alone that a counter reset was legitimate, because the graph holds no obligation history. The reset rule is a coordinator rule. The checker audits it through the cap and the reframe record: it fails a graph that records 6 or more passes with no dead-end report, and it fails a graph with 2 or more passes without progress and no reframeOrStop record.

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

## Router

- Research mode starts only when the task text or the Stage 1 package explicitly selects it. A trigger firing is a suggestion, not a start: the router records the suggestion and asks about it at Stage 1. A prove-or-refute phrasing is a suggestion the router records and asks about at Stage 1, not an automatic start. Stage 1 records the mode picked (Research mode or ordinary workflow) and the reason either way. An ambiguous task with no explicit selection runs the ordinary workflow, recorded as assumed, with the reason.
- Triggers: the task asks to prove or refute an open technical claim, the task explicitly continues prior research, or a cross-run research graph already exists for the target. The triggers name when Research mode is a candidate. A firing trigger is a suggestion, not a start.
- A missed trigger and a false routing are both routing failures. The eval suite holds one test for each.

## Checker

- scripts/check-research-mode.py checks a research graph file after the run. It checks the target, obligation links, test contracts, route count, stall records, resume status, and Lean sorry rules where Lean units exist. It also checks the 6-pass ceiling: a graph recording 6 or more passes with no dead-end report fails. When `targetComplete` is true it also checks that every blocking obligation is settled and that `target.settlement` names each obligation's terminal state with a matching kind; a missing or mismatched settlement record fails.
- It also checks provenance records when present: it recomputes each test spec hash and runner output hash from the raw fields in the record and checks that author and adjudicator differ. For executed tests it runs the strict path in the Provenance section: it verifies the sealed run log against the supervisor-held head and binds the graph to the log in both directions. It also checks Lean fidelity reviews: a unit claiming formally proved with no fidelity review fails, and a review with a mismatched hash, a reviewer who is the statement author, or a missing sanity lemma fails.
- The checker is deterministic. It runs on the file and the log, not on the model's account of the run. On the legacy path it validates the record, not the harness. On the strict path it proves the log is the log the supervisor anchored and that the graph's executed claims match it. It does not judge the mathematics behind a fidelity review, and it cannot see runs that never entered the log.

## Required progress history for campaign validation

Before signing a new v2 graph, embed the project journal as progressHistory. Use initial open and a separate history for quantitative components. Its target equals target.statement and its scope is the campaign target digest. Include one entry per nonlegacy research pass in order, excluding controls. Use the batch route and set evidence to campaign.digest of the ordered list of campaign.evidence.sha256 values for the pass. Credit requires a policy reviewer independent of graph and pass authors. A target verdict still requires settlement of all blockers. The graph approval covers the history. For older signed graphs use their pinned historical checker for replay only. Never edit a signed graph or infer new approval from a replay.
