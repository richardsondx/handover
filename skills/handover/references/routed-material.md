# Routed material: stay silent on clear tasks, send rules on ambiguous ones

This reference is part of the Handover skill. It adds one routing rule for added material. It changes no safety rule.

## The finding

- Process material, such as the First Principles ladder, drifts choices on tasks where two methods compete closely.
- Short decision rules do not drift choices in the same way. A rule names one method, one mechanism, and one ban.
- On clear tasks, added material can only move a choice that already works. Silence costs nothing there.
- So Handover routes material by task type. Clear tasks get no added material. Ambiguous tasks get short decision rules, never process steps.

## The ambiguity signal, stated exactly as tested

A task is ambiguous when at least two of these three signals hold:

- Signal 1, near balance: two or more competing methods or answers score within a pre-set margin of each other, and no method dominates. In the tested family, near balance means the larger coupling is at most 1.5 times the smaller.
- Signal 2, no dominant default: the plain default choice for this task type does not solve the task, checked before any proposer runs.
- Signal 3, conflicting signals: exactly 1 of the menu methods solves the task, so the easy regime reading and the scarcity of a working method point to different choices.

A task is clear when fewer than two signals hold. The class is fixed before any outcome is seen. No task changes class after results land.

## What fires, and what stays silent

- Signal fires: the brief adds the routed decision rules for that family, verbatim, and nothing else.
- Signal does not fire: the brief is the silent baseline brief, word for word. No rules, no ladder, no commentary about the routing.

## The tested instance, verbatim

The material below is the exact block tested on Dec 5, 2026, in the Heureka estimation family (Z2 lattice gauge theory, 2 by 2 periodic lattice, cost cap 100 states, menu of 8 methods). It is an instance of the pattern, proven for this family only:

ROUTED DECISION RULES. This task is near-balanced: the larger coupling is under 1.5 times the smaller. On a near-balanced task in this menu, neither capped truncation is reliable: electric_x keep 3 cannot couple the ground state to its 4-link plaquette-flip partner, and magnetic_z keep 1 cannot move by one link flip. Rule 1: choose basis "single_plaquette", sp_branch "electric", keep null. Rule 2: never choose single_plaquette magnetic on a near-balanced task. Rule 3: never choose a smaller keep to save cost on a near-balanced task.

A new family needs its own rules, written from that family's graded failure facts, and its own fresh test. This instance does not transfer by analogy.

## Proof

- Test set, fresh seeds 22002 to 22076: silent baseline 10 of 20, router 20 of 20. Ambiguous stratum: baseline 0 of 10, router 10 of 10. Clear stratum: 10 of 10 both arms. Discordant pairs: 10 wins, 0 losses.
- Confirmation set, fresh seeds 23000 to 23145, material unchanged: silent baseline 10 of 20, router 20 of 20. Same stratum split. Discordant pairs: 10 wins, 0 losses.
- A fresh judge re-graded every call in both sets and confirmed every count.
- Full record: docs/runs/steward-router-ambiguous-v1-2026-12-05/

## Limits

- One engine, one task family. The proof covers the Heureka estimation menu only.
- Every ambiguous task in both sets had exactly one solving method, and it was the method the rule names.
- The clear stratum in both sets was deep-electric only. No deep-magnetic clear task exists in this menu.
- Contrast with Stage 2 of the same program: routed ladder prose scored 15 of 20 against silent 16 of 20 on its fresh set. Routing alone did not win. The rules inside the route did.
