import Accounting

/-!
A checked strip certificate can be iterated an arbitrary number of times.
Time and fees are exact. The far tape may change, while the full marked head
and the near terminal tape are preserved.
-/
namespace Langton

open Seam

/-- Move every initial black site by k copies of (-2,-2), leaving
the head in place. The template and every extension end on the low side. -/
theorem pump (illegal : Nat → Nat) (c : Int) (n : Nat) (s : State)
    (h₀ : low c s.head = true)
    (h₁ : low c (run n s).head = true)
    (empty : ∀ p, height p < c+4 → s.tape p = false)
    (sync : crossings (c+4) n s = (crossings c n s).map pushHead)
    (k : Nat) :
    LeftAgree c (run (n + k * stripSteps c n s) (shiftSeed k s)) (run n s) ∧
    cost illegal (n + k * stripSteps c n s) (shiftSeed k s) =
      cost illegal n s + k * stripCost illegal c n s := by
  have aux (j : Nat) :
      ∃ m, m = n + j * stripSteps c n s ∧
        LeftAgree c (run m (shiftSeed j s)) (run n s) ∧
        cost illegal m (shiftSeed j s) = cost illegal n s + j * stripCost illegal c n s ∧
        visits (c+4) true m (shiftSeed j s) = visits (c+4) true n s := by
    induction j with
    | zero =>
      refine ⟨n, ?_⟩
      simp [zero_seed, LeftAgree]
    | succ j ih =>
      obtain ⟨m, time, last, amount, left⟩ := ih
      have right₀ : low (c+4) (shift (shiftSeed j s)).head = true :=
        (low_push c (shiftSeed j s).head).trans h₀
      have right₁ : low (c+4) (run m (shift (shiftSeed j s))).head = true := by
        rw [run_shift]
        exact (low_push c _).trans (by rw [last.1, h₁])
      have inner : crossings c m (shiftSeed j s) = crossings c n s := by
        rw [inner_crossings c m (shiftSeed j s), inner_crossings c n s, left]
      have align : crossings (c+4) n s =
          crossings (c+4) m (shift (shiftSeed j s)) := by
        rw [cross_shift, inner, sync]
      obtain ⟨m', doneEq, keep, add⟩ := splice (c+4) n m s (shift (shiftSeed j s))
        (low_mono h₀) right₀ (low_mono h₁) right₁ align
      rw [join_initial empty j] at doneEq keep add
      refine ⟨m', ?_, ?_, ?_, keep⟩
      · rw [insert_steps left keep add, time, Nat.succ_mul, Nat.add_assoc]
      · rw [doneEq]
        refine ⟨rfl, ?_⟩
        intro p hp
        have less : height p < c+4 := by omega
        simp [glue, less]
      · rw [insert_cost illegal left keep add, amount, Nat.succ_mul, Nat.add_assoc]
  obtain ⟨_, rfl, last, amount, _⟩ := aux k
  exact ⟨last, amount⟩

end Langton
