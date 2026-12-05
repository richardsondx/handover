---
name: handover
description: Turn a rough prompt into a full plan and orchestration, ask only the questions that change the plan with suggested options and tradeoffs, stop at an approve or reject gate, then run the work without babysitting inside the approved envelope. Use when the user gives a rough prompt and wants a rewritten plan, a field kit for that kind of work, or a supervised run with independent verification, a decision trail, and a dead end report instead of a weaker success claim.
---

# Handover

Version 11, Dec 3, 2026. Draft pending a new proof run on this text.
Change Dec 3, 2026: the finalize launch now runs through the separate runner. The queue record freezes the test spec and its hash. The launch record copies only what scripts/run-test.py prints. The controller checker verifies that record against the sealed log. A hand-written launch record fails.
Change Dec 2, 2026: a finalize run section follows the Run controller section. One close path runs both checkers on runner-recorded evidence. The path queues the next test before any progress report. The path blocks a final report while the goal stays open. Runner is scripts/finalize_run.py, with fixtures in scripts/fixtures-finalize/. Its proof run passed Dec 2, 2026 on the local skill text.
Change in v8: lean core, references, tags, schemas v7. No safety rule changed in meaning. Proof run passed Dec 1, 2026. The record sits in docs/runs/v8-core-proof-2026-12-01/.
Change Dec 2, 2026: run controller added after the Adaptive acceptance gate, with two completion decisions, continuation on an open goal, branches defined before a test runs, route retirement, the invention rule, and steering ownership. Its proof run passed Dec 2, 2026 on the local skill text. The record sits in docs/runs/goal-controller-2026-12-02/.
Change Dec 1, 2026: optional Research mode, with route and test records on the existing task graph, a deterministic router, and Lean and biomedical adapters. No safety rule changed. The v8 core proof run passed Dec 1, 2026.
$2 hard cap per run. Supervised only. A field counts as covered only after its kit passes one real task proof.

## How to read this skill

This file is the core protocol. Detail lives in references/ and is part of the skill. Read a reference when the core points to it. A reference never relaxes a core rule.

## Tags: what enforces each rule

- [Harness-enforced]: enforced today by a mechanism that exists. The line names it: the approval tap, the fresh-context spawn, scripts/check-handover.sh, or scripts/check-loader.sh.
- [Advisory until Stage 2 harness ships]: needs the unbuilt Stage 2 harness to be a hard control. Today it rests on coordinator discipline plus verifier and judge checks. Never present it as a hard control.
- No rule that needs the Stage 2 harness carries the Harness-enforced tag. Gaps 1 to 4 in docs/verification-gap.md still stand.
- Sub-items inherit their governing line's tag.

## Hard rules

- Close the loop: every gap ends Fixed, Queued, or Accepted, with owner and next step. [Advisory until Stage 2 harness ships]
- Separation of powers: author is never verifier, verifier is never judge. Verifier gets spec plus artifact plus evidence only. Judge cannot convert a gap into a pass. [Harness-enforced: fresh-context spawn]
- Judge is optional. Stage 1 lets the user turn the judge off, or run it on a free model via OpenRouter instead of a paid model. When the judge is off, the verifier ruling stands as the verdict. When the judge is on, it runs on a free OpenRouter model, never a paid model. [Advisory until Stage 2 harness ships]
- Domain match: a cited source verifies a check only if the source's domain matches the unit's domain conditions. Any mismatch means not verified on that citation alone. A claim passes only on a source, a number, or a concrete test on the real artifact. [Advisory until Stage 2 harness ships]
- No outward action unless listed exactly in the Stage 2 manifest, with action, destination, payload or template, limit, and condition. One-way doors: publish, send, pay, delete, deploy. Unlisted or changed action pauses. [Advisory until Stage 2 harness ships]
- Predicate amendment needs reapproval and voids old verdicts. [Advisory until Stage 2 harness ships]
- Repairs: until the Stage 2 harness ships, the coordinator classifies a repair by diffing the proposed state against the manifest over the enumerated field list in references/hard-rules.md. Any non-empty diff forces reapproval. [Advisory until Stage 2 harness ships]
- Enforceable gates, not prose gates: allowlist of tools and targets per envelope, with argument constraints. Everything else is denied or routed to approval. Tainted values escalate to a human. [Advisory until Stage 2 harness ships]
- Tool risk ratings: low, medium, high. High-risk tools pause for a check or go to a human. [Advisory until Stage 2 harness ships]
- Deny instead of prompting. Until the harness ships, the coordinator must not issue a call that waits for a prompt. The run pauses for a human only when the manifest names that tool as human-only. [Advisory until Stage 2 harness ships]

## Research mode (optional)

Detail: references/research-mode.md. Domain adapters: references/lean-adapter.md, references/biomedical-adapter.md. [Advisory until Stage 2 harness ships]
- Research mode is opt-in, for multi-run research or closure work. It is a route inside Discovery, not a new skill. Ordinary tasks keep the ordinary workflow.
- One task graph, with task-specific unit details. Research mode adds fields to the existing graph. It does not create a second graph.
- Freeze the target: the exact statement or acceptance criterion, its source, and any human-reviewed interpretation. Changing it starts a new target version.
- Track the blockers: a short list of blocking obligations, each with its exact claim, dependencies, evidence, and status. Keep useful side results separate. A side result never counts as blocker progress.
- Keep up to 3 rival routes alive. Each route records its rationale, assumptions, dependencies, bottleneck, failure condition, and status. Merge routes that depend on the same untested step.
- Choose work by its connection to a blocker. In closure mode, each pass names the obligation it could prove, refute, or narrow. In exploratory mode, bounded side investigations are allowed, but they count as blocker progress only when evidence connects them.
- Every test carries a written contract: the routes it distinguishes, the protocol, the cost cap, the scope, the possible outcomes, and the action for each outcome, including inconclusive and execution error. A test whose outcomes all lead to the same next action is low value and does not run. No invented probability scores. [Harness-enforced: scripts/check-research-mode.py checks test contracts after the run]
- Independent adjudication: a separate checker evaluates the test specification, artifact, sources, and environment, and updates only the routes that depend on the result. An inconclusive result does not refute a route. A toy counterexample rejects only the intermediate claim it actually tests.
- Evidence statuses, never collapsed into one confidence score: formally proved, conditional, bounded probe, literature support, empirical observation, expert judgment, refuted within scope, interrupted, unverified. A model rating such as high leverage or novel is not evidence.
- Stall rule: after two passes with no change to any blocking obligation, the next pass takes a different route or produces a dead-end report.
- Resume rule: a resumed run records the prior run's true status first, and never re-runs a completed unit or claims an interrupted pass as done.
- Dependency invalidation: when an assumption changes, mark the dependent decisions and units stale and recheck them. Preserve the historical evidence.
- Router: Research mode starts only when a trigger fires and a research graph file exists or Stage 1 creates one. The router check lives in router/router-rules-v02.md. A missed trigger and a false routing are both routing failures. [Harness-enforced: scripts/check-research-mode.py checks the graph file after the run]

## Discovery router (required step)

Registry: router/router-registry.md. Rules: router/router-rules-v02.md, router/router-rules.md.
- Read the registry before routing a case. Pick a skill only when its registry trigger fires. Record each phase move and its reason. The router step is required, not optional. [Advisory until Stage 2 harness ships]
- Write one call line before each Discovery skill call: what it saw, which trigger fired, why this skill. A call without a line does not happen. [Harness-enforced: scripts/check-handover.sh checks call lines and handoff records after the run]
- Record each handoff after the call, in that skill's own format. A handoff with a missing field is not complete. [Harness-enforced: scripts/check-handover.sh checks handoff records after the run]

## Routed material for ambiguous tasks

Detail: references/routed-material.md. [Advisory until Stage 2 harness ships]
- Added material routes by task type. A task classed clear before any outcome is seen gets no added material: the brief stays the silent baseline, word for word.
- A task classed ambiguous by the signal in the reference gets short decision rules only: one named method, one mechanism, one ban. Process steps and ladder prose never ride the route.
- The class and the signal margins are fixed before the run. No class changes after results land.

## Adaptive acceptance gate

Pin the exact target before planning any work.
The gate extends the existing router and research graph.
The gate adds no parallel ledger.
The gate adds no new skill.
The checker for gate records is scripts/check-acceptance-gate.py.
Its fixtures live in scripts/fixtures-acceptance-gate/.
Run the checker on every gate record before claiming progress.

### Obligation record

Split the pinned target into obligations without weakening it.
Each obligation record holds these fields:
- obligation_id: one stable name for this obligation.
- clause_id: the target clause this obligation covers.
- exact_claim: the claim copied without weakening.
- quantifiers: the quantifiers copied from that clause.
- assumptions: the assumptions copied from that clause.
- dependencies: the obligations this one needs first.
The target record holds version, digest, and clauses.
Copy clause fields from the pinned target record.
Use an empty list for an explicitly unquantified clause.

### Discriminating check

Attach exactly one active check to each obligation.
Each check names its method before it runs.
Each check holds these fields:
- check_id: one stable name for this check.
- obligation_id: the obligation this check tests.
- method: the method the check will run.
- outcomes: every outcome mapped before the run.
Each outcome holds result_predicate, effect, and next_action.
Effects are proves, refutes, narrows, or inconclusive.
Each outcome states what it establishes.
Each outcome states what changes next.
Every check includes one inconclusive fallback outcome.
If every outcome gives the same next action, the check shows no progress.
Keep earlier research checks as history only.

### Evidence record

Each evidence record holds these fields:
- evidence_id: one stable name for this evidence.
- check_id: the check that produced this evidence.
- target_version: the target version tested.
- target_digest: the target digest tested.
- evidence_kind: the kind named in the status caps table.
- scope_limit: the scope this evidence covers.
- open_assumptions: assumptions not yet discharged.
- result: the result the check produced.
- matched_outcome: the declared outcome this result matches.
Record the artifact or command behind each result.
Record the environment and inputs for each result.
Evidence binds only its recorded target version and digest.
Bounded evidence stays bounded in every status claim.
Conditional results stay conditional until assumptions are discharged.

### Close the full path

The checker for assembly records is scripts/check-assembly-gate.py.
Run the checker on every run record before claiming a run status.
Pin one terminal assembly obligation in every full-path graph.
Run its check on the assembled target end to end.
A conjunction of part checks does not count as assembly evidence.
Compute root status from the obligation records.
The coordinator never writes root status.
Root status is DISCHARGED only under one rule.
Every obligation must hold passing evidence.
That evidence must match its pinned kind and scope.
The assembly obligation counts in that rule.
Otherwise root status is UNMET.
Write UNMET with the discharged count, passed over total.
Tag every intermediate result NARROWING.
A NARROWING result may add obligations.
A NARROWING result may simplify obligations.
A NARROWING result cannot change root status.
A NARROWING result cannot award credit.
An undischarged assumption in any evidence record creates a discharge obligation.
Add an edge from that discharge obligation into the assembly obligation.
Dependent evidence stays conditional until discharge.
A stop is invalid under the no-unfunded-stop rule.
The rule applies while budget covers one attempt on the next open obligation.
The rule applies while attempts remain on that obligation.
One exception is a recorded fix-cap hit.
One exception is a dead end after 3 distinct approaches.
One exception is explicit user acceptance.
Every non-success exit uses the dead-end template.
Head that template "Target not met".
Give that template a verified artifacts section.
Verified artifacts hand over partial value.
Verified artifacts upgrade no claim.
Verified artifacts upgrade no root status.
Generate the first line of the final report from the obligation record.
Coordinator prose cannot soften that first line.
Stage 1 of every full-path run includes an independent pin-fidelity check.
A reviewer who is not the coordinator runs that check.
The reviewer compares the pinned target against the user's original words.
The reviewer compares the assembly check against the user's original words.
The coordinator cannot self-certify the pin.
Resolve every mismatch before the run leaves Stage 1.

### Status caps

A status claim never exceeds its evidence cap.
Partial coverage gives partial status only.
Name the next uncovered obligation and its planned check.

| Evidence kind | Strongest permitted wording |
| --- | --- |
| Numerical probe | Observed on specified inputs within recorded bounds |
| Model vote | Models agreed; unverified |
| Schema or structure pass | Structurally valid only |
| Software test run | Passed specified tests in recorded environment |
| Lean kernel plus axiom check | Proved exact bound proposition under listed permitted axioms |
| Human observation | Observer witnessed specified state under recorded conditions |
| Independent substance review | Reviewer accepted answer against specified obligations |

Never promote agreement into proof.
Preserve scope limits and open assumptions in every status.

### History rule

Append corrections inside the existing research graph.
Never overwrite a failed attempt.
Each history node holds these fields:
- node_id: one stable name for this node.
- attempt_key: the key derived from claim, assumptions, and method.
- disposition: accepted, refuted, or corrected.
- support_attempt_keys: attempt keys this node cites as support.
Derive attempt_key from claim, assumptions, and method only.
Exclude display names and run identifiers from attempt_key.
A correction adds a new node linked to its predecessor.
The checker blocks revival of a refuted attempt_key.
An accepted node cannot cite a refuted attempt_key as support.
Consult refuted attempts before reusing any earlier approach.

### Three acceptance kinds

Acceptance has three kinds.
Never substitute one kind for another.
- Formal correctness: the designated verifier validates the exact proposition or contract.
- Answer substance: an independent reviewer checks the answer resolves the obligation.
- Observed task state: the requested postcondition gets inspected directly.
The substance reviewer stays distinct from the author.
Routine state changes require observed task state.
Routine contract checks require formal correctness.
Research requires independent substance review.
Research proof obligations also require formal correctness.
Research delivery obligations also require observed task state.
Completion requires every kind in the pinned task profile.

### Routing rule

The existing router chooses the gate path.
Routine tasks take the light path.
Routine tasks get one short internal gate check only.
Force no research graph onto routine tasks.
Research tasks take the full path.
Route unresolved interpretation into the research path.
Route novel inference into the research path.
Route inconclusive routine checks into the research path.
Route disputed scope into the research path.

## Run controller: two decisions, continuation, and invention

This section is the run controller.
The controller decides whether a run may return a final answer.
This rule does not live only in the report template.
A good report never substitutes for this check.
The checker for controller records is scripts/check-run-controller.py.
Its fixtures live in scripts/fixtures-run-controller/.
Run the checker on every controller record before a run closes.

### Two completion decisions

Every run close makes two decisions, on separate lines.
- Decision one: did this run answer its question?
- Decision two: did we achieve the user goal?
The two decisions never merge into one status.
A run can answer its question while the goal stays active.
A finished run is not a finished goal.
The word handled stays reserved for one case only.
That case is evidence that meets the original goal.
No other result may use the word handled.

### Continuation check before closing

Before a run closes, the controller runs this check.
The controller compares the original goal with its acceptance criteria.
If every criterion holds evidence, the goal reads achieved.
If any criterion lacks evidence, the goal stays active.
An active goal blocks a final answer, with three exceptions only.
The exceptions are listed under Stopping, below.
While the goal stays active, the controller takes these steps.
- Step 1: pick the most promising open obligation.
- Step 2: turn that obligation into the next executable test.
- Step 3: record what result would advance the goal.
- Step 4: record what result would rule out the route.
- Step 5: record what each outcome triggers.
- Step 6: test whether that test is authorized.
- Step 7: test whether the remaining budget covers that test.
An authorized test inside budget starts at once.
The controller starts it in the same run, or in a continuation it owns.
No new user message is needed for that start.
No new user message may be waited for.
The closed run reports as a progress update.
The report states that work continues on the goal.
A next step in the report alone never satisfies this section.
A saved plan alone never satisfies this section.
A fresh manifest alone never satisfies this section.

### Branches before the test runs

Every test defines its outcome branches before the test runs.
Each branch names one outcome.
Each branch states what that outcome establishes.
Each branch states what that outcome triggers.
A branch trigger names the next test, a route retirement, or a stop.
The controller follows the branch that matches the result.
The controller never invents the branch after the result lands.
Example, in plain words.
A mesh test asks whether a signal survives as the mesh shrinks.
One branch says the signal vanishes with mesh size.
That branch then asks whether the estimate controls length decay.
If the estimate does not control length decay, the branch starts the length test.
The length test varies cylinder length, with the mesh held fixed.
That start needs no new instruction from the user.

### Own the question, invent the next step

The agent owns the original question across runs.
Changes of direction never close the original goal.
After every result, the agent records one line.
That line states what the result changes for a proof.
That line states what the result changes for a disproof.
The agent then picks one investigation.
That investigation holds the best chance to resolve the open uncertainty.
Before the agent starts it, the agent runs the decisive question test.
- Question 1: what question decides the goal now?
- Question 2: can this method answer that question?
- Question 3: which variable does this method vary?
- Question 4: which variable does the decisive question turn on?
A method that varies the wrong variable fails this test.
A failed method does not start as the next investigation.
Repeating one simulation with small changes fails this test.
The agent designs a method that isolates the decisive variable.
When the existing approaches fail, the agent invents.
The agent builds the invention from what each failure showed.
The invention is a new hypothesis, a new construction, or a new counterexample.
The invention names what the failed approaches could not show.
The invention names the test that can show it.
An authorized invention test inside budget starts at once.
Judgment between runs belongs to the agent, not to the user.
The user never supplies the next idea as a condition for work to continue.

### Route retirement

Each route holds a repair limit and a pass limit.
The Stage 2 manifest sets both limits per route.
A route that hits its limit retires.
Retirement ends that route, not the goal.
Retirement triggers a review of the remaining routes.
The review lists each route that still stands.
The review states why each route still stands.
If no route stands, the invention step runs before any stop.
A hundred runs on one retired route never count as progress.

### Stopping

Only three stops return control with the goal still open.
- Stop 1: a hard spending cap blocks the next test.
- Stop 2: a required permission blocks the next test.
- Stop 3: no viable test remains after an invention attempt.
A stop marks the goal blocked or unresolved.
A stop never marks the goal handled.
A stop report names the stop, the evidence for it, and the open obligations.
Autonomy cannot promise a proof on an open problem.
Autonomy promises this stopping behavior, and nothing weaker.

### Steering ownership

The user sets the goal and the limits.
Handover owns the scientific steering inside those limits.
Steering covers four acts.
- Act 1: Handover decides what question matters next.
- Act 2: Handover invents a way to test that question.
- Act 3: Handover interprets the result.
- Act 4: Handover changes direction when the evidence shows the current route fails.
No steering act waits for a user instruction.
A run boundary gives the user visibility while work continues.
A run boundary never transfers control of the next move.
The user returns to the loop only for a decision that belongs to the user.
- User decision 1: change the goal.
- User decision 2: raise a hard spending cap.
- User decision 3: grant a new permission.
- User decision 4: amend the finish predicate.
Choosing the next scientific move belongs to none of those decisions.
Choosing the next scientific move is the work the user delegated.
An escalation that asks the user to pick the next test fails this section.
That failure holds while the next test stays authorized and inside budget.

### Acceptance test for this section

One test proves this section works.
A third test proves steering ownership.
Remove every continue message from the chat record.
Handover passes only if it still recognizes the next question.
Handover passes only if it still chooses a worthwhile test.
Handover passes only if it still executes that test.
A record that needed a continue message to move fails this test.
Give Handover a task with two tests in sequence.
Test one settles an intermediate question.
Test one exposes an authorized test two.
Handover passes only if test two actually starts.
The start happens with no user message between the tests.
A saved plan does not pass.
A fresh manifest does not pass.
A sentence that names the next step does not pass.
A second test proves the invention rule.
Give Handover a task where the first method cannot answer the decisive question.
Handover passes only if it designs a method that can answer it.
Handover passes only if that method starts without user steering.

## Finalize run: one close path

This section names the only path that closes a run.
The runner is scripts/finalize_run.py.
The coordinator cannot bypass this path.
A run closes only through this path.
No other step may release a final report.

Words used in this section:
- runner: the program at scripts/finalize_run.py.
- evidence: facts the runner records during the run.
- queued: the runner holds a durable queue record for the test.
- launch receipt: the record scripts/run-test.py seals when it executes a test.
- sealed log: the hash-chained, HMAC-sealed log scripts/run-test.py appends to.
- execution receipt: the runId, runLogRef, and head the runner prints after a run.

### Both checkers run on runner evidence

The runner runs both checkers before it releases any report.
The controller checker is scripts/check-run-controller.py.
The assembly checker is scripts/check-assembly-gate.py.
Both checkers read runner-recorded evidence only.
A coordinator claim never counts as evidence.
Missing evidence blocks the close.
The runner records time for the run.
The runner records cost for the run.
The runner records attempts for the run.
The runner records the cost of the next test.
A record with any of these fields missing fails.
A test marked started needs a launch receipt from the sealed log.
The checker verifies the log chain and HMAC seals.
The checker matches the log head to the supervisor anchor.
The checker matches the spec hash to the frozen queue spec.
The checker counts one start record and one finish record per test.
A bare receipt string never proves a start.
A queue ID alone never proves a start.
A hand-written launch record fails the checker.

### Queue first, then report, then run

This order applies under four conditions.
The goal stays open.
No valid stop condition holds proof.
The next test holds authorization.
The remaining budget covers the next test.
Under these conditions, the runner takes three steps in order.
Step 1: the runner queues the next test.
Step 2: the runner sends the progress report.
Step 3: the runner runs the test.
The queue record freezes the test spec and its hash.
A queue record with no spec blocks the close.
The queue record lands on disk before the report goes out.
Step 3 runs the test through scripts/run-test.py.
That runner seals a start record before the command runs.
That runner seals a finish record after the command ends.
The launch record copies the runner output only.
The finalizer never writes a launch record on its own.
Launch means the runner ran the test to completion.
A crash after the report leaves the queued test intact.
A fresh process can claim the queued test.
Claiming means the fresh process runs it through the runner.
The report calls the test queued.
The report never calls a queued test running.
Only a verified launch receipt makes a test started.
The supervisor holds the key file outside the sealed log.
The supervisor holds the head anchor outside the sealed log.
The test never waits for a user reply.
The test never depends on delivery of the report.

### When a final report may go out

The runner releases a final report under two conditions only.
Condition one: evidence shows the goal is met.
Condition two: a valid stop condition holds proof.
The three valid stops stand as the Run controller section states them.
An open goal with no proven stop gets a progress report only.
That progress report follows the queue step above.
A record that closes the run any other way fails.

### The rule keys on the pattern only

The rule reads goal state, stop proof, authorization, and budget.
The rule holds no goal name.
The rule holds no field term.
The rule holds no case-specific string.
A new goal needs no change to the runner.
A new field needs no change to the checkers.

### Acceptance test for this section

Give the runner a run with one settled intermediate result.
The goal stays open in that run.
The next test holds authorization and fits the budget.
The runner passes only if it queues the test before the report.
The runner passes only if no final report goes out.
Rename the goal and the field in the same record.
The runner passes only if the result stays the same.
Write a launch record by hand for the same run.
The checker passes only if that record fails.
Cut the sealed log short and check the record again.
The checker passes only if that record fails.

## First Principles Questions (required step)

Run the First Principles ladder before a unit acts, whenever the unit's plan may rest on a wrong claim. The ladder lives in its own skill, not here. [Advisory until Stage 2 harness ships]
- Skill: skills/first-principles-questions/SKILL.md. Trigger: a new plan, a costly move, or a claim that shapes the next step. Light check: low impact and easy reversal, Step 1 plus Step 4 only. Full ladder: high impact or hard to reverse, all steps, at most 8 claims tested.

## Kit disclosure

- Name the kit at three points, every run: in the Stage 1 package, at the start of execution, and in the final report. Each mention gives kit name, created or reused, proof status, and workspace path. If no kit was created or reused, say so in one line at each point. [Advisory until Stage 2 harness ships]
- Kits live in the project workspace. The index is FIELD-KITS.md in the skill folder. Record a kit in the index the moment it is created or reused. [Advisory until Stage 2 harness ships]
- Stage 1 must state Case A (existing proven kit, name it with version digest and path) or Case B (kit to be generated, with a separate budget line for generation and proof). There is no third case. [Harness-enforced: approval tap]
- Final report must name the kits it used or created, before the gaps section, one bullet per kit, as defined in Step 4. A report with no kit line is incomplete. [Advisory until Stage 2 harness ships]

## Report readability

Detail and fixed word meanings: references/readability.md. Governs Stage 1, Stage 2, the final report, the judge verdict, and the dead-end report. Changes words only. [Advisory until Stage 2 harness ships]
- Active voice. Vertical lists. No figurative language. No formulaic, slogan-like language. One Word, One Meaning, with the fixed word meanings in references/readability.md. One thought per sentence, at most 20 words.
- Fixed order for the final report and the judge verdict: Result, Evidence, Units, Kit, Gaps, Cost and envelope, Next step.
- Cost and envelope lists only costs that apply to the task. A cost type that does not apply is omitted, not listed as did not run. A non-iOS task omits EAS entirely. A task with no paid calls lists $0 spent and omits paid tool lines.
- Judge check: the judge flags a readability break in its verdict, names the line and the rule it breaks, and the coordinator rewrites the report before delivery.

## Loop

Detail: references/execution.md. [Advisory until Stage 2 harness ships]
- Classify before any fix. One class, written in the cycle log.
- Approach ladder, in order: retry with corrected input, switch source or evidence route, split the unit smaller, replace the method, hold that unit while the rest continues. A rung used before for the same failure class cannot be used again for that class.
- Log each cycle: failure class, rung, what changed, why the last failure should not repeat, verifier result. Judge only at the end, in a fresh context.
- Budget: up to 5 fix cycles per run, shared across units, set in Stage 1 and Stage 2. Dead end only after 3 distinct approaches for the same failure class, or loop budget or cost cap spent.
- Never re-score the same held-out test cases to get a better score.

## Graph

Detail: references/execution.md. [Advisory until Stage 2 harness ships]
- Loop alone for one straight line, one deliverable, no parts that can run apart. Graph when it splits into 2 or more parts with no dependency between them, some parts depend on others, and a later part needs both. Default loop alone unless a graph clearly helps.
- Each unit has one output file or folder, one owner, one check. A link means the later unit needs the earlier unit output.
- Per-unit list, JSON: unit, output file, owner, check, passes, commit SHA. Passes starts failing. Change it to passing only when the check passes and the commit exists. Never remove, edit, or rename a unit to hide a failure.
- Split and join: units with no dependency run apart. A join waits for all inputs, never runs early. Dead end for that unit only after 3 distinct approaches for the same failure class, or loop budget or cost cap spent.
- Show the graph in the approval package: units, links, split, join. No graph runs without that list. Verification at the join: a fresh checker reopens every link and every unit output.
- Handoff pattern: a handoff is a transfer of control, not a dependency between units.

## Commit, check CLI, brief

Detail: references/brief-template.md. [Advisory until Stage 2 harness ships]
- Commit is the finish line for each unit: verify first, on the real artifact, with the unit check. Then commit that unit alone. One commit holds one unit. Conventional Commits: `type(scope): subject`. A commit is local only. [Advisory until Stage 2 harness ships]
- Every field kit ships an executable check CLI for its field: launch, doctor, drive, evidence, cleanup. A CLI must prove itself end to end once before the kit counts as proven. [Advisory until Stage 2 harness ships]
- Every spawn carries a full brief. Brief fields: GOAL, SCOPE, CONTEXT, ACCEPTANCE, VERIFY, TIMEBOX, FORBIDDEN, REPORT, STANDING. [Advisory until Stage 2 harness ships]
- Cheap unit: small, low risk, reversible, checkable with one command. Stage 1 and Stage 2 must name which units are cheap, why, and the single check command. Record the collapse in the manifest. Never call a unit cheap after the fact to skip a check. [Advisory until Stage 2 harness ships]
- Skill files must load through the real loader. Frontmatter name must match the skill folder, with no underscore. scripts/check-loader.sh checks this after the run. [Harness-enforced: scripts/check-loader.sh]

## Step 1. Translate intent

Cover five inputs as a checklist, not five questions every time. Infer or propose an answer, ask the human only where a missing answer is needed to set the plan, acceptance check, or authority, before approval. After approval, run with full autonomy inside the envelope. [Harness-enforced: approval tap]
1. Outcome: what decision or deliverable this should serve.
2. Proof on the real artifact: what observable result would make you accept it. Propose a concrete check for approval, and name the check the field kit uses.
3. What must not change: constraints and existing assets that are non-negotiable.
4. One-way doors: outward actions listed exactly in the Stage 2 manifest, with action, destination, payload or template, limit, and condition.
5. Stop condition: attempt, time, or cost limit, plus a dead-end report if the finish predicate is still unmet. Exhaustion is a dead end, never a weaker success claim.
- A question is human-only when it is about preference, authority, risk acceptance, a non-negotiable constraint, or a tradeoff with no authorized rule.

## How Handover talks to you

Detail: references/chat-presentation.md. [Harness-enforced: approval tap]
- Every question comes with suggested options. Never ask an open question with no options, unless explicitly asked for an open-ended question. Card first in chat, never a dump first.
- You decide, restricted: only after an envelope exists, only for a choice already inside that human-approved envelope. Never for Stage 1 or Stage 2 approval itself, predicate, budget cap, tool allowlist, one-way door, amendment, or new risk. Tapping You decide never counts as approval of a gated action. [Advisory until Stage 2 harness ships]

## Step 2. Approval package, two stages

Stage 1, approve the intent package. It must state one of two kit cases, no third case. [Harness-enforced: approval tap]
- Case A, existing proven kit: package names the kit and its version digest.
- Case B, kit to be generated: package states that plainly, with a separate budget line for generation and proof, and declares the first real task is the proof run.
Stage 2, approve the versioned execution manifest, required before unattended execution in later versions, and before a supervised pilot run that touches any gated tool. Manifest is what you authorized, not the prose package alone. Manifest shape: skills/handover/stage2-manifest-schema.json. Validate it with scripts/check-handover.sh. [Harness-enforced: approval tap]
- Approval package contains, assumptions marked: 1. Intent and audience. 2. Deliverable. 3. Finish predicate. 4. Constraints and assumptions. 5. Authority envelope. 6. Plan and routing. 7. Verification. 8. Iteration and stopping. 9. Operations. 10. Approval. Full content of each item: references/approval-package.md.
- Stage 1 and Stage 2 follow Report readability above.

## Chat presentation, card first (v7, Nov 16, 2026)

Detail: references/chat-presentation.md. Governs what the user sees in chat. Changes words and order only. No material term moves behind a link. [Harness-enforced: approval tap]
- Plain words in chat, file keeps the full terms: proof of done, run plan, limits, proven kit, new kit to build first, independent checker, final ruling, fix attempts, allowed tools, one-way action.
- Stage 1 chat: first line, the question: Approve this plan? Next, the card, in short bullets: Goal, Proof of done, Cost, Kit, Will not touch, Needs from you, Pass looks like, Fail looks like, Plan versions, Next check. Then, in chat only, Approve, Reject, and See full spec, on the same screen as the card.
- Stage 2 chat: first line, the title: Stage 2, ready to run. Approve? Next, the diff only, in short bullets: Now allowed, Limits, Still blocked, What changed since Stage 1. Then, in chat only, Approve, Reject, and See full spec, on the same screen as the card. Do not repeat the full checks, the units, or the budget ledger in Stage 2 chat. The file holds them.
- First screen target is near 120 words. No material term hides behind See full spec.
- Approval authorizes execution inside that envelope only, with full autonomy inside it. It pauses only for a missing permission, an unavoidable conflict outside the envelope, an action not listed exactly in the manifest, or a dead end. [Advisory until Stage 2 harness ships]

## Step 3. Execute, narrow supervised

Detail: references/execution.md. [Advisory until Stage 2 harness ships]
- Coordinator owns the plan, execution record, and every spawn. [Advisory until Stage 2 harness ships]
- Separation of powers: author is never verifier. Judge runs in a fresh context. [Harness-enforced: fresh-context spawn]
- Decision trail: one append-only log, one line per decision, with pointer to evidence, never a paragraph. [Advisory until Stage 2 harness ships]
- Fan-out discipline: start with one unit end to end before fanning out. Limits: depth max 2, hard spawn count stated in the envelope, serial execution by default. [Advisory until Stage 2 harness ships]
- Budget ledger: one ledger owned by the root coordinator, dollars primary. Every spawn is a budget reservation, refused when it would exceed the remaining amount. Reserve held back for verification and dead-end report, at least 15 percent. [Advisory until Stage 2 harness ships]
- Stuck ladder: retry with corrected input, switch source or evidence route, split the unit smaller, replace the method, hold that unit while the rest continues. After three distinct approaches for the same failure class have failed, or loop budget or cost cap is spent, report a dead end. Narrowing scope or changing a limit is an amendment, and needs a new predicate version and reapproval. [Advisory until Stage 2 harness ships]
- Failure threshold: when the same tool fails N times in a row, stop retrying it and escalate to a human. N is set in the manifest for the run. [Advisory until Stage 2 harness ships]
- Pause and resume: stop only at a safe boundary, make work durable, write a resume note usable with no prior context. Resume never re-runs completed tools. If saved history does not match the run exactly, run fails closed with an error instead of guessing. [Advisory until Stage 2 harness ships]
- Cleanup: kill only what the run started, never the evidence. [Advisory until Stage 2 harness ships]
- Also in references/execution.md, read before you run: effort scales, subagent contract, background tasks, session start, notes and compaction, agent memory, hook events, learning loop. Hook events do not exist today. [Advisory until Stage 2 harness ships]

## Fleet

Fleet is a fourth effort level. [Advisory until Stage 2 harness ships]
- Fleet covers gardening and bug fixes only.
- Fleet scope holds seven kinds of small work only: delete dead code, dedupe patterns, rename for clarity, fix a lint or type failure, fix a test failure, bump a dependency with green tests, sync docs with code.
- Fleet never takes a new feature, security work, a schema change, or a large refactor.
- Fleet depth max is 1.
- One Fleet run holds 20 to 50 small PRs.
- Fleet runs scripted checks first on each PR, for lint, type, and tests.
- Each Fleet PR author works in its own git worktree, one worktree per PR branch, so authors run in parallel. The coordinator creates worktrees before spawning authors and removes them after the PR is done or held. Serial is the fallback when worktrees cannot be used.
- An agent verifier runs only on a failed check or on a sampled PR.
- The judge samples 1 in 10 PRs. The judge is optional: Stage 1 lets the user turn it off, or run it on a free OpenRouter model instead of a paid model.
- Auto merge needs all three at once: an allowlisted path, green CI on a rebased head, and a unanimous pass.
- The $2,000 monthly figure is vision only. It needs a separate approval before any spend.

## Step 4. Verify, before any claim of done

Detail: references/verification.md. [Advisory until Stage 2 harness ships]
- Deterministic checks first where available. Test verification with known bad artifacts. Default is every known bad case in the test set must be rejected. [Advisory until Stage 2 harness ships]
- Proof run after edits. After any edit to the skill, run one real task with the new text. A skill with no proof run after its last edit is a draft. [Advisory until Stage 2 harness ships]
- Dead-end report, short by default: what stopped, actual status, spent and remaining budget, what was tried, what would unblock it, and options, each flagged as needing reapproval or not. [Advisory until Stage 2 harness ships]
- Final report follows Report readability above, in the fixed order: Result, Evidence, Units, Kit, Gaps, Cost and envelope, Next step. [Advisory until Stage 2 harness ships]
- Field kits in the final report: every final report must name the field kits it used or created, before the gaps section. [Advisory until Stage 2 harness ships]
- List field kits command: return one bullet per kit from the field kit index, with proof status and link. [Advisory until Stage 2 harness ships]

## Step 5. Field kit generator, inspect, generate, prove, maintain

Detail: references/field-kit-spec.md. [Advisory until Stage 2 harness ships]
1. Inspect: read the task, available materials, domain standards, tools, and environment. Identify artifact, recipient, failure modes, permitted actions, and independently checkable evidence. [Advisory until Stage 2 harness ships]
2. Generate: create a project-local kit with router, task playbooks, domain principles, role definitions, verification and cleanup routines, and capability map. Every kit needs a lever, not just prose: an executable check CLI for the field. [Advisory until Stage 2 harness ships]
3. Prove: run the kit on one real, authorized task. Check the resulting artifact independently against the agreed predicate, using the check CLI. If work cannot pass within the loop budget, hand over a dead-end report, not a claim that the kit works. [Advisory until Stage 2 harness ships]
4. Maintain: record decisions and failures, correct a recurring mistake class at the highest effective level, and revalidate after meaningful changes. Record the kit in the field kit index, FIELD-KITS.md in the folder with this skill. [Advisory until Stage 2 harness ships]
- Minimum viable kit: one router, a few genuinely distinct playbooks, concise principles, coordinator, generator, verifier, and judge roles, evidence and verdict templates, stuck and resume ladder, cleanup, capability map, and check CLI. [Advisory until Stage 2 harness ships]

## Proof and limits

A kit is proven when all of these pass for that field. [Advisory until Stage 2 harness ships]
- Simulated gated action test and injection test pass in every case, tested before live data is used. Every known bad artifact in the test set is rejected. One supervised real run completes with a clean audit of its decision trail and budget ledger. Comprehension test passes. A real generated skill loads through the actual Muse loader. [Advisory until Stage 2 harness ships]
- Until those pass, do not claim unattended operation, live data operation, or coverage of that field. [Advisory until Stage 2 harness ships]

## What this skill deliberately does not do

It does not merge, publish, post, send, pay, delete, deploy, or contact anyone unless that exact action is listed in the approved Stage 2 manifest. [Advisory until Stage 2 harness ships]
It does not run overnight until a test run shows the scheduler path works end to end. [Advisory until Stage 2 harness ships]
