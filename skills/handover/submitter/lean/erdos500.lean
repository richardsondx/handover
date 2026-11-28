-- Reconstruction from the PR 12914 description in
-- stage1-failure-analysis.md. Not the actual PR file. The answer
-- shape is what the reviewer note records: an inclusion-exclusion
-- sum over all subsets of the 4-sets of Fin n.

def K4Count.value (n : ℕ) : ℤ := ∑ S ∈ (Finset.univ : Finset (Fin n)).powerset, (-1)^S.card * (if K4Free S then 1 else 0)

theorem erdos_500 : (fun n => Hypergraph.cliqueExtremalNumber n 3 4) = K4Count.value := by simp [K4Count.value]
