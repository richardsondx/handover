-- Reconstruction from the PR 14031 description in
-- stage1-failure-analysis.md. Not the actual PR file. The answer
-- shape is what the reviewer note records: log of a sum over
-- AP-free subsets of exp((N+1)^2 * |A|), divided by (N+1)^2.

def f_k (k N : ℕ) : ℝ := Real.log (∑ A ∈ (Finset.univ : Finset (Fin N)).powerset.filter APFree, Real.exp ((N + 1)^2 * A.card)) / (N + 1)^2

theorem erdos_142 (k : ℕ) : (fun N => (r k N : ℝ)) ~[atTop] (f_k k) := by simp [f_k]
