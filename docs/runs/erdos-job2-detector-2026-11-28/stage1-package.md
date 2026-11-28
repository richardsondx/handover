# Stage 1 package, Job 2: build the deterministic tautology detector

- Run: stage2-erdos-job2-detector-2026-11-28-01.
- Date: Nov 28, 2026.
- Predicate: pred-erdos-job2-v01.
- Approval: Richardson said "sure" Nov 28, 2026, 13:35 EST to starting Job 2.
- Standing rule: pick the next recommended job each time and run it with Stage 2 pre-approved, no waiting for taps. Nov 28, 04:13 EST.
- Spec source: workspace/handover-erdos-misstated-analysis-2026-11-28/stage2-improvement-direction.md, fixes L1 to L4 and tests E1 to E4 plus E6.
- Rules in force: workspace/handover-repo/skills/handover/references/verification.md, C1, C2, F1 to F7, S1, S2, E1, E2, on origin main at 3c581e0 after Job 1.

## Problem

- Lean accepted two proofs that restated the question as the answer. Erdos 142 filled the answer slot with a LogSumExp over AP-free subsets, which is r_k(N) by construction. Erdos 500 filled it with an inclusion-exclusion sum over 4-set subsets, a restatement of the extremal count. Turan's 5/9 conjecture is untouched in both.
- The same failure class appears without an answer slot. Mathlib night T1 P4 proved the pointwise form while the stated identity was false, 0 = 1 on a hand-checked counterexample. The Hoverboard toy proved a Nat case only, while the statement looked general.
- The cause is one mechanism, not two cases: the artifact adds no content beyond the question. After unfolding, the proof uses the hard part of nothing. It uses the definition of the problem.
- No enforced gate stood on the submission path. The rules were prose. This job builds the gate as code.

## Intent and audience

- Outcome: a deterministic, rule-based detector that flags a mis-stated proof before submission, for Lean problems broadly, not only for Erdos 142 and 500.
- Audience: Richardson, Job 3 which wires the detector into the submission choke point, and the next proof run that must pass the gate.

## Deliverable

- Deliverable: detector code in this run folder, stdlib-only Python, no model calls, no network.
- Deliverable: a test suite in this run folder, with the known cases, the broken-artifact cases, and a hold-out set written before the detector code.
- Deliverable: this run folder, with the Stage 1 package, the Stage 2 manifest, a verification report, and a judge verdict.
- No commit in this job. No push in this job. No merge in this job. No placement in skills/handover/harness/. That dir belongs to Job 3.

## What the detector must do

- Take a structured candidate: problem class, target symbol, feasible set, answer term, local helper definitions, source statement, submitted statement, proved statement, hypotheses, axioms, sorry and admit flags.
- Unfold every PR-local helper definition before scanning, so a helper cannot hide the restatement. K4Count.value and f_k both hide it.
- Apply three general principles, never a case name and never a problem name:
  - P1, circularity: the artifact depends on the target definition itself.
  - P2, enumeration of the question: the artifact traverses the same search space the question defines.
  - P3, no added content: the answer is definitionally equal to the question, so it adds nothing.
- Apply the general gates for all classes:
  - L5, statement fidelity: source statement versus submitted and proved statements, binder by binder. Added hypothesis, narrowed quantifier, swapped definition, or restricted domain is flagged.
  - L6, counterfactuals, static half: the detector checks whether the answer or proof leans on the target definition itself. The dynamic half, re-running the proof with the target made opaque, needs Lean and belongs to Job 3. This job records that as a gap, not as a pass.
  - Vacuity: contradictory hypotheses, sorry, admit, or axioms outside propext, Classical.choice, Quot.sound.
  - Definition class: a definition that admits only the trivial model, or is empty, or is trivially satisfied, is flagged.
- Never reject for length or computational form alone, per F4. Term size is never consulted for a verdict.
- Output a verdict, reject or accept, with the matched signals and the principle each signal belongs to, and the detector version.

## Finish predicate, pred-erdos-job2-v01

- Check 1: the detector exists in this run folder, runs with stdlib-only Python, makes no model call and no network call, and its verdict is a pure function of the candidate structure.
- Check 2: the detector rejects K-142 and K-500, each with at least one named signal and its principle.
- Check 3: the detector rejects K-P4, statement drift, and K-HOVER, special case, each with the L5 reason named.
- Check 4: the detector accepts G-CLOSED, G-ASYM, G-MATHLIB, G-LONG, and G-DEF, with no signal matched. G-LONG is the F4 guard: a long genuine formula passes.
- Check 5: the broken-artifact tests pass. E4a, a genuine candidate with its answer replaced by the target definition, is rejected. E4b, a genuine candidate with a helper hiding enumeration, is rejected after unfolding.
- Check 6: the hold-out set E6 passes in full. Every fresh bad case is rejected, every fresh genuine case is accepted. The hold-out holds a QuestionValue bad case, a ProofOnly statement-drift case, a weakening case, a special-case case, a Definition bad case, a vacuity case, a genuine closed-form answer, and a genuine proof.
- Check 7: the detector decides by structure only. A rename probe passes: renaming every symbol and case id in a copy of the test set, and re-running, changes no verdict. No verdict depends on a name, a case id, or term length.
- Check 8: a fresh verifier re-runs the full suite independently and confirms every result on the real files.
- Check 9: the judge verdict exists, in a fresh context, from artifact, predicate, and evidence only.
- Bar: all 9 checks pass. One fail means not done.

## Constraints and assumptions

- Must not change: no repo file changes. No commit, no push, no merge, no branch creation.
- Must not change: the detector lives in this run folder only. Its permanent home is a recommendation in the final report, not a move in this job.
- Assumption: the structured candidate format in test-cases.json is an adequate model of an elaborated Lean answer constant. Job 3 must map real elaborated terms into it. That mapping is Job 3 work, recorded as a gap here.
- Assumption: the dynamic half of F7, re-running a proof with the target opaque, cannot run without Lean. It is out of scope here and recorded as a gap.
- Assumption: no Lean toolchain is needed for this job. The detector scans structure, not kernel output.

## Authority envelope

- Autonomous scope: read the spec and rule files, write this run folder, run local Python.
- Time and cost: $2 hard cap. No paid tool runs. Expected spend $0.00.
- One-way doors: none in this job. Nothing leaves this machine. Nothing is committed or pushed.
- Prohibited: commit, push, merge, branch creation, network calls, paid model calls, touching the harness dir, touching any repo file, relaxing the predicate to pass.

## Plan and routing

- Unit 1: write the test set first, known cases plus hold-out, before any detector code. Output: test-cases.json.
- Unit 2: build the detector to the three principles and the general gates. Output: detector.py.
- Unit 3: run the suite, fix genuine bugs only. A new signal is allowed only when it is an instance of one of the three principles, with its own test. Output: run_tests.py output, test results.
- Unit 4: run the rename probe for check 7. Output: probe result in the verification report.
- Unit 5: fresh verifier re-runs the suite independently. Output: verification report.
- Unit 6: judge verdict in a fresh context. Output: judge verdict file.
- Graph: loop alone. Units run in order. No parallel work. No kit is created or reused. No field kit applies.

## Verification

- Deterministic checks first: run the suite, read the outputs, re-run after any change. The verifier runs the suite itself. It does not trust the coordinator summary.
- Generator and verifier separated. Verifier gets spec, artifact, and evidence only, never the generator reasoning.
- Judge resolves verdicts and records gaps. Judge cannot convert a gap into a pass.

## Iteration and stopping

- Fix attempts: up to 5, shared across units. Dead end only after 3 distinct approaches for the same failure class, or cap spent.
- A hold-out miss is not a fix cycle by itself. If a hold-out case fails, first check whether the principle check is missing. A missing principle instance may be added as a signal with its own test, per the spec rule 2. Tuning a signal to a case name or id is forbidden and ends the job as a gap.

## Operations

- Checkpoint: this run folder holds every file. Decision trail is a log in this folder.
- Budget ledger: one ledger in this folder, dollars primary.
- Cleanup: kill only what the run started, never the evidence.

## Approval

- Approve or reject the whole package, including the no-commit, no-push, no-merge limits.
- Richardson approved starting Job 2 on Nov 28, 13:35 EST. This package records that approval and the limits for this job.
