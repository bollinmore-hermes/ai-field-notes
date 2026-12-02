theorem add_zero_demo (n : Nat) : n + 0 = n := by
  rfl
#print axioms add_zero_demo

theorem unchecked_demo : False := by
  sorry
#print axioms unchecked_demo

example : (1 : Nat) = 2 := by
  decide
