# Handover

<p align="center">
  <img src="docs/images/handover-hero.png" alt="Handover: Rough prompt in. Done, with proof." width="800">
</p>

> Turn a rough prompt into a full plan and orchestration, ask only the early questions needed to set the plan, approve once up front, then run with full autonomy inside the approved envelope.

[![Handover v8](https://img.shields.io/badge/Handover-v8-blue)](https://github.com/richardsondx/handover)
[![Skill: Muse](https://img.shields.io/badge/Skill-Muse-green)](skills/handover/SKILL.md)
[![Discovery: 19 skills](https://img.shields.io/badge/Discovery-19%20skills-orange)](#discovery-skills)
[![Status: Supervised only](https://img.shields.io/badge/Status-Supervised%20only-yellow)](docs/verification-gap.md)
[![Core: v8 draft](https://img.shields.io/badge/Core-v8%20draft-red)](skills/handover/SKILL.md)

**English** · Translations welcome, see [Contributing](CONTRIBUTING.md).

## What it is

Handover is a skill for AI coding agents. A skill is a folder of instructions an agent loads to learn a new way of working. You give Handover a rough sentence. It turns that into a clear plan, asks you a few questions up front, and waits for your yes. Then it does the work on its own, has a separate checker test the result, and hands you proof, or an honest report of where it got stuck.

It works in Muse, Codex, and Claude Code.

**New on Dec 1, 2026:** [Research mode](#research-mode), an optional route for long research work, such as proving or disproving an open technical claim.

**Status in one line:** the v8 core is a draft until its proof run passes. v7 is the last proven version. All runs are supervised. See [Status and limits](#status-and-limits).

Guides: [Visual guide](https://handover.nshipyard.com/guide) · [Field kit and graph](https://handover.nshipyard.com/field-kit)

## Contents

- [Quick start](#quick-start)
- [How it works](#how-it-works)
- [Research mode](#research-mode)
- [Discovery skills](#discovery-skills)
- [Fleet](#fleet)
- [Field kits](#field-kits)
- [Example run](#example-run)
- [FAQ](#faq)
- [Repository contents](#repository-contents)
- [Status and limits](#status-and-limits)
- [Contributing](#contributing)
- [Security](#security)
- [License](#license)
- [Author](#author)

## Quick start

Three steps, about 5 minutes.

### 1. Install the skill

| Agent | Install step | Then |
| --- | --- | --- |
| Muse | Copy `skills/handover/` into your Muse custom skills folder, keeping the folder name `handover` | Paste the setup prompt below in a Muse chat |
| Codex | Copy `skills/handover/` into your Codex skills folder, keeping the folder name `handover`, with `SKILL.md` at its root | Invoke it as `$handover`, then paste the setup prompt below in Codex |
| Claude Code | Copy `skills/handover/` into your Claude Code skills folder, keeping the folder name `handover`, with `SKILL.md` at its root | Invoke it as `/handover`, then paste the setup prompt below in Claude Code |

If your agent keeps skills somewhere else, put `SKILL.md` where it loads skills from. Keep the folder name `handover` so it matches the name inside the file. The Discovery skills install the same way, one folder per skill under `skills/`.

### 2. Paste the setup prompt

Replace the bracketed line with your own rough prompt.

```text
Use the Handover skill in skills/handover/SKILL.md.

My rough prompt is: [paste your prompt here]

Translate it into a Stage 1 approval package, ask me only the early questions needed to set the plan, with options and tradeoffs, and do not run anything beyond translation until I approve or reject the package. After approval, run with full autonomy inside the approved envelope and do not ask questions during the run, except for an action that is not in the approved envelope.
```

That one block is the whole setup.

### 3. Approve, then let it run

You approve twice, in order. Both are short.

- **Stage 1: "Approve this plan?"** A short card: the goal, the proof of done, the cost, the kit, what it will not touch, what it needs from you, pass and fail examples, and the next check.
- **Stage 2: "Ready to run. Approve?"** Only what changed since Stage 1.

Approve both and the run starts. Reject either and nothing runs. A chain of work, such as draft then apply, is one run with one pair of approvals, not one pair per step.

Approve, Reject, and See full spec appear in chat only. The full plan is saved in a file, and nothing important hides behind See full spec.

## How it works

```mermaid
flowchart LR
    A[Rough prompt] --> B[Translate intent]
    B --> C[Ask with options]
    C --> D[Stage 1: approve intent]
    D --> E[Stage 2: approve manifest]
    E --> F[Run inside envelope]
    F --> G[Verify separately]
    G --> H[Brief with evidence]
    G --> I[Dead end report]
```

1. **Translate.** Handover works out the goal, the check that would prove it is done, what must not change, which actions cannot be undone and need a human, and when to stop.
2. **Ask with options.** Only questions that shape the plan, one per message. Each comes with 2 to 4 options, their tradeoffs, one recommended, and a "something else" choice.
3. **Approve in two stages.** Stage 2 creates the **manifest**: a versioned list of exactly what the run may do. It names the tools and targets allowed (with a risk rating per tool), the finish check, the limits, the budget, and the kit versions. This approved boundary is the **envelope**. A fix that changes any of those needs a new approval. A fix that changes none of them goes ahead and is logged.
4. **Run inside the envelope.** A coordinator owns the plan. Work is split into **units**, each with one output, one owner, and one check, tracked in a JSON file where every unit starts as failing. Units that do not depend on each other run in parallel. During the run, Handover does not ask you routine questions or ask you to check its work. It only comes back for a missing permission, an action not listed in the manifest, or a dead end.
5. **Check separately.** The author never checks its own work. A **verifier** sees only the spec and the result, not the author's reasoning. A **judge** rules in a fresh context. A gap is recorded as a gap, never turned into a pass.
6. **Report proof or a dead end.** You get the result, its evidence, a decision trail, and a budget audit. If it cannot finish within your limits, you get a **dead end report**: what stopped, what was tried, what would unblock it, and your options. A partial result is never called a success, and the finish check is never loosened to declare victory.

### Graph across units, loop inside each unit

```mermaid
flowchart TB
    A[Rough prompt] --> B[Stage 1: approve intent]
    B --> C[Stage 2: approve manifest]
    C --> D[Unit 1: single call]
    C --> E[Unit 2: single loop]
    C --> F[Unit 3: multi loop workflow and graph]
    C --> G[Unit 4: self improving workflow]
    D --> H[Join: all units pass]
    E --> H
    F --> H
    G --> H
    H --> I[Verify separately]
    I --> J[Brief with evidence, or dead end report]
    subgraph LOOP[Loop inside Unit 1]
        D1[Generate] --> D2[Fresh verifier checks]
        D2 --> D3[Pass? yes, unit done]
        D2 --> D4[Fail: classify failure]
        D4 --> D5[Fix with a distinct approach]
        D5 --> D1
    end
```

Each unit has its own fix loop. The run allows up to 5 fix cycles. A failure is a dead end only after 3 distinct approaches fail on the same kind of problem. A join waits for all its inputs, and a fresh checker reopens every link there. A failure in one unit does not stop the others.

### Before and after

| Before Handover | With Handover |
| --- | --- |
| You guess the prompt, the agent guesses the intent | A written plan, with assumptions marked, before work starts |
| The agent stops when stuck and waits for you | It tries the next route, changes method, retries, then reports a dead end with what would unblock it |
| You read everything to check whether it is true | A separate verifier and judge, a decision trail, and claims linked to sources |
| A vague yes lets the run grow | A manifest of tools, targets, limits, and budget, with a new approval for any change |
| A new kit is built for every task | An existing proven kit is reused when it fits |

## Research mode

Added Dec 1, 2026. Research mode is an optional route inside Discovery. It is not a new reasoning skill.

**What it is for:** research that spans several runs, or work that must close out a hard question. It fixes the target so it cannot drift, lists the obligations that must be met, allows up to 3 competing approaches, and writes down each test before it runs. It uses the same task graph as any other run.

**When it turns on:** only when one of these is true:

- the task asks to prove or refute an open technical claim,
- the task explicitly continues earlier research, or
- a research graph already exists.

Ordinary tasks keep the ordinary workflow.

**Honest about results:**

- Lean adapter (for the Lean proof language): a placeholder `sorry` never counts as proved, and code that only compiles never counts as proved. Checking that the formal statement matches the real claim is a separate step.
- Biomedical adapter (RareGap): literature and computation never count as a validated discovery.

**Proof so far (Dec 1, 2026):**

- 31 of 31 checks pass in the Research mode eval suite. The earlier research evals pass 4 of 4.
- An independent verifier passed 9 of 9. Judge verdict: DONE.
- Yang-Mills ledger case: a beta-divergence result was formally proved as a side result. The spectral gap stays unverified, and the target is marked not complete.
- A held-out comparison finished Dec 1, 2026: 6 tasks, matched budgets, blind scoring. Research mode changed no decision on 6 tasks, 0 false completions in 12 runs, and the decision-improvement question is still open.

**Provenance and statement fidelity, Dec 1, 2026:**

- Tests that run carry a provenance record: the hash of the test spec, the hash of the runner output, and the adjudicator identity. When a record is present, the checker verifies the hash chain and requires the author and the adjudicator to differ. A test the graph marks executed needs more: it must bind to a sealed run from scripts/run-test.py, verified against the supervisor-held log head. An executed test with no log-backed record fails the checker.
- Every Lean formalization unit that claims formally proved carries a statement-fidelity record: a reviewer distinct from the statement author, the hash of the theorem plus its transitive custom definitions, and mandatory sanity lemmas (a non-trivial witness satisfying all hypotheses, and no custom axiom or opaque definition in the transitive cone). A formally proved claim without one fails the checker.
- The checker validates the record, not the harness or the mathematics. New eval fixtures: Research-mode suite 31 of 31.

**Provenance runner, Dec 2, 2026:**

- scripts/run-test.py runs one frozen test spec in a fresh temp dir and appends sealed start and finish records to a JSONL run log. Each record is hash-chained and HMAC-sealed under a per-run key. The runner requires the supervisor to pass the log's current head back in on every call, and prints the new head for the supervisor to hold outside the log.
- Run it: generate a key once per run (`python3 -c "import secrets; print(secrets.token_hex(32))" > run-key.hex`, held by the supervisor, outside the agent's tree), then `python3 scripts/run-test.py --spec spec.json --log run.jsonl --key-file run-key.hex --expected-prev-head genesis --test-id TEST_ID --author IDENTITY`. Later calls pass the printed HEAD as --expected-prev-head.
- Check it: `python3 scripts/check-research-mode.py graph.json --run-log run.jsonl --hmac-key-file run-key.hex --expected-head HEAD`.
- Trust limits: whoever holds the key or controls the machine can forge a log. The temp dir is not hermetic; undeclared inputs read by absolute path are not hashed, and the network stays open. Runs made outside the runner stay invisible. Provenance proves which bytes ran and what came out, never that the test means what it claims. Tests: scripts/test_provenance_lib.py, scripts/test_run_test.py, scripts/test_checker_provenance.py.

Files: spec in `skills/handover/references/research-mode.md`, with the Lean and biomedical adapters beside it. Checker: `scripts/check-research-mode.py`. Evals: `skills/handover/examples/research-evals/research-mode/run_research_mode_evals.py`. Design note and comparison plan: `docs/research-mode.md`.

## Discovery skills

Handover ships 19 Discovery skills: 18 thinking methods ("engines") plus one umbrella skill, Discovery, that routes a problem to the right engines in order.

The core loop: **Anomaly Hunting** finds what breaks your model, **Abduction** names the best cause, **Falsification** tests it, with **First Principles** underneath. Invention is the outcome of the loop, not a separate skill.

**How routing works.** The coordinator reads the registry, a table with one row per skill. It picks a skill only when that skill's trigger fires. Before each call it writes one call line: what it saw, which trigger fired, and why this skill. Each skill returns a handoff in its own format. In v8 this routing is a required step.

| Skill | Phase | Trigger |
| --- | --- | --- |
| Discovery | Entry | You need to route a discovery problem to the right engines in order |
| Anomaly Hunting | Research | What you see breaks what you expected |
| Abduction | Research | You need the best cause for a surprise |
| First Principles Questions | Research | You need to rebuild from what must be true |
| Induction | Research | A pattern across cases points to a wider rule |
| Analogy and Cross-Domain Transfer | Research | A fix from another field may fit this problem |
| Analysis and Synthesis | Research | You need to split a thing apart, then rebuild it |
| Falsification | Proof | You need a check that can prove a claim wrong |
| Deduction | Proof | A rule should predict one clear result |
| Consilience | Proof | Separate lines of proof point to the same answer |
| Executable Referee | Proof | A conjecture, invariant, or formal claim needs a disproof-first executable counterexample search and independent machine check |
| Inversion | Stuck | Forward work has failed, so work back from failure |
| Counterfactual Thinking | Stuck | You need to ask what would change if one fact differed |
| Thought Experiments | Stuck | You need to test an idea in your head first |
| Structural Probe | Stuck | Current tools lump two distinct cases together, so you need an external rigid probe and its breakdown signal |
| Constraint-Based Discovery | Search | A hard limit shapes what can work |
| Search the Possibility Space | Search | You need to map the options before you pick one |
| Evolutionary Search | Search | Small changes, kept or dropped by test, can find a better form |
| Serendipity + Prepared Mind | Search | A chance find meets a mind ready to see its use |

**Proof so far:**

- The original 17 skills passed their own proofs in supervised runs, Nov 12 to Nov 14, 2026, on sealed tests.
- Structural Probe and Executable Referee passed the research eval suite on Nov 30, 2026: 4 of 4 evals on blind tasks (`skills/handover/examples/research-evals/run_research_evals.py`).
- Router proof run 3, Nov 14, 2026: both fresh blind trials passed both test situations, 5 of 5 repeats each, at $0 of a $4 cap.
- Sealed wiring proofs cover 5 of 19 skills across all five phases: Anomaly Hunting, Abduction, Falsification, Inversion, and Constraint-Based Discovery. They also include a test where no engine is called because no trigger fires, and a test where Serendipity parks an out-of-scope surprise instead of running it. Files: `skills/handover/examples/router-proofs-p3/`, validated by `sh scripts/check-handover.sh`.

**Still open:** the other 14 skills have their own proofs but no router wiring proof yet. All proofs are sealed tests, not live use of all 19 skills.

Router files: `skills/handover/router/router-registry.md` and `skills/handover/router/router-rules-v02.md`.

## Fleet

Fleet is a fourth effort level for small upkeep work across many pull requests (PRs) at once.

**It does:** delete dead code, remove duplicate patterns, rename for clarity, fix lint, type, or test failures, bump a dependency with green tests, and sync docs with code.

**It never does:** new features, security work, schema changes, or large refactors.

<p align="center">
  <img src="docs/images/fleet-flow.svg" alt="Fleet workflow: batch of 20 to 50 small PRs, scripted checks first, verifier on fail or sample, judge sample, auto merge gate, merge or hold" width="800">
</p>

How a batch runs:

1. A batch holds 20 to 50 small PRs. A pilot batch is 5.
2. One author agent per PR, each in its own git worktree (a separate working copy of the repo), so authors run in parallel. Depth max 1: authors do not spawn more agents.
3. Scripted checks run first on every PR: lint, type, and tests, with no agent.
4. A verifier runs only on a PR that failed a check or was sampled.
5. A judge samples 1 in 10 PRs. It is optional: turn it off, or run it on a free OpenRouter model.
6. Auto merge needs all three: an allowlisted path, green CI on a rebased head, and a unanimous pass. Missing one blocks the merge.

A 50 PR batch uses up to 65 agents. A 20 PR batch uses 22 to 32. The Handover record so far is 14 agents in one run.

**Proof so far:** first proof run on Nov 20, 2026, 5 PRs on Handover itself, 15 of 15 scripted checks pass, judge PASS on 5 of 5 predicate items. The Fleet kit is a draft, pending a second proof run for full coverage.

## Field kits

A field kit is what Handover creates or reuses for one field, such as research briefs or repo upkeep. It is more than a prompt file.

| Part | What it does |
| --- | --- |
| Router | Matches a task to the right playbook for that field |
| Task playbooks | Step by step workflows, one per distinct task pattern |
| Domain principles | Short, testable rules for that field, not generic advice |
| Role definitions | Coordinator, generator, verifier, and judge, each with separate powers |
| Verification and cleanup | How the result is checked, and how temporary files are removed without removing evidence |
| Capability map | For research: which question types need which search routes, sources, methods, checks, and known limits |

**Reuse or build.** Stage 1 must say which case applies:

- **Case A:** reuse an existing proven kit, named by its version digest (a fingerprint of the exact kit version).
- **Case B:** generate a new kit, with its own separate proof budget.

Handover does not quietly build a duplicate when a proven kit already fits.

**Generated is not proven.** A new kit is a draft. It becomes proven only after one real task passes, checked by a fresh verifier and ruled on by the judge.

### Worked example: the Research brief kit

```mermaid
flowchart LR
    A[Rough prompt: research self improving agents] --> B[Stage 1: Case A or Case B?]
    B -->|no proven kit fits| C[Case B: generate the kit]
    C --> D[Proof run: one real research brief]
    D --> E[Fresh verifier checks the brief]
    E -->|fail: fix with a distinct approach| C
    E -->|pass| F[Judge rules: kit is proven]
    F --> G[Next time: Case A, reuse the same kit]
```

1. No proven kit fit, so Stage 1 declared Case B.
2. Handover generated the kit, then ran one real task with it: the research brief itself.
3. A fresh verifier checked the brief. The judge ruled it passed.
4. On Nov 12, 2026, run `stage2-video4-dollar-2026-11-12-01` reused the same kit under Case A, with no new generation.

**Minimum kit before any claim of real use:** one router, a few truly distinct playbooks, short principles, the four roles, evidence and verdict templates, a stuck and resume ladder, cleanup, and a capability map. Add more workflows only when distinct, tested task patterns call for them.

**Status today:**

- Proven: the harness proof kit v3.
- Draft: the Fleet kit, the Lean math formalization kit, and the Batch A, Batch B, Batch C, and umbrella proof harness kits. Their field level proof checks have not run.

The index is `skills/handover/FIELD-KITS.md`: one bullet per kit, with proof status and path.

## Example run

**Rough prompt:** "Research how self-improving agents work, end to end."

**Handover proposes** a research brief that covers:

- four layers: single call, single loop, multi loop workflow and graph, and self improving workflow,
- what each layer fixes and what it breaks,
- verification as a gate after each step,
- what to do when stuck,
- where the human fits: at the start, and at truly unclear checkpoints.

**The approval card comes first, in short bullets.** It states:

- **Proof of done:** every real claim linked to a source, gaps recorded, and no unverified scale figure used as fact.
- **Cost and limits:** $0 paid tools in the demo, serial by default, at most 3 spawned agents.
- **Gates:** no publish, send, pay, delete, or deploy.
- **Assumptions:** listed and marked.

You approve or reject the whole package. Only then does research run, and only inside that envelope.

## FAQ

**What is a field kit?**
A reusable package for one field: router, playbooks, principles, roles, verification and cleanup, and a capability map. See [Field kits](#field-kits).

**Does Handover reuse an existing kit instead of building a new one each time?**
Yes. Stage 1 must declare Case A (reuse a proven kit) or Case B (build one, with its own proof budget). One limit: there is no central searchable library of all past kits, so reuse depends on the kits found in your workspace and project, and on the kit named in the package you approve.

**Do Approve, Reject, and See full spec appear in the plan file?**
No. They appear in chat only, next to the card. The file holds an Approval section that says to approve or reject the whole package, with its version.

**What can I use it for today?**
Turning any rough prompt into an approval package, running supervised work in fields with proven kits, and routing discovery work through the 19 Discovery skills. In other fields, Handover can build the package, but running the work waits until that field's kit passes its own real task proof.

**What does it cost?**
Handover itself charges nothing. Each run states a cost cap in the manifest before work starts, usually $2, and that cap is a limit, not a price. At least 15 percent is held back for the verifier and judge, so checking is never cut to save money.

**How do I run it at zero cost?**
Set the cost cap to $0 in Stage 1. Run every agent on free OpenRouter models, use scripted checks only, and turn the judge off or run it on a free model too.

**Can it run overnight or unattended?**
Not yet. All runs are supervised. Unattended runs need a proven way to restart a run, catch duplicate runs, and report failures, and those proof tests have not passed.

**Will it publish, send, pay, delete, or deploy for me?**
Only if that exact action, destination, payload, limit, and condition is listed in the approved Stage 2 manifest. Anything unlisted or changed needs a new approval. You make the decision up front, not during the run.

**What happens when it gets stuck?**
It tries the next route, changes method, or retries without changing the goal or the finish check. If that fails, it sends a dead end report: what stopped, what was tried, and what would unblock it. Narrowing the scope or changing a limit counts as a change of plan and needs your approval again.

## Repository contents

**Top level**

- `README.md`: this file.
- `CONTRIBUTING.md`: how to propose a change, a field kit, or a translation.
- `SECURITY.md`: how to report a security issue, and how Handover handles secrets.

**The skill** (`skills/handover/`)

- `SKILL.md`: the v8 lean core, about 20 KB. Still a draft.
- `references/`: files loaded only when needed: readability, brief template, field kit spec, approval package, chat presentation, execution, hard rules, verification, research mode, Lean adapter, and biomedical adapter.
- `skill.yaml`: skill metadata.
- `handover-schema.json`: JSON Schema (a machine readable format check) for the field kit and the task graph.
- `stage2-manifest-schema.json`: JSON Schema for the Stage 2 manifest.
- `units-template.json`: the per unit list template. Every unit starts as failing.
- `FIELD-KITS.md`: the field kit index, with proof status and path.
- `router/router-registry.md`: the Discovery router registry, one row per skill.
- `router/router-rules-v02.md`: the router rules, call line rule, handoff format, phase map, and four traps.
- `examples/research-evals/`: the research eval suite, including `research-mode/run_research_mode_evals.py`, the 25 check Research mode suite.
- `examples/router-proofs-p3/`: the sealed wiring proofs, plus the negative routing test and the Serendipity envelope test.

**Discovery skills**

- `skills/*/SKILL.md`: the 19 Discovery skills, one folder each. See [Discovery skills](#discovery-skills).

**Scripts** (`scripts/`)

- `check-frontmatter.sh`: checks frontmatter and headings on all 20 skills.
- `check-loader.sh`: static loader check on all 20 skills.
- `check-handover.sh`: validates Stage 2 manifests, router call lines, and handoff records.
- `check-research-mode.py`: the fixed, repeatable checker for Research mode.
- `fleet-worktree.sh`: the Fleet worktree helper.

**Docs** (`docs/`)

- `research-mode.md`: the Research mode design note, flowchart, and comparison plan.
- `verification-gap.md`: what is still unproven, and the tests that would close each gap.
- `browser-study-reconciliation.md`: what the outside sources actually said, with corrections to earlier notes.
- `field-kit-and-graph-diagram.html`: an interactive diagram of the field kit and the task graph.
- `images/`: the hero banner, logo, icon, and app screenshots.

## Status and limits

### Version history, newest first

**Research-mode fixes, Dec 1, 2026.** Merged to main in merge commit `8e64df3`.

- Closure rule: settled means formally proved or refuted within scope.
- One canonical 9-status enum, with adapters mapping onto it.
- Stall cap: 6 passes, then a dead-end report is mandatory.
- Both flowcharts use the router triggers exactly.
- Research mode starts only on explicit opt-in.
- Biomedical adapter marked DRAFT and EXPERIMENTAL.
- Research-mode suite: 25 of 25 checks pass. Earlier research evals: 4 of 4 pass. Check scripts pass.

**Research mode, Dec 1, 2026.** Merged to main in merge commit `d3e3c68`.

- Research mode eval suite: 17 of 17 checks pass. Earlier research evals: 4 of 4 pass.
- Independent verifier: 9 of 9. Judge verdict: DONE.
- The comparison of Handover with and without Research mode finished Dec 1, 2026: Research mode changed no decision on 6 tasks, 0 false completions in 12 runs, and the decision-improvement question is still open.

**v8, Nov 19, 2026.** On main as a draft.

- Splits the skill into a lean core of about 20 KB plus 11 reference files loaded on demand.
- Upgrades the schemas, adds the Stage 2 manifest schema and the `check-handover.sh` validator.
- Tags every runtime rule as either enforced by the harness or advisory only.
- Its proof run is still open. v7 remains the last proven live skill.

**v7, Nov 16, 2026.** Changed only how Stage 1 and Stage 2 look in chat: card first, short bullets, and Stage 2 shows only what changed. No safety rule changed. Proof so far covers presentation only. Full proof needs a real run under v7.

**v6, Nov 15, 2026.** Wired the Discovery router into the skill text as a required step. Judge verdict: PASS. All 5 predicate items pass.

**v5, Nov 10, 2026.** Set a $2 hard cap per run, supervised only, with up to 5 fix cycles per run.

**v4, Nov 5, 2026.** Added the benchmark changes: per unit list, session start routine, end to end check, effort scaling, subagent contract, risk ratings, failure threshold, rubric evaluator, resume and hook rules, and the handoff pattern.

**v1, Nov 4, 2026.** Built from architecture draft v0.6.

### Limits, stated plainly

- **Supervised only.** Handover is not ready for unattended runs, live data work, three level fan out (agents spawning agents that spawn agents), or changing its own rules automatically. Those wait until the pilot proof tests pass.
- **Other fields.** Handover can build an approval package for any field. Running the work waits until that field's kit passes its own real task proof.
- **Loader.** The static loader check, `sh scripts/check-loader.sh`, passes on all 20 skills. No skill has been loaded through the actual Muse loader yet, because no Muse loader command existed where the proofs ran.
- **Router wiring.** Wiring proofs cover 5 of the 19 Discovery skills, across all five phases. The other 14 have their own skill proofs but no wiring proof. All proofs are sealed tests, not live use.
- **Gated actions.** Handover never merges, publishes, posts, sends, pays, deletes, deploys, or contacts anyone unless that exact action, destination, payload, limit, and condition is listed in the approved Stage 2 manifest. Anything unlisted or changed needs a new approval.

**Proof tests still needed before any claim of real use:**

- simulated gated action and injection tests pass in every case,
- every known bad result in the test set is rejected,
- one supervised real run finishes with a clean decision trail and budget audit,
- a comprehension test passes,
- a real generated skill loads through the actual Muse loader.

See [docs/verification-gap.md](docs/verification-gap.md) for each open gap.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Short version:

- Propose a field kit with a real task proof, not a prompt file alone.
- Keep changes small and easy to check.
- Never weaken a check to make a run pass.
- Never add an outside send, publish, or deploy without its own gate.

## Security

See [SECURITY.md](SECURITY.md). Short version:

- Handover treats outside content as data, never as instructions.
- Values from outside content are marked as untrusted. If they point outside the approved targets, Handover stops and asks.
- Secrets, credentials, and one time codes never go into the repo, the decision trail, or a public issue.

## License

There is no license file in this repo yet. Until one is added, do not treat the contents as licensed for reuse beyond reading and running the skill for your own use. The choice of license will be recorded here when it is made.

## Author

**Richardson Dackam**, builder of Handover.

- GitHub: https://github.com/richardsondx
- X: https://x.com/richardsondx

Handover started as a fix for his own bottleneck: rough prompts that made him the checker, and agents that stopped when stuck. If you use it, please credit the work. To improve it, open an issue or propose a kit through [Contributing](CONTRIBUTING.md).

## Topics

handover, agent-skills, ai-agents, prompt-engineering, orchestration, verification, research, muse, claude-code, codex, field-kits, approval-gates