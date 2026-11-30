# Structural Probe handoff, research eval 1, Nov 30, 2026

Run: research-evals, eval 1, structural-probe blind task.
Skill: Structural Probe, as written in skills/structural-probe/SKILL.md.
Guard: full use. Reason: the framing decides what invariant gets built next, so the step is high impact.

## Handoff record (Step 6, all seven fields)

- Obstruction and pair: Two 8-node server networks (Case X: one 8-cycle ring; Case Y: two disconnected 4-node cycles) share node count 8, edge count 8, and degree sequence [2, 2, 2, 2, 2, 2, 2, 2]. Standard local degree audits cannot tell them apart.
- External probe: Graph Laplacian heat-diffusion operator L = D - A from spectral physics, rigid to global connectivity because heat flow must cross every path to reach equilibrium.
- Dictionary: Physical temperature field to scalar load value per server node, holds. Heat conduction rate along rod to edge coupling between adjacent servers, holds. Steady-state equilibrium to nullspace of L (L * u = 0), holds. Unique constant equilibrium (single connected body) to one-dimensional nullspace, fails on Case Y.
- Breakdown signal: On Case Y, the equilibrium solver hits a singularity (L has rank 6 instead of 7; the second smallest eigenvalue lambda_2 = 0). Standard reaction (forbidden): add regularization L + eps*I to hide the blow-up. Hidden structure hypothesis: the multiplicity of the zero-eigenvalue breakdown directly counts disconnected islands, and a small nonzero lambda_2 measures the worst-case bottleneck cut.
- Toy separation test: Local Python/NumPy script scripts/eval1_separation.py. Prediction: Case X lambda_2 above 0 (exact value 2 - sqrt(2), about 0.5858); Case Y lambda_2 = 0.0. Observation: Case X eigenvalues [0.0, 0.5858, 0.5858, 2.0, 2.0, 3.4142, 3.4142, 4.0] (lambda_2 = 0.5858); Case Y eigenvalues [0.0, 0.0, 2.0, 2.0, 2.0, 2.0, 4.0, 4.0] (lambda_2 = 0.0). Result: separates.
- Falsification risk: Cospectral non-isomorphic graphs share the exact same Laplacian spectrum, so lambda_2 alone cannot separate all topologies; finer eigenvector or nonlinear probes are needed for cospectral pairs.
- Score: 1 separated pair out of 1 pair tested.
