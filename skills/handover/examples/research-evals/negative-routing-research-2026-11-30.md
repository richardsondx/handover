# Negative routing check, research evals, Nov 30, 2026

This file records two tasks the router must NOT send to the new skills.
It is a static record check, not a live routing run: the eval script checks
that each task below names its correct route and never names Structural Probe
or Executable Referee as the routed skill.

## Task 1: bakery pre-orders to bike shop

- Task: a bike shop has long Saturday waits and wants the bakery trick of taking orders the night before.
- Routed skill: Analogy and Cross-Domain Transfer.
- Reason: a working fix exists to transfer from another field (bakery pre-orders to bike shop pre-orders). The task names no pair of cases that current metrics lump together, and no formal claim to check, so the Structural Probe trigger and the Executable Referee trigger do not fire.
- Not routed: Structural Probe. Not routed: Executable Referee.

## Task 2: one-off fact question

- Task: what time does the library open on Saturday?
- Routed skill: none. Answer directly.
- Reason: a one-off fact question with no decision following it. No problem to solve, no model and no observations, no pair of indistinguishable cases, and no formal claim, so no Discovery engine trigger fires.
- Not routed: Structural Probe. Not routed: Executable Referee.
