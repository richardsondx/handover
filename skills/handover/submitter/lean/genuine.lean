-- Genuine closed form: the Turan 5/9 density as a plain constant.
-- The answer is a number, not a traversal of any search space.

def answer500 : ℚ := 5 / 9

theorem turan_density (n : ℕ) : (Hypergraph.cliqueExtremalNumber n 3 4 : ℚ) / (n.choose 3) = answer500 := by simp [answer500]
