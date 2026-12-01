# Biomedical adapter

> DRAFT and EXPERIMENTAL. This adapter is pending its own proof run. No claim in it is proven.

The biomedical adapter binds a Research-mode graph to biological evidence. It covers hypothesis, falsification, replication, and experimental validation work. It does not change the graph. It adds the fields a biomedical unit records.

## When to use it

Use it when a unit recovers known biology from the literature, proposes a prospective hypothesis, runs a falsification or replication check, or claims an experimental validation.

## Categories

Keep these categories distinct. A result in one category never counts as a result in another.

- Known-biology recovery: a known mechanism or edge, found again in the literature. It is recovery, not discovery.
- Prospective hypothesis: a new claim about a mechanism, with a falsifier named before any test runs.
- Falsification or replication: a check that can kill the hypothesis, or a repeat of an earlier check.
- Experimental validation: a real experiment, run on real material, with its result. Nothing else in this list counts as validation.

## Rival mechanisms

- Compare rival biological mechanisms, and define what evidence would distinguish them before the test runs.
- Each mechanism records its rationale, its assumptions, its dependencies, its bottleneck, and its failure condition, like any other route.
- A test contract names the mechanisms it distinguishes and the outcome each mechanism predicts. A test that every mechanism predicts the same way for is low value.

## Evidence rules

- Trace each hypothesis to its evidence, with source independence marked: two papers from one lab, or one dataset cited twice, are one line of evidence, not two.
- Record study context for each source: organism, tissue, condition, dose, and time window. A result in one context does not transfer to another without a check.
- Specify the feasible experiment that could distinguish the mechanisms. If no feasible experiment exists, record that. It is a finding, not a failure.
- Literature matches and computational probes cannot count as validated discoveries. A plausible mechanism or an evidence-graph path is not an experimental discovery.

## Status rules

Biomedical wording maps onto the canonical 9 statuses. No biomedical unit records any other status.

| Biomedical wording | Canonical status | Note |
| --- | --- | --- |
| experimentally validated | empirical observation | With a validation record naming the experiment, the material, the protocol, and the reviewer. |
| falsified | refuted within scope | The scope names the conditions the test covered. |
| replicated | empirical observation | Gains strength from independent replication, not from repetition of the same run. |
| known-biology recovery | literature support | Recovery of a known mechanism or edge, not discovery. |
| computational probe | bounded probe | A probe never counts as a validated discovery. |
| hypothesis, falsifier not yet run | unverified | Stays unverified until its falsifier runs. |

- A hypothesis stays unverified until its falsifier runs.
- A falsified hypothesis is refuted within scope. The scope names the conditions the test covered.
- A replicated result is empirical observation, not formally proved. It gains strength from independent replication, not from repetition of the same run.
- A claim validated by experiment records status empirical observation, with a validation record naming the experiment, the material, the protocol, and the reviewer. Without those, it is not validation.

## RareGap note

- RareGap describes itself as research-only and reports zero experimentally validated original discoveries. The adapter preserves that line.
- Literature recovery, prospective hypotheses, falsification, replication, and experimental validation stay distinct in every RareGap graph. A computational probe that finds a known rescue pair is recovery. A new predicted edge is a prospective hypothesis until an experiment validates it.

## Checker

- scripts/check-research-mode.py checks the graph shape: categories, test contracts, and statuses. It cannot judge the biology.
- The biology is judged by the independent adjudicator, with the study context and source independence in front of them.
