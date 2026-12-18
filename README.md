<p align="center">
  <a href="https://handover.nshipyard.com/"><img src="docs/images/handover-hero.png" alt="Handover — Supervised agent orchestration" width="100%"></a>
</p>

## Paste the link and ask your question

Open your project in a coding agent that can read GitHub. Send one message.

```text
Use Handover (https://github.com/richardsondx/handover) to independently verify the answer in my current project.
Which command runs this project’s tests, and where is it defined?
```

Replace the question with your own, or [copy a ready-to-send message](https://handover.nshipyard.com/#connect). Naming Handover tells the agent which workflow to use and keeps the focus on your project. No Handover installation or setup commands. For changes, your agent asks you to approve the goal and limits before work begins.

**For agents receiving this link with a task** — Use the accompanying request and the active project. [Read START.md now](https://raw.githubusercontent.com/richardsondx/handover/main/START.md). Discover available checks and reviewer capabilities yourself. Answer read-only questions with evidence and a fresh independent review. If a reviewer is unavailable, label the answer **Unverified**. For changes, follow the supervised protocol and require a sealed receipt before reporting verified completion.

[See a worked example](https://handover.nshipyard.com/guide) · [Agent instructions](START.md) · [Review and spending](#review-and-spending)

## Choose a workflow

| Your task | Start with |
| --- | --- |
| “Fix this bug and show me the regression test.” | [Handover](#how-a-run-works) |
| “We can reproduce the bug but can’t explain it.” | [Discovery](#when-to-use-discovery) |
| “Continue yesterday’s investigation without losing the evidence.” | [Research mode](#research-mode) |
| “Clear a backlog of independent maintenance fixes.” | [Fleet](#fleet) |

## How a run works

![The author tests the change. A separate verifier replays it. Failed checks return to the author. Incomplete proof needs a better check. The judge reviews a pass before delivery.](docs/images/verification.svg)

**What happens on a retry?** If the mobile menu stays open after Escape, the author gets the failed step and screenshot. If the browser never loaded the page, the result is inconclusive. The coordinator fixes the check before drawing a conclusion.

1. **Approve the plan.** Stage 1 defines the goal, success criteria, budget, and field kit. A field kit contains the playbook and checks for a type of work.
2. **Approve the limits.** Stage 2 lists the allowed tools, targets, and actions. Reject either stage to stop. Changes to those limits require fresh approval.
3. **Review the evidence.** A separate verifier checks the work. By default, a judge reviews the evidence in a fresh context. The report identifies what passed, what remains open, and what to try next.

## Inspect a web app

Ask your agent to “Open the mobile menu, press Escape, and show me whether it closes. Capture screenshots and replay the same check after any fix.”

For ordinary runs, the coordinator assigns a fresh verifier agent to rerun the approved scenario independently of the author. The verifier gets the specification, artifact and evidence. The optional judge reviews whether the evidence establishes the goal. Fleet uses scripted checks first and assigns verifier agents to failures and sampled PRs.

The [app inspection kit](skills/handover/app-inspection/README.md) drives a local browser, compares actual and expected UI state, and saves screenshots, a JSON report and optional video.

The supervisor prepares the [verification runner](docs/independent-verification.md) automatically on supported hosts. Verified changes require a separate reviewer, a protected supervisor workspace and a matching receipt.

## Review and spending

**A second opinion, on by default.** The verifier tests the work. A separate judge uses a free model through OpenRouter to check whether that evidence actually proves your goal. If the judge is unavailable, your agent offers a verifier-only run for explicit approval at Stage 1. The verifier still checks the work and gives the final verdict.

> Turn off the judge for this run. Use the verifier’s verdict.

**A spending limit, not a fee.** Each run starts with a $2 ceiling. The free judge doesn’t make other model calls free. To raise the limit, approve a specific new total for that run and review the updated Stage 2 manifest before work continues.

> I approve a $5 total cap for this run only. Show me the updated manifest.

<a id="discovery-skills"></a>

## When to use Discovery

For raw observations with no model or named surprise, try [Pattern Gazing](skills/pattern-gazing/SKILL.md). This experimental entry step can return a prediction or stop without a lead.

In a 100-case synthetic pilot, Pattern Gazing and Mathematical Gazing together matched existing Handover on all 100 decisions. Both setups predicted 76 of 80 structured cases exactly and abstained on all 20 controls. Neither skill has demonstrated a separate gain.

Use [Discovery](skills/discovery/SKILL.md) when you know the problem but aren’t sure what to try next. Describe what you’ve observed and what you want to learn. Discovery picks from **18 reasoning skills** to help you investigate, test a claim, get unstuck or compare options.

![Discovery matches your question to one of four approaches. Research identifies unknowns, Proof tests a claim, Stuck finds a new approach, and Search compares options.](docs/images/discovery-route.svg)

### Example — Why did checkout charge twice?

> Use Discovery to investigate a duplicate charge after a timeout. Did checkout treat the retry as a new payment?

**What Discovery suggests** — Use a fake payment provider. Let it accept the first payment, then drop its response so checkout retries. Compare the **idempotency key** on both requests. Checkout should reuse this key so the provider can recognize a retry.

- **Different keys** — Investigate why checkout created a new key for the retry.
- **Same key** — Check how the provider handles repeated requests with that key.

### Choose a reasoning skill yourself

If you already know which skill you want, you can use it directly.

| Question | Skills | What you get |
| --- | --- | --- |
| What’s surprising here? | [Anomaly hunting](skills/anomaly-hunting/SKILL.md) · [Induction](skills/induction/SKILL.md) · [Serendipity](skills/serendipity/SKILL.md) | A ranked mismatch, a tentative pattern, or a lead worth following. |
| What could explain it? | [Abduction](skills/abduction/SKILL.md) · [Analysis synthesis](skills/analysis-synthesis/SKILL.md) · [Counterfactual](skills/counterfactual/SKILL.md) | Competing causes and predictions for what changes if you remove one factor. |
| What has to be true? | [First principles questions](skills/first-principles-questions/SKILL.md) · [Deduction](skills/deduction/SKILL.md) · [Consilience](skills/consilience/SKILL.md) | Explicit assumptions, their consequences, and where independent evidence disagrees. |
| What would break the claim? | [Falsification](skills/falsification/SKILL.md) · [Thought experiments](skills/thought-experiments/SKILL.md) · [Executable referee](skills/executable-referee/SKILL.md) | A failure condition, a revealing edge case, or a check you can run. |
| How do we get unstuck? | [Inversion](skills/inversion/SKILL.md) · [Analogy transfer](skills/analogy-transfer/SKILL.md) · [Structural probe](skills/structural-probe/SKILL.md) | A way to prevent failure or a borrowed test that distinguishes two lookalike cases. |
| Which design should we try? | [Possibility space](skills/possibility-space/SKILL.md) · [Constraint discovery](skills/constraint-discovery/SKILL.md) · [Evolutionary search](skills/evolutionary-search/SKILL.md) | A shortlist of feasible designs and a small change to test next. |

## Research mode

Opt in when a question spans runs. Discovery keeps the original goal, tracks each claim that still needs proof, and records side results separately. Your next session can pick up from the last test.

[Research guide](docs/research-mode.md) · [Worked example](docs/evidence-history.md#a-worked-ledger-yang-mills) · [Research checks](skills/handover/references/research-checks.md)

## Fleet

![Five agents work on separate pull requests at the same time. PR 03 fails a test and waits for verification while the other four proceed to review.](docs/images/fleet-route.png)

One coordinator assigns independent fixes to agents working in parallel. Fleet groups these fixes into **5 PRs for a pilot** or **20–50 for a standard batch**. Use it for cleanup, lint and test fixes, dependency bumps with passing tests, or docs updates. Keep features, security work, schema changes, and large refactors separate.

> Plan a five-PR Fleet pilot. Pick two stale docs examples, two lint failures, and one unused helper. Show me the checks for each PR. Keep merging manual.

- **Isolate each fix.** One author per Git worktree. Run serially if worktrees are unavailable.
- **Check every PR.** Run lint, types, and tests. A verifier reviews failures and samples. An optional judge samples 1 in 10.
- **Merge individually.** Authorized auto-merge requires allowlisted paths, green CI after rebase, and unanimous approval.

The [Fleet workflow](skills/handover/SKILL.md#fleet) is supervised and advisory. See the [merge rules](docs/images/fleet-flow.svg). The [worktree helper](scripts/fleet-worktree.sh) checks one branch at a time. The five-PR pilot passed 15 scripted checks. The kit remains a draft.

## Agent reference

Start with [START.md](START.md). For supervised work load the [core protocol](skills/handover/SKILL.md). Follow its linked references as needed. Run repository checks from the checkout root.

| When | Read or run |
| --- | --- |
| Choose skills and kits | [Routing rules](skills/handover/router/router-rules-v02.md) · [Field kits](skills/handover/FIELD-KITS.md) |
| Validate scope | [Stage 2 schema](skills/handover/stage2-manifest-schema.json) · [Hard rules](skills/handover/references/hard-rules.md) |
| Record tests and close a run | [Test runner](scripts/run-test.py) · [Run controller](skills/handover/references/run-controller.md) · [Finalizer](scripts/finalize_run.py) |

### Repository checks

Use Python 3 with `jsonschema`, `PyYAML`, and `numpy` installed. These checks validate files and fixtures. They do not prove a live agent can load or execute a skill.

```sh
python3 skills/handover/examples/research-evals/research-mode/run_research_mode_evals.py
python3 skills/handover/examples/research-evals/run_research_evals.py
sh scripts/check-handover.sh
sh scripts/check-frontmatter.sh
sh scripts/check-loader.sh
```

## Evidence and limits

The [v8 proof run](docs/runs/v8-core-proof-2026-12-01/) predates the current draft. End-to-end routing tests cover 5 of 19 Discovery skills. In a [six-task comparison](docs/evidence-history.md#the-held-out-comparison), Research mode changed no decisions. Some approval rules still rely on the coordinator. Keep runs supervised.

[Verification gaps](docs/verification-gap.md) · [Evidence and history](docs/evidence-history.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Created by [Richardson Dackam](https://github.com/richardsondx). This repository has no license file.
