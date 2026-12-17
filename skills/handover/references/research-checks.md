# Research checks

Use these two checks in Research mode, within the approved budget and sources. Do not start Research mode or expand permissions because a check fires. Keep records on the existing research graph.

## Frontier Audit: before committing to a route

1. Freeze the exact obligation and its success conditions.
2. Search the strongest known results and competing approaches, including prior failed attempts, corrections, and alternate terminology. Reuse the previous audit on resume if the target, route, and relevant evidence are unchanged.
3. Read the load-bearing statement in the primary source. Pin its version and theorem, section, or artifact; record hypotheses, scope, conclusion, and what you actually checked. Distinguish an abstract, a checked statement, and a checked proof or replay.
4. Decide: reuse, adapt, drop the route, or continue. Name the residual obligation and next action. If access or verification is incomplete, record the coverage gap and pursue only work whose validity does not depend on the missing source. A failed search is not a novelty claim.

Refresh the affected part before a route pivot, after the existing two-pass stall trigger, or when a stronger result or correction could change the plan. Do not rerun the full survey per probe. If the audit finds a route outside the approved envelope, follow the existing amendment rules.

## Posterior Ambiguity Attack: after a decision-changing result

1. Freeze the exact evidence, including its scope, and the inference about to change a route or obligation.
2. Try to construct the strongest alternative that fits that same evidence but reverses the inference. Distinguish an alternative admissible in the target setting from a control that only demonstrates a blind spot. A control cannot refute the target.
3. If the claim already follows, record the exact implication or independently checked certificate that rules out the alternative. Otherwise choose the smallest check that can distinguish it and state what each outcome changes before running it. If no measurement can distinguish it, name the missing theorem. If available and approved, pass that specific test or theorem to Heureka's Forge; otherwise use the existing Handover tools.
4. If the alternative survives or the attack is inconclusive, keep the broader inference open and record the next discriminator. Preserve any narrower result actually established.

Example: two finite-lag data sets can agree on a measured correlation while corresponding to gapped and gapless spectra. A synthetic pair can disprove the inference from that finite record, not establish a gapless sector in Yang–Mills. If a proof covers the full spectrum under the actual hypotheses, record that implication instead of manufacturing uncertainty.

## Graph contract (version 1)

On new or resumed Research-mode runs using these instructions, set `researchChecksVersion: 1` for ordinary runs or `researchChecksVersion: 2` for [reviewed Forge campaigns](campaign.md). Keep earlier records in the research history. Record the current check in each route's `frontierAudit`: `targetVersion`, `obligationId`, `coverage`, `decision`, `nextAction`, and `sources` (list of objects containing `pin`, `locator`, `scope`, and `inspection`). Inspection is `abstract`, `statement`, or `proof-or-replay`. An empty source list is allowed only with `coverage: "limited"`; explain why and what was searched in `coverageNote`. Other coverage is `checked`, meaning checked for this decision, not exhaustive. Decisions are `reuse`, `adapt`, `drop`, and `continue`. Reuse, adapt, and drop require at least one source checked beyond its abstract.

On a decision-changing result, record an `ambiguityAttack` on the affected obligation: `targetVersion`, `evidenceRef`, `inference`, `verdict`, and `basis`. A settled obligation needs `verdict: "resolved"` with the implication or certificate in `basis`. For `open` or `inconclusive`, name the live alternative or missing discriminator in `basis` and record a `nextAction`. If a result changes only a route or narrows a claim without settling it, record the corresponding attack on the obligation, or on the route if it is not tied to an obligation. Retain past decisions in the graph history.

The checker checks structure, references, and closure consistency on versioned graphs. Old graphs can still be read. It cannot verify search completeness, the truth of a cited theorem, or whether the attack eliminated every relevant alternative. Those are reviewer judgments.

### Optional Priority Atlas import

Attach a priority-atlas/1 receipt to the route as priorityAtlas and copy its frontierAudit to the route. Use researchChecksVersion 1 or 2 as appropriate. The checker validates the envelope and matching frontier. Verify the paper digest against the real artifact separately. An unresolved priority assessment never supplies proof of novelty.
