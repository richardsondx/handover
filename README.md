# Handover

<p align="center">
  <img src="docs/images/handover-hero.png" alt="Handover banner" width="800">
</p>

Handover is a skill for AI coding agents. You give it a rough prompt and it builds a full plan and an orchestration for the work. It asks only the early questions that shape the plan, each with options and tradeoffs. Then it stops at two approval gates: a Stage 1 intent package and a Stage 2 execution manifest.

After you approve both, it runs with autonomy inside the approved envelope. A separate verifier checks the result, and a separate judge rules on it in a fresh context. The author is never the verifier, and the verifier is never the judge. A gap is recorded as a gap. A partial result is never called a success.

It works in Muse, Codex, and Claude Code.

| Where are you starting? | Try |
| --- | --- |
| “We can reproduce the failure, but we can’t explain it.” | [**Handover Discovery**](#discovery-skills) · Rank possible causes and design a test that can rule one out. |
| “We have 30 small fixes waiting for review.” | [**Handover Fleet**](#fleet) · Split maintenance into parallel PRs and decide which ones can merge. |

[![Handover v8 draft](https://img.shields.io/badge/Core-v8%20draft-yellow)](skills/handover/SKILL.md)
[![Last proven: v8](https://img.shields.io/badge/Last%20proven-v8-blue)](#version-history)
[![Discovery: 19 skills](https://img.shields.io/badge/Discovery-19%20skills-orange)](#discovery-skills)
[![Fleet pilot: 5 PRs](https://img.shields.io/badge/Fleet-5%20PR%20pilot-6253ce)](#fleet)
[![Research-mode evals: 31 of 31](https://img.shields.io/badge/Research%20mode%20evals-31%20of%2031-green)](#the-checkers-and-their-counts)
[![Status: Supervised only](https://img.shields.io/badge/Status-Supervised%20only-yellow)](docs/verification-gap.md)

**Status in one line:** the v8 core is proven. Its proof run passed on Dec 1, 2026, and the record sits in `docs/runs/v8-core-proof-2026-12-01/`. All runs are supervised. There is no LICENSE file in this repo. The adaptive acceptance gate, added Dec 1, 2026, passed its own proof run the same day. Its checker rejects 8 seeded false-progress records and accepts 2 valid ones, under independent verification. The terminal assembly gate, added Dec 2, 2026 inside the acceptance gate, computes run status from the pinned obligations and blocks unfunded stops; its checker and 9 seeded fixtures sit in `scripts/`. The run controller, added Dec 2, 2026 after the acceptance gate, keeps the two completion decisions apart, turns an open goal into its next test and starts it, and reserves handled for evidence that meets the original goal; its checker and 10 seeded fixtures sit in `scripts/`, and its proof run passed the same day under independent verification and a fresh judge. The finalize run path, added Dec 2, 2026 after the run controller, makes scripts/finalize_run.py the only path that closes a run: it runs both checkers on runner-recorded evidence, queues the next test before any progress report goes out, and blocks a final report while the goal stays open; its proof run passed the same day under independent verification and a fresh judge, under an amended predicate recorded in its run folder. The core text changed after the Dec 1 proof, so the core stands as draft again until a new proof run passes on the current text.

Guides: [Visual guide](https://handover.nshipyard.com/guide) · [Field kit and graph](https://handover.nshipyard.com/field-kit) (source pages live in `website/public/`)

[Campaign review](skills/handover/references/campaign.md) adds version 2 research graphs, replay across batches and dependency review for Forge campaigns.

## Contents

- [The short version](#the-short-version)
- [Quick start](#quick-start)
- [How a run works](#how-a-run-works)
- [What makes it different, with the evidence](#what-makes-it-different-with-the-evidence)
- [Research mode](#research-mode)
- [The held-out comparison](#the-held-out-comparison)
- [Discovery skills](#discovery-skills)
- [Fleet](#fleet)
- [Field kits](#field-kits)
- [Honest limits](#honest-limits)
- [Reference](#reference)
- [Contributing, security, license](#contributing-security-license)

## The short version

| You do | Handover does |
| --- | --- |
| Write one rough prompt | Turns it into a plan, a finish check, and a list of units of work |
| Answer a few early questions | Offers options and tradeoffs for each one, so you pick instead of draft |
| Approve Stage 1, then Stage 2 | Writes down the envelope: tools, targets, limits, budget, kit versions |
| Wait | Runs inside the envelope, with up to 5 fix cycles |
| Read the result | Hands you evidence checked by a verifier and ruled on by a judge, or a dead end report |

Handover itself charges nothing. Each run states a cost cap in the manifest before work starts, usually $2, and at least 15 percent of that cap is held back for the verifier and the judge.

## Quick start

Three steps. The first run needs only a copy and a paste.

### 1. Install the skill

| Agent | Install step | Then |
| --- | --- | --- |
| Muse | Copy `skills/handover/` into your Muse custom skills folder, keeping the folder name `handover` | Paste the setup prompt below in a Muse chat |
| Codex | Copy `skills/handover/` into your Codex skills folder, keeping the folder name `handover`, with `SKILL.md` at its root | Invoke it as `$handover`, then paste the setup prompt |
| Claude Code | Copy `skills/handover/` into your Claude Code skills folder, keeping the folder name `handover`, with `SKILL.md` at its root | Invoke it as `/handover`, then paste the setup prompt |

Keep the folder name `handover`: `scripts/check-frontmatter.sh` requires the skill name to match its folder. The 19 Discovery skills install the same way, one folder per skill under `skills/`.

### 2. First run: paste the setup prompt

Replace the bracketed line with your own rough prompt.

```text
Use the Handover skill in skills/handover/SKILL.md.

My rough prompt is: [paste your prompt here]

Translate it into a Stage 1 approval package, ask me only the early questions needed to set the plan, with options and tradeoffs, and do not run anything beyond translation until I approve or reject the package. After approval, run with full autonomy inside the approved envelope and do not ask questions during the run, except for an action that is not in the approved envelope.
```

### 3. The two approval gates

You approve twice, in order. Since v7 (Nov 16, 2026), both gates show a card first, in short bullets.

**Stage 1: the intent package.** This is the plan in plain terms: the goal, the check that proves it is done, the cost cap, and the kit. Stage 1 must say whether it reuses an existing proven kit (Case A, named by version digest) or generates a new one (Case B, with its own proof budget).

**Stage 2: the execution manifest.** This is the envelope the run may not leave: tools and targets allowed, a risk rating per tool, the finish check, the limits, the budget, and the kit versions. The Stage 2 card shows only what changed since Stage 1. The manifest is validated against `skills/handover/stage2-manifest-schema.json`.

Reject either gate and nothing runs beyond translation. After both approvals, Handover comes back to you only for an action that is not in the envelope or for a dead end.

## How a run works

```mermaid
flowchart LR
    A[Rough prompt] --> B[Translate intent and ask with options]
    B --> C{Stage 1: intent package}
    C -->|reject| X[Nothing runs]
    C -->|approve| D{Stage 2: execution manifest}
    D -->|reject| X
    D -->|approve| E[Execute units inside the envelope]
    E --> F[Verifier: separate from the author]
    F -->|fail| G[Fix cycle, up to 5 per run]
    G --> E
    F -->|checked| H[Judge: fresh context]
    H --> I[Brief with evidence]
    H --> J[Dead end report]
```

1. **Translate.** The coordinator works out the goal, the finish check, and the stop conditions from your rough prompt.
2. **Ask with options.** Only the questions that change the plan, each with options and tradeoffs.
3. **Approve twice.** Stage 1 fixes intent. Stage 2 fixes the envelope. A fix that would change the envelope needs a new approval.
4. **Execute.** Units run inside the envelope. Each unit has its own fix loop, and the run allows up to 5 fix cycles in total.
5. **Verify.** A verifier that did not write the work checks it against the spec.
6. **Judge.** A judge in a fresh context rules on the verifier's evidence.
7. **Report.** You get the result with its evidence, or a dead end report.

### When a unit gets stuck

```mermaid
flowchart TB
    A[Unit fails a check] --> B[Classify the failure]
    B --> C[Try a distinct approach]
    C --> D{Pass?}
    D -->|yes| E[Unit done]
    D -->|no, same failure class| F{3 distinct approaches failed?}
    F -->|no| C
    F -->|yes| G[Dead end report]
```

A failure becomes a dead end only after 3 distinct approaches fail on the same failure class. The dead end report says what stopped, what was tried, and what would unblock it. The finish check is never loosened to turn a dead end into a pass.

## What makes it different, with the evidence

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

[Frontier Audit and Posterior Ambiguity Attack](skills/handover/references/research-checks.md) are checks inside Research mode. Before committing to a route, pin the strongest applicable prior result and what it leaves open. Before accepting a decision-changing inference, try to rule out an alternative that fits the same evidence. Both checks use the existing research graph. Run the structural regression tests with `python3 scripts/test_research_checks.py`. This tests the record rules, not research decision quality.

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

## Discovery skills

![Handover Discovery — Follow the anomaly. Find the test.](docs/images/discovery-route.svg)

[**Discovery**](skills/discovery/SKILL.md) is the router. Give it a question and it picks from **18 reasoning skills** based on what you need to do next. You can also use any skill on its own.

> Use Discovery to investigate why checkout sometimes charges twice after a timeout. Rank the explanations and give me the smallest local test that separates them. Use a fake payment provider. Leave production untouched.

**How the Core 4 would tackle it**

| Skill | What it hands to the next step |
| --- | --- |
| First Principles | One order should produce at most one charge, even when the client retries. |
| Anomaly Hunting | Look for a first charge that succeeded even though the client saw a timeout. |
| Abduction | Perhaps the retry generates a new payment key. Or the provider ignores a repeated key. |
| Falsification | Simulate a lost response after a successful charge. If the retry sends the same key, rule out key regeneration for that run. |

The last step gives you a decision you can make from the trace. If the key stays the same, check how the provider handles duplicates before changing the retry code.

### Pick a skill by question

| Question | Skills | What you get |
| --- | --- | --- |
| What’s surprising here? | [Anomaly hunting](skills/anomaly-hunting/SKILL.md) · [Induction](skills/induction/SKILL.md) · [Serendipity](skills/serendipity/SKILL.md) | A ranked mismatch, a tentative pattern, or a lead worth following. |
| What could explain it? | [Abduction](skills/abduction/SKILL.md) · [Analysis synthesis](skills/analysis-synthesis/SKILL.md) · [Counterfactual](skills/counterfactual/SKILL.md) | Competing causes and predictions for what changes if you remove one factor. |
| What has to be true? | [First principles questions](skills/first-principles-questions/SKILL.md) · [Deduction](skills/deduction/SKILL.md) · [Consilience](skills/consilience/SKILL.md) | Explicit assumptions, their consequences, and where independent evidence disagrees. |
| What would break the claim? | [Falsification](skills/falsification/SKILL.md) · [Thought experiments](skills/thought-experiments/SKILL.md) · [Executable referee](skills/executable-referee/SKILL.md) | A failure condition, a revealing edge case, or a check you can run. |
| How do we get unstuck? | [Inversion](skills/inversion/SKILL.md) · [Analogy transfer](skills/analogy-transfer/SKILL.md) · [Structural probe](skills/structural-probe/SKILL.md) | A way to prevent failure or a borrowed test that distinguishes two lookalike cases. |
| Which design should we try? | [Possibility space](skills/possibility-space/SKILL.md) · [Constraint discovery](skills/constraint-discovery/SKILL.md) · [Evolutionary search](skills/evolutionary-search/SKILL.md) | A shortlist of feasible designs and a small change to test next. |

Discovery works in four phases. **Research** separates knowns from unknowns. **Proof** challenges a claim. **Stuck** changes the approach. **Search** compares candidates. For questions that span runs, [Research mode](#research-mode) tracks the evidence and open obligations.

Inside Handover, the coordinator records why it called each skill and what the skill handed back. The [routing rules](skills/handover/router/router-rules-v02.md) also cover when to skip a call or park a surprise outside the approved scope.

<details>
<summary>Evidence and limits · 5 of 19 skills tested end to end through the router</summary>

**Recorded proofs** (from the run records, not re-run on Dec 1):

- The original 17 skills passed their own proofs in supervised runs on sealed tests, Nov 12 to Nov 14, 2026.
- Structural Probe and Executable Referee passed the research eval suite on Nov 30, 2026: 4 of 4 evals on blind tasks. That suite was re-run on Dec 1 and still passes 4 of 4.
- Router proof run 3, Nov 14, 2026: both fresh blind trials passed both test situations, 5 of 5 repeats each, at $0 of a $4 cap.
- Sealed wiring proofs cover 5 of 19 skills across all five phases: Anomaly Hunting, Abduction, Falsification, Inversion, and Constraint-Based Discovery. They include a negative routing test, where no engine is called, and a Stage 2 envelope test, where Serendipity parks an out-of-scope surprise. Files: [router proof fixtures](skills/handover/examples/router-proofs-p3/), validated by `scripts/check-handover.sh`.

The other 14 skills have their own skill proofs but no router wiring proof yet.

</details>

## Fleet

![Handover Fleet — One backlog. Parallel pull requests.](docs/images/fleet-route.svg)

**Fleet is Handover’s effort level for routine maintenance.** Give it independent fixes that can land separately. Each gets its own author, branch, and checks. A failing test can hold one PR while the rest move through review.

> Plan a five-PR Fleet pilot. Pick two stale docs examples, two lint failures, and one unused helper. Show me the files and checks for each PR before starting. Keep merging manual.

### What belongs in a batch?

| Include | Set aside for a separate run |
| --- | --- |
| Remove dead code, deduplicate patterns, clarify names | Large refactors or new features |
| Fix lint, type, or test failures | Security work or schema changes |
| Sync docs with code or bump a dependency with passing tests | Changes that need several PRs to land together |

### From pilot to merge

1. **Split the work.** Start with **5 PRs** for a pilot. A standard batch covers **20–50**. The coordinator gives each author a separate Git worktree. Authors work in parallel and cannot spawn more agents. If worktrees are unavailable, the batch runs serially.
2. **Check every PR.** Run lint, type checks, and tests first. A verifier examines failures and sampled PRs. At Stage 1 you can enable a judge to sample **1 in 10** PRs or turn judging off.
3. **Decide per PR.** If auto-merge is authorized, the changed paths must be allowlisted, CI must pass on the rebased branch, and every required reviewer must agree. Otherwise hold the PR for review.

**Supervised pilot · draft kit.** On Nov 20, 2026, five PRs in Handover passed 15 of 15 scripted checks. The judge passed all five evaluation criteria. A second proof run is still pending.

The [Fleet rules](skills/handover/SKILL.md#fleet) are advisory. The [worktree helper](scripts/fleet-worktree.sh) creates a temporary checkout, runs this repository’s three checks, and cleans up. Batch coordination and merge decisions remain with the supervised workflow.

## Field kits

A field kit is what Handover reuses or generates for one field: a router, task playbooks, domain principles, role definitions, verification and cleanup routines, and a capability map.

- **Case A:** reuse an existing proven kit, named by its version digest.
- **Case B:** generate a new kit, with its own separate proof budget.

A generated kit is a draft. It counts as proven only after one real task passes, checked by a fresh verifier and ruled on by a judge.

The index is `skills/handover/FIELD-KITS.md`. It lists 2 kits today, both draft:

| Kit | Status | Path |
| --- | --- | --- |
| Fleet gardening and bug fix kit | draft | `workspace/handover/handover-fleet-effort-2026-11-20/kit/` |
| Lean math formalization kit | draft | `workspace/handover/handover-anti-vacuity-2026-11-27/kit/` |

The two "Example entries" in that index show the format only and are not coverage claims. The full kit spec is `skills/handover/references/field-kit-spec.md`.

## Honest limits

- **The comparison did not prove Research mode helps decisions.** It changed no decision on 6 tasks, and the tasks hit a ceiling at 0 false completions. The question is open.
- **v8 is proven.** The core in `skills/handover/SKILL.md` is version 8, Nov 19, 2026. Its proof run passed on Dec 1, 2026, under a fresh verifier and a fresh judge. The record sits in `docs/runs/v8-core-proof-2026-12-01/`.
- **The acceptance gate is proven for its seeded fixtures.** That proof covers the gate section and its checker. It does not by itself prove the v8 core or that Handover reasons better in general.
- **Supervised only.** Handover is not ready for unattended runs, live data work, three-level fan-out (agents spawning agents that spawn agents), or changing its own rules automatically.
- **No real Muse loader load.** `scripts/check-loader.sh` passes on all 20 skills, but its own header says it does not prove a real load. No skill has loaded through the actual Muse loader, because no Muse loader command existed where the proofs ran.
- **Biomedical adapter is draft and experimental.** No claim in it is proven.
- **Provenance binds only executed claims.** A graph with no test marked executed passes on record-level checks; a test marked executed with no sealed, log-backed record fails the checker. Runs made outside `scripts/run-test.py` stay invisible to it.
- **Router wiring covers 5 of 19 skills.** All Discovery proofs are sealed tests, not live use.
- **Field kits.** Both indexed kits are draft.
- **No license.** There is no LICENSE file in the repo.

`docs/verification-gap.md` (Nov 4, 2026) lists 8 open gaps: harness gates, structural diff and closed bundle, budget ledger, resume and duplicate runs, verification coverage and judge independence, skill loading, approval surfaces and comprehension, and reviewer evidence itself. Before any claim of real use, these proof tests still need to pass:

- simulated gated-action and injection tests pass in every case,
- every known bad result in the test set is rejected,
- one supervised real run finishes with a clean decision trail and budget audit,
- a comprehension test passes,
- a real generated skill loads through the actual Muse loader.

## Reference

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

<details>
<summary><strong>Repository contents</strong></summary>

**Root:** `README.md`, `CONTRIBUTING.md`, `SECURITY.md`. No `LICENSE`.

**The skill** (`skills/handover/`)

- `SKILL.md`: the v8 core, about 20 KB, draft.
- `references/` (11 files): `approval-package.md`, `biomedical-adapter.md`, `brief-template.md`, `chat-presentation.md`, `execution.md`, `field-kit-spec.md`, `hard-rules.md`, `lean-adapter.md`, `readability.md`, `research-mode.md`, `verification.md`.
- `handover-schema.json`, `stage2-manifest-schema.json`, `units-template.json`, `skill.yaml`, `FIELD-KITS.md`.
- `router/`: `router-registry.md`, `router-rules-v02.md`, `router-rules.md`.
- `detector/`: `detector.py`, `run_tests.py`, `test-cases.json`, `README.md`.
- `harness/`: `check-harness.py`, `test-manifest.json`, `README.md`, `tests/`.
- `submitter/`: `submitter.py`, `f7.py`, `lean_map.py`, `pr_client.py`, `run_tests.py`, `run_tests_job4.py`, `README.md`, `bundles/`, `lean/`, `tests/`.
- `examples/`: `research-evals/` (including the 31-check Research-mode suite), `router-proofs-p3/`, `handoffs/`, `broken-router-call-lines.md`, `broken-stage2-manifest.json`, `router-call-lines-router-wire-2026-11-15.md`, `stage2-manifest-router-wire-2026-11-15.json`, `README.md`.

**Discovery skills:** 19 folders under `skills/`, each with a `SKILL.md`.

**Scripts** (`scripts/`, 5 files): `check-frontmatter.sh`, `check-loader.sh`, `check-handover.sh`, `check-research-mode.py`, `fleet-worktree.sh`.

**Docs** (`docs/`)

- `research-mode.md`: design note and flow diagram.
- `verification-gap.md`: the 8 open gaps and the tests that would close them.
- `browser-study-reconciliation.md`: corrections against outside sources.
- `field-kit-and-graph-diagram.html`: interactive diagram of the field kit and task graph.
- `images/` (12 files): hero, logo, icon, Discovery and Fleet diagrams, and Muse, Codex, and Claude Code screenshots.
- `runs/`: `erdos-job2-detector-2026-11-28`, `erdos-job3-chokepoint-2026-11-28`, `erdos-job4-no-degraded-2026-11-28`.

**Website** (`website/`): `Dockerfile`, `nginx.conf`, `netlify-source-manifest.json`, and `public/` (`index.html`, `guide.html`, `field-kit.html`, `script.js`, `styles.css`, `assets/`).

</details>

<details>
<summary><strong>FAQ</strong></summary>

**What does it cost?**
Handover charges nothing. Each run states a cost cap in the manifest before work starts, usually $2. At least 15 percent of the cap is held back for the verifier and the judge.

**Will it ask me questions during the run?**
Only for an action outside the approved envelope or for a dead end. Every other question is asked before Stage 1 is approved.

**What happens when it gets stuck?**
It classifies the failure and tries a distinct approach. After 3 distinct approaches fail on the same failure class, you get a dead end report: what stopped, what was tried, and what would unblock it.

**Can it run unattended or overnight?**
No. All runs are supervised. Restart, duplicate-run detection, and failure reporting still lack passing proof tests; see `docs/verification-gap.md`.

**Does Research mode turn on by itself?**
No. A trigger only makes it a candidate that the router raises at Stage 1. You select it explicitly.

**Does a compiling Lean proof count as proved?**
No. Compile-only evidence needs an axiom audit, a unit with `sorry` never counts as proved, and a formally proved claim needs a statement-fidelity record.

**Does Handover reuse a kit instead of building a new one?**
Stage 1 must declare Case A (reuse a proven kit by version digest) or Case B (generate one with its own proof budget). Both kits in the index today are draft.

**Which version should I trust?**
v7 is the last proven skill. The repo ships v8 as a draft while its proof run is open.

</details>

## Contributing, security, license

- **Contributing:** see [CONTRIBUTING.md](CONTRIBUTING.md) for how to propose a change, a field kit, or a translation. Run the five commands in [the checkers table](#the-checkers-and-their-counts) before you open a pull request.
- **Security:** see [SECURITY.md](SECURITY.md) for how to report an issue and how Handover handles secrets.
- **License:** there is no LICENSE file in this repo. Until one is added, the contents are not licensed for reuse.

**Author:** Richardson Dackam, [github.com/richardsondx](https://github.com/richardsondx).
