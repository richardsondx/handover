"""Eval 1 separation script: Laplacian probe on two 8-node graphs.

Case X: one 8-cycle (C8).
Case Y: two disconnected 4-cycles (two C4s).
Both have 8 nodes, 8 edges, and degree sequence [2, 2, 2, 2, 2, 2, 2, 2].
Standard degree audits cannot tell them apart.
The graph Laplacian probe separates them through lambda_2.
Expected: Case X lambda_2 = 2 - sqrt(2) (about 0.5858).
Expected: Case Y lambda_2 = 0.0.
Exit 0 only when the two lambda_2 values differ.
"""

import numpy as np


def cycle_adjacency(n):
    adj = np.zeros((n, n), dtype=float)
    for i in range(n):
        adj[i, (i + 1) % n] = 1.0
        adj[i, (i - 1) % n] = 1.0
    return adj


def laplacian_eigenvalues(adj):
    degree = np.diag(adj.sum(axis=1))
    lap = degree - adj
    values = np.linalg.eigvalsh(lap).tolist()
    return sorted(0.0 if abs(v) < 1e-9 else v for v in values)


def main():
    case_x = cycle_adjacency(8)
    c4 = cycle_adjacency(4)
    case_y = np.zeros((8, 8), dtype=float)
    case_y[:4, :4] = c4
    case_y[4:, 4:] = c4

    eig_x = laplacian_eigenvalues(case_x)
    eig_y = laplacian_eigenvalues(case_y)
    lambda2_x = eig_x[1]
    lambda2_y = eig_y[1]

    print("Case X eigenvalues: %s" % [round(v, 4) for v in eig_x])
    print("Case Y eigenvalues: %s" % [round(v, 4) for v in eig_y])
    print("Case X lambda_2: %.4f" % lambda2_x)
    print("Case Y lambda_2: %.4f" % lambda2_y)
    if abs(lambda2_x - lambda2_y) < 1e-9:
        print("SEPARATION: none, lambda_2 values are identical")
        raise SystemExit(1)
    print("SEPARATION: distinct, lambda_2 differs by %.4f" % abs(lambda2_x - lambda2_y))


if __name__ == "__main__":
    main()
