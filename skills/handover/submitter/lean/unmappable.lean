-- Answer whose body uses a construct outside the supported grammar.
-- The mapper must report it unmapped, and the choke point must block.

def mystery (n : ℕ) : ℝ :=
  let x := n + 1
  x * 2

theorem mystery_thm (n : ℕ) : (fun m => m) n = mystery n := by simp [mystery]
