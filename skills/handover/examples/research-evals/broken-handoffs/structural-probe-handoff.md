# Structural Probe handoff, DELIBERATELY BROKEN, Nov 30, 2026

This file must fail scripts/check-handover.sh.
Fault: one handoff field is missing from the record below.

Run: research-evals, eval 1, structural-probe blind task.
Skill: Structural Probe, as written in skills/structural-probe/SKILL.md.

## Handoff record (Step 6, one field missing)

- Obstruction and pair: Two 8-node server networks (Case X: one 8-cycle ring; Case Y: two disconnected 4-node cycles) share node count 8, edge count 8, and degree sequence [2, 2, 2, 2, 2, 2, 2, 2]. Standard local degree audits cannot tell them apart.
- External probe: Graph Laplacian heat-diffusion operator L = D - A from spectral physics, rigid to global connectivity because heat flow must cross every path to reach equilibrium.
- Dictionary: Physical temperature field to scalar load value per server node, holds. Heat conduction rate along rod to edge coupling between adjacent servers, holds. Steady-state equilibrium to nullspace of L (L * u = 0), holds. Unique constant equilibrium (single connected body) to one-dimensional nullspace, fails on Case Y.
- Toy separation test: Local Python/NumPy script scripts/eval1_separation.py. Prediction: Case X lambda_2 above 0 (exact value 2 - sqrt(2), about 0.5858); Case Y lambda_2 = 0.0. Observation: Case X lambda_2 = 0.5858; Case Y lambda_2 = 0.0. Result: separates.
- Falsification risk: Cospectral non-isomorphic graphs share the exact same Laplacian spectrum, so lambda_2 alone cannot separate all topologies; finer eigenvector or nonlinear probes are needed for cospectral pairs.
- Score: 1 separated pair out of 1 pair tested.
