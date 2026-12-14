import Standard

/-!
Cyclic primitivity of the standard word, independently of the ant.
A shift that preserves the first twelve letters must be 0 modulo 104.
-/
namespace Langton.Blank

set_option maxHeartbeats 1000000 in
private theorem prefix_unique :
    ∀ p : Fin 104, (∀ j : Fin 12, letter (j.val+p.val) = letter j.val) → p.val = 0 := by
  decide

theorem same_residue (a b : Nat) (h : a%104 = b%104) : letter a = letter b := by
  unfold letter
  rw [h]

/-- Every cyclic period is a multiple of 104. This includes the zero shift. -/
theorem period_iff (p : Nat) :
    (∀ t : Nat, letter (t+p) = letter t) ↔ 104 ∣ p := by
  constructor
  · intro h
    apply Nat.dvd_of_mod_eq_zero
    apply prefix_unique ⟨p%104,by omega⟩
    intro j
    exact (same_residue _ (j.val+p) (Nat.add_mod_mod _ _ _)).trans (h _)
  · intro h t
    obtain ⟨k,rfl⟩ := h
    exact same_residue _ _ (by omega)

/-- A positive period of the infinite word beginning in any phase
must be at least 104. -/
theorem primitive :
    (∀ t, letter (t+104) = letter t) ∧
    ∀ p : Nat, 0 < p → (∀ t, letter (t+p) = letter t) → 104 ≤ p :=
  ⟨letter_period, fun p hp h => Nat.le_of_dvd hp ((period_iff p).mp h)⟩

theorem phase_iff (a b : Nat) :
    (∀ t : Nat, letter (a+t) = letter (b+t)) ↔ a%104 = b%104 := by
  constructor
  · intro h
    have hp : 104 ∣ b + 103*a := by
      apply (period_iff _).mp
      intro t
      rw [show t + (b + 103*a) = b + (103*a + t) by omega,← h]
      exact same_residue _ _ (by omega)
    omega
  · intro h t
    exact same_residue _ _ (by omega)

end Langton.Blank
