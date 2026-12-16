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
