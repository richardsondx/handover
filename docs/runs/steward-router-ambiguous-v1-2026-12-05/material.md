# Steward Stage 3: New Ambiguous-Only Material (Sealed)

- Date: 2026-12-05
- Status: sealed before any Stage 3 proposer call. The text below is the exact material added to Arm C2 briefs on tasks where the ambiguity signal fires. It does not change between the test set and the confirmation set.

## Design basis, from graded evidence only

- Stage 2 (Dec 5, 2026): ladder process prose, routed by the same signal, lost on ambiguous tasks: silent 6 of 10, ladder 4 of 10, router 5 of 10. Process steps drift choices on ambiguous tasks.
- Dec 4, 2026 decision-rules runs: four short decision rules with no process steps solved 46 of 46 across two fresh sets, against baseline 25 of 46, discordant 21 wins and 0 losses (~/workspace/heureka/RESULTS-HANDOVER-FP.md, logs ym_rules_log.jsonl and ym_rules_confirm_log.jsonl).
- Mechanism named by winning baseline and rules rationales: at near-balanced couplings, electric_x keep 3 cannot couple the ground state to its 4-link plaquette-flip partner, and magnetic_z keep 1 cannot move by one link flip. The local method that prices both couplings at once is single_plaquette electric.
- What is new in this material: it takes only the near-balanced rule from the Dec 4 rules, states the mechanism in one line, and routes it. It carries no deep-regime rules: on clear tasks Arm C2 is silent and word-for-word identical to Arm A, so the clear stratum is protected by silence, not by a rule. The Dec 4 rules arm had rules on every task; this material has rules only where the signal fires.

## The material, verbatim (this exact block goes into an Arm C2 brief when the signal fires)

ROUTED DECISION RULES. This task is near-balanced: the larger coupling is under 1.5 times the smaller. On a near-balanced task in this menu, neither capped truncation is reliable: electric_x keep 3 cannot couple the ground state to its 4-link plaquette-flip partner, and magnetic_z keep 1 cannot move by one link flip. Rule 1: choose basis "single_plaquette", sp_branch "electric", keep null. Rule 2: never choose single_plaquette magnetic on a near-balanced task. Rule 3: never choose a smaller keep to save cost on a near-balanced task.

## What the material is not

- No First Principles ladder steps. No process steps of any kind. No claim testing, no counter-case prose, no bottleneck rule.
- Three rules, one mechanism, one named method. Total length: 538 characters.
