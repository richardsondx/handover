# Research mode

Research mode is an optional route inside Discovery, added Dec 1, 2026. It keeps a frozen target, a short list of blocking obligations, up to 3 rival routes, and written test contracts on the existing Handover task graph. It adds no new reasoning skill.

## What changed

- Discovery gained Research mode, with a deterministic router. The router records a firing trigger as a suggestion and asks about it at Stage 1. Research mode starts only on explicit selection.
- Handover gained cross-run research graph fields, a resume rule, a stall rule, and dependency invalidation. Full spec: skills/handover/references/research-mode.md.
- A deterministic checker, scripts/check-research-mode.py, checks a research graph file after the run.
- Two domain adapters: skills/handover/references/lean-adapter.md and skills/handover/references/biomedical-adapter.md.
- An eval suite: skills/handover/examples/research-evals/research-mode/run_research_mode_evals.py, 31 checks, all passing at the time of this change.

## Flow

```mermaid
flowchart TD
    I[Task intake] --> R{Research mode explicitly selected?}
    R -->|No: direct check or routine task| G[Existing Handover task graph]
    R -->|Yes: explicitly selected; a firing trigger is a suggestion the router records<br/>and asks about at Stage 1: the task asks to prove or refute an open technical claim,<br/>the task explicitly continues prior research,<br/>or a cross-run research graph already exists for the target| C[Route controller]
    C --> A[Existing skills propose up to 3 distinct routes]
    A --> T[Write test contracts with outcome-to-action branches]
    T --> S[Select a feasible, target-relevant, discriminating test]
    S --> X[Run existing task units and domain tools]
    X --> V[Independent adjudication through domain adapter]
    V --> U[Update evidence, route status, and dependent units]
    U --> N{Goal reached, useful test remains, or stop?}
    N -->|Continue| T
    N -->|Stop or pivot| O[Report result, uncertainty, and next step]
```

## Why this shape

- Gemini 4 Neon argued the long-horizon track was overbuilt and duplicated skills Handover already has. Its stronger suggestion was an obligation ledger: fixed target, few blocking gaps, evidence per gap, and a pre-agreed point to reframe or stop.
- GPT-6.2 Astra argued for a rival-route controller above the existing graph: keep genuinely different routes alive, write test contracts with outcome-to-action branches, and choose tests that can change the plan.
- Both converge on the same change: a bounded controller on the existing graph, not more skills and not more logging.
- The record is one task graph with task-specific unit details, not a second universal ledger. A site build, a task handled, and open-ended research use the same graph with different unit fields.

## The Yang-Mills example

- The coupling divergence lemma is formally proved. It is a side result.
- The uniform spectral-gap estimate is the open blocking obligation.
- The main target stays incomplete while that obligation stays open.
- A Lean unit with sorry in main never reads as proved. A conditional result stays conditional until its conditions are discharged.
- The fixture skills/handover/examples/research-evals/research-mode/fixtures/valid-yang-mills.json records exactly this, and the checker accepts it while rejecting the version that claims the target complete.

## How to test the change

Compare current Handover against Handover plus Research mode, with matched budgets, on held-out tasks from several areas: formal verification, software or systems debugging, scientific modeling, and constrained design. Include tasks with tempting side branches, known dead ends, and ordinary tasks where exploration is productive.

### Measures

- False completion claims. Any false complete claim counts as a failure.
- Faithful tracking of the original target.
- Independently verified blocking obligations closed.
- Correct resume and interruption status.
- Cost and time per validated result.
- Whether the closure check suppresses useful discoveries.
- Whether Research mode adds friction to ordinary tasks.

### Order

- Start with route and test records, dependency invalidation, and the deterministic outcome-to-action check.
- Then add the Lean adapter and test it against known proof tasks and open targets.
- Add the biomedical adapter after that.
- A good first milestone is better research decisions at the same budget, including justified stops, not more generated lemmas or hypotheses.

## Limits

- This change does not promise a Yang-Mills proof or a validated biomedical discovery. Those still need the missing mathematical argument or real experimental evidence.
- The biggest risk is finding a decisive answer to an irrelevant question. Every test needs an explicit connection to the target, and "no informative test available" is a legitimate result.
- The comparison above has not run yet. The eval suite proves the record and the checker behave as specified on fixtures. It does not prove better research decisions on held-out tasks.
