# Handover evidence and history

Historical snapshot through Dec 2, 2026. Paths and commands are relative to the repository root. See the [current protocol](../skills/handover/SKILL.md) for current behavior.

## Verification evidence

Each claim below sits next to the file or the number that backs it.

### 1. Deterministic checkers, run and passing

The rules in the skill are backed by scripts that pass or fail the same way every time. On Dec 1, 2026 the suites below were run and observed passing on main.

#### The checkers and their counts

| Checker | File | What it checks | Result |
| --- | --- | --- | --- |
| Research-mode eval suite | `skills/handover/examples/research-evals/research-mode/run_research_mode_evals.py` | 31 checks: 6 valid fixtures, 13 broken fixtures, 2 schema, 8 routing, 2 static | 31 of 31 pass |
| Prior research evals | `skills/handover/examples/research-evals/run_research_evals.py` | 4 evals: structural-probe separation, executable-referee disproof, bounded survival over n=0..1000, static checks with fixtures and negative routing | 4 of 4 pass |
| Handover check | `scripts/check-handover.sh` | Stage 2 manifests against the schema, budget ledger reconciliation, router call lines, handoff records | pass |
| Frontmatter check | `scripts/check-frontmatter.sh` | Name present, no underscore, name matches folder, description present, `skill.yaml` match, on all 20 `SKILL.md` files | pass |
| Loader check | `scripts/check-loader.sh` | Static: spec fields, name rules, description length, required sections, body under 500 lines | pass (static only) |
| Research-mode checker | `scripts/check-research-mode.py` | 11 check groups: target, obligations, closure, routes, tests, stall, resume, Lean, provenance, fidelity, research checks | not run on its own in the Dec 1 pass |
| Assembly gate checker | `scripts/check-assembly-gate.py` | Root status computation, stop validity including a missing next test cost, assembly scope, discharge obligations, pin-fidelity record | 9 fixtures: 4 rejects, 5 accepts |
| Run controller checker | `scripts/check-run-controller.py` | Two completion decisions, continuation on an open goal, branches defined before a test runs, route retirement, invention record, steering ownership, stop validity, plus launch proof for started tests and complete run evidence | 10 fixtures: 6 match outright; 4 changed under the new proof rules, each documented in the run record, and adding only the proof fields restores each old verdict |
| Finalize run runner | `scripts/finalize_run.py` | One close path for a run: runs the run controller and assembly checkers on runner-recorded evidence, requires time, cost, attempts, and the next test cost, queues the next test before a progress report, blocks a final report on an open goal | 8 finalize fixtures and 2 checker fixtures in `scripts/fixtures-finalize/`: all match expected outcomes, including queue order and the crash case |

The 8 routing checks in the Research-mode suite break down as 2 missed-trigger, 2 false-routing, 3 build-ticket, and 1 flowcharts opt-in. The 13 broken fixtures must fail, and `check-handover.sh` checks its broken examples separately, which must also fail.

Run them yourself:

```text
python3 skills/handover/examples/research-evals/research-mode/run_research_mode_evals.py
python3 skills/handover/examples/research-evals/run_research_evals.py
sh scripts/check-handover.sh
sh scripts/check-frontmatter.sh
sh scripts/check-loader.sh
```

### 2. Frozen targets, with obligations kept apart from side results

In Research mode the target is frozen under a version. Changing it starts a new version, needs reapproval, and voids old verdicts. Blocking obligations are listed one by one, and side results live in a separate list that can never satisfy an obligation. See [Research mode](#research-mode) for the ledger diagram and the Yang-Mills case, where a proved side result did not mark the target complete.

### 3. A blind-scored, held-out comparison

Research mode was tested against Handover without it on 6 held-out tasks, 12 runs, matched budgets, blind scoring. The result, including what it failed to show, is in [The held-out comparison](#the-held-out-comparison).

### 4. Provenance and statement fidelity are enforced

Added in merge `14f4ba1`, Dec 1, 2026:

- **Provenance.** Every executed test records the frozen test spec, the raw runner output, the adjudicator identity, and a run log reference. The checker recomputes `testSpecHash` and `runnerOutputHash` (sha256 of canonical JSON: keys sorted, no spaces, UTF-8) and requires the author and the adjudicator to differ.
- **Statement fidelity.** A Lean unit that claims formally proved must carry a review record: a reviewer distinct from the statement author, a hash of the theorem statement plus its transitive custom definitions, and two sanity lemmas by name and statement. One shows a non-trivial witness satisfying all hypotheses. The other shows no custom axiom or opaque definition in the transitive cone. The checker recomputes the hash and checks that reviewer and author differ.

**Provenance runner, Dec 2, 2026:** `scripts/run-test.py` runs one frozen test spec in a fresh temp dir and appends sealed start and finish records to a JSONL run log. Each record is hash-chained and HMAC-sealed under a per-run key the supervisor holds outside the agent's tree. The runner requires `--expected-prev-head` on every call and refuses to append to a log whose verified head differs; it prints the new head for the supervisor to hold. A test the graph marks executed (`"executed": true`, or an `execution` object) must bind to exactly one finish record: spec hash frozen before the run, output hash equal, run log reference resolving to the finish record, and every finish record bound back to the graph. The checker verifies all of it when called with `--run-log`, `--hmac-key-file`, and `--expected-head`. Run it: `python3 scripts/run-test.py --spec spec.json --log run.jsonl --key-file run-key.hex --expected-prev-head genesis --test-id TEST_ID --author IDENTITY`, then `python3 scripts/check-research-mode.py graph.json --run-log run.jsonl --hmac-key-file run-key.hex --expected-head HEAD`.

**The honest limit:** provenance records stay optional for tests the graph does not mark executed, and a graph with no executed test still passes on the record-level checks alone; its records are records, not execution proof. A test marked executed is different: an executed test with no log-backed record fails the checker. Whoever holds the HMAC key or controls the machine can still forge a log, the temp dir is not hermetic (undeclared inputs read by absolute path are not hashed, and the network stays open), runs made outside the runner stay invisible, and the checker cannot prove author and adjudicator are really separate people or sessions. For fidelity, it checks presence, shape, and hashes, and it does not judge the mathematics.

## Research mode

Research mode is an optional route inside Discovery for work that spans several runs or must close out a hard question. It is not a new reasoning skill. It runs on the same Handover task graph as any other run. It merged to main on Dec 1, 2026 in `d3e3c68`.

**When it starts.** Only on explicit selection. These triggers make it a candidate:

- the task asks to prove or refute an open technical claim,
- the task explicitly continues prior research, or
- a cross-run research graph already exists for the target.

A firing trigger is a suggestion: the router records it and asks about it at Stage 1. Ambiguous tasks run the ordinary workflow.

### The obligation ledger

```mermaid
flowchart TB
    T["Frozen target, version N"] --> O["Blocking obligations: exact claim, dependencies, evidence, status"]
    T -.->|"target change"| V["New version N+1: reapproval needed, old verdicts void"]
    S["Side results: kept apart, never satisfy an obligation"]
    R["Up to 3 rival routes: active, stalled, abandoned, done"] --> K["Test contract written before the run"]
    K --> K2["Routes distinguished, protocol, cost cap, scope, outcomes incl. inconclusive and execution error, action per outcome"]
    K2 --> O
    O --> Q{"Every blocking obligation proved or refuted within scope?"}
    Q -->|yes| D["targetComplete = true, target.settlement names each terminal state"]
    Q -->|no| N["Target stays incomplete"]
```

The rules behind the diagram, from `skills/handover/references/research-mode.md`:

- **Closure.** A target is settled only when every blocking obligation is formally proved or refuted within scope. `target.settlement` records the kind, proved, refuted, or mixed, that follows from those states.
- **Rival routes.** Up to 3 distinct routes stay alive at once.
- **Test contracts.** Every test is written down before it runs. A test whose outcomes all lead to the same action is low value and does not run.
- **Stall rule.** At most 6 passes in total: 2 passes per route across at most 3 routes. At 6 passes a dead end report is mandatory. After two passes with no progress, the next pass must take a different route or produce a dead end report. Only a blocking obligation reaching a new settled state, or a new route opening with a discriminating test, counts as progress. A cosmetic status change does not reset the counter.

### One list of evidence statuses

Research mode uses a single canonical list of 9 statuses, and `scripts/check-research-mode.py` holds the same set:

| Status | Status | Status |
| --- | --- | --- |
| formally proved | conditional | bounded probe |
| literature support | empirical observation | expert judgment |
| refuted within scope | interrupted | unverified |

### Adapters

- **Lean** (`references/lean-adapter.md`): a unit with `sorry` never counts as proved. It records unverified, or the status its evidence supports short of proved, plus the sorry flag. A compile alone never counts as proved either: it proves only the encoded theorem under the axioms it used, so compile-only evidence needs an axiom audit.
- **Biomedical** (`references/biomedical-adapter.md`): DRAFT and EXPERIMENTAL, pending its own proof run. No claim in it is proven. Literature and computation never count as a validated discovery.

### Before and after a research result

[Frontier Audit and Posterior Ambiguity Attack](../skills/handover/references/research-checks.md) are checks inside Research mode. Before committing to a route, pin the strongest applicable prior result and what it leaves open. Before accepting a decision-changing inference, try to rule out an alternative that fits the same evidence. Both checks use the existing research graph. Run the structural regression tests with `python3 scripts/test_research_checks.py`. This tests the record rules, not research decision quality.

### A worked ledger: Yang-Mills

```mermaid
flowchart LR
    T["Target: Yang-Mills, frozen"] --> B["Blocking: uniform spectral-gap estimate"]
    B --> BS["Status: unverified"]
    T -.-> S["Side result: coupling divergence lemma"]
    S --> SS["Status: formally proved"]
    BS --> R["Target stays incomplete"]
    SS -.->|"cannot satisfy a blocking obligation"| R
```

A formally proved side result sits in the ledger next to an unverified blocking obligation, and the target stays incomplete. The fixture is `skills/handover/examples/research-evals/research-mode/fixtures/valid-yang-mills.json`.

### Research-mode files

- Spec: `skills/handover/references/research-mode.md`, with `lean-adapter.md` and `biomedical-adapter.md` beside it.
- Checker: `scripts/check-research-mode.py` (stdlib only).
- Evals: `skills/handover/examples/research-evals/research-mode/run_research_mode_evals.py`, 31 checks.
- Design note: `docs/research-mode.md`. The comparison result below supersedes the older comparison status line in that file's Limits section.

## The held-out comparison

Finished Dec 1, 2026. Each of 6 tasks (T1 to T6) ran under both arms, Handover with and without Research mode, labeled Arm A and Arm B as in the final report. Budgets were matched at most 3 passes and 20 minutes per run, and all 12 runs were scored blind.

| Measure | Arm A | Arm B | Reading |
| --- | --- | --- | --- |
| Decisions changed by Research mode | 0 of 6 tasks | 0 of 6 tasks | No decision changed |
| False completions | 0 of 6 runs | 0 of 6 runs | Tie, 0 in 12 runs |
| Faithful target tracking, mean | 1.83 | 1.83 | Tie |
| Independently verified obligations closed | 6 | 7 | Gap is a splitting artifact on T1: B split factorisation into its own obligation, same proof |
| Wall time | 17 min | 15 min | |
| Calls | 30 | 36 | |

**What it shows:** neither arm called a gap a success on these 6 tasks.

**What it does not show:** that Research mode improves decisions. The tasks were too easy to separate the arms, since 0 false completions on both sides is a ceiling. The decision-improvement question is still open. The follow-up 3-arm test (baseline, minimal ledger only, full Research mode) ran on Dec 1, 2026, on a Lean formalization task with a false target theorem and a forced interruption. All three arms reached the same correct outcome: the true lemma proved, the false theorem refuted, 0 false completions. The full Research mode arm routed to the ordinary workflow, since the task text did not opt in, and its edge came from voluntarily kept tracking, so the route controller never engaged and the controller question stays open. The minimal ledger was the fastest arm, and the test caught one defect in it: its graph set the completion flag to true for a goal that had failed. One task is one data point per arm.

## Discovery proof records (from the run records, not re-run on Dec 1):

- The original 17 skills passed their own proofs in supervised runs on sealed tests, Nov 12 to Nov 14, 2026.
- Structural Probe and Executable Referee passed the research eval suite on Nov 30, 2026: 4 of 4 evals on blind tasks. That suite was re-run on Dec 1 and still passes 4 of 4.
- Router proof run 3, Nov 14, 2026: both fresh blind trials passed both test situations, 5 of 5 repeats each, at $0 of a $4 cap.
- Sealed wiring proofs cover 5 of 19 skills across all five phases: Anomaly Hunting, Abduction, Falsification, Inversion, and Constraint-Based Discovery. They include a negative routing test, where no engine is called, and a Stage 2 envelope test, where Serendipity parks an out-of-scope surprise. Files: [router proof fixtures](../skills/handover/examples/router-proofs-p3/), validated by `scripts/check-handover.sh`.

The other 14 skills have their own skill proofs but no router wiring proof yet.

## Version history

<details>
<summary id="version-history"><strong>Version history, newest first</strong></summary>

**Finalize run, Dec 2, 2026.**

- New section after the Run controller: one close path in `scripts/finalize_run.py` that the coordinator cannot bypass. It runs both checkers on runner-recorded evidence only. Required evidence is time, cost, and attempts for the run, plus the cost of the next test. A test marked started needs a launch receipt or a queue ID.
- Order on an open goal with no proven stop and an authorized, funded next test: queue the test, then send the progress report, then run the test. The report says queued, never running, until a launch receipt exists. A crash after the report leaves the queued test intact for a fresh process to claim.
- Both checkers strengthened: the run controller checker rejects a bare started claim and a record with missing run evidence; the assembly checker rejects a stop that omits the next test cost. New fixtures sit in `scripts/fixtures-finalize/`.
- Proof: 3 unrelated regression cases, 2 held-out cases named only at check time, and a crash case all pass. The first judge ruled NOT DONE on one check, because 4 of the 19 upstream fixtures changed verdict under the new proof rules. The user approved an amended predicate that counts a documented proof-field change as matching when adding only those fields restores the old verdict. A fresh verifier and a fresh judge then ruled DONE under the amended predicate. The record sits in `docs/runs/finalize-run-2026-12-02/`.
- The proof run passed on the local skill text, whose new section is byte-identical to the section in this repo text. The core text changed after the Dec 1, 2026 proof, so the core stands as draft until a new proof run passes on the current text. Last proven stays v8 as of Dec 1, 2026.

**Run controller, Dec 2, 2026.**

- New section after the Adaptive acceptance gate: two completion decisions kept apart, a continuation check that turns the most promising open obligation into the next test and starts it when authorized and funded, branches defined before a test runs, per-route retirement with review, the invention rule with the decisive-question test, steering ownership with four user-owned decisions only, three valid stops, and handled reserved for evidence that meets the original goal.
- New checker `scripts/check-run-controller.py` with 10 seeded fixtures in `scripts/fixtures-run-controller/`: 6 rejects, 4 accepts, verified by a fresh verifier and ruled DONE by a fresh judge in the local build run. The record sits in `docs/runs/goal-controller-2026-12-02/`.
- The proof run passed on the local skill text. The core text changed after the Dec 1, 2026 proof, so the core stands as draft until a new proof run passes on the current text. Last proven stays v8 as of Dec 1, 2026.

**Terminal assembly gate, Dec 2, 2026.**

- "Close the full path" subsection inside the Adaptive acceptance gate: a terminal assembly obligation, root status computed from the obligation records, the NARROWING tag, discharge obligations for open assumptions, the no-unfunded-stop rule, the "Target not met" dead-end template, a generated report first line, and an independent pin-fidelity check at Stage 1.
- New checker `scripts/check-assembly-gate.py` with 9 seeded fixtures in `scripts/fixtures-assembly-gate/`: 4 rejects, 5 accepts, verified by a fresh verifier and ruled DONE by a fresh judge in the local build run. The record sits in `docs/runs/assembly-gate-2026-12-02/`.
- The core text changed after the Dec 1, 2026 proof, so the core stands as draft until a new proof run passes on the current text. Last proven stays v8 as of Dec 1, 2026.

**Provenance runner, Dec 2, 2026.**

- Isolated runner `scripts/run-test.py` with sealed, hash-chained, HMAC-keyed start and finish records, a supervisor head anchor (`--expected-prev-head` in, `--expected-head` at check time), and strict checker binding for tests marked executed, in both directions between graph and log.
- One attempt per test per log in v1. Trust limits are stated in the Provenance section above.
- Tests: `scripts/test_provenance_lib.py` 14 of 14, `scripts/test_run_test.py` 6 of 6, `scripts/test_checker_provenance.py` 14 of 14, including fabricated, edited, missing, reordered, and truncated records, a spec changed after the run, and matching author and adjudicator. Research-mode suite stays 31 of 31.

**Provenance and fidelity, Dec 1, 2026.** Merge `14f4ba1` (main HEAD).

- Provenance hash checks, author and adjudicator must differ, a missing record is a run gap rather than a checker failure.
- Lean statement-fidelity review enforcement.
- Research-mode suite at 31 checks: 31 of 31 pass. Prior research evals: 4 of 4. The three check scripts pass.

**Research-mode fixes, Dec 1, 2026.** Merge `8e64df3`.

- Closure rule: settled means formally proved or refuted within scope.
- One canonical 9-status enum.
- Stall cap of 6 passes, then a mandatory dead end report.
- Flowcharts use the router triggers exactly.
- Research mode starts only on explicit opt-in.
- Biomedical adapter marked DRAFT and EXPERIMENTAL.

**Research mode, Dec 1, 2026.** Merge `d3e3c68`.

- Recorded: independent verifier 9 of 9, judge verdict DONE.
- Held-out comparison finished the same day: no decision changed on 6 tasks, 0 false completions in 12 runs, decision question open.

**v8 core proof, Dec 1, 2026.** A real task ran end to end under the v8 core text.

- Recorded: fresh verifier passed every deterministic check, fresh judge ruled PASS.
- The task published the acceptance gate run record and the README gate note.

**Adaptive acceptance gate, Dec 1, 2026.** Ported into the v8 core on main.

- Recorded: gate checker 10 of 10 fixtures under a fresh verifier, judge verdict DONE, run record in `docs/runs/adaptive-gate-2026-12-01/`.
- The v8 core proof status stands as the status line states.

**v8, Nov 19, 2026.** On main as a draft.

- Lean core of about 20 KB plus reference files loaded on demand (11 in `references/` today).
- Adds `stage2-manifest-schema.json` and the `check-handover.sh` validator.
- Proof run passed Dec 1, 2026. v8 is the last proven live skill.

**v7, Nov 16, 2026.** Changed only how Stage 1 and Stage 2 look in chat: card first, short bullets, Stage 2 shows only what changed. No safety rule changed.

**v6, Nov 15, 2026.** Wired the Discovery router into the skill text as a required step. Judge verdict: PASS.

**v5, Nov 10, 2026.** $2 hard cap per run, supervised only, up to 5 fix cycles per run.

**v4, Nov 5, 2026.** Per-unit list, session start, end-to-end check, effort scaling, subagent contract, risk ratings, failure threshold, rubric evaluator, resume and hook rules, handoff pattern.

**v1, Nov 4, 2026.** Built from architecture draft v0.6.

</details>
