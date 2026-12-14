import RadiusFormula

/-! Numerical margins for the finite regime. These comparisons use
    plain reduction, independently of all trajectory computations. -/

namespace Langton.Exclusion.Radius.Law

set_option maxHeartbeats 24000000 in
set_option maxRecDepth 8192 in
theorem long_table : ∀ i : Fin 100,
    0 < gain (i.val+5) ∧ ∀ j : Fin 9,
      intercept j.val (i.val+5) + gain (i.val+5) < intercept 9 (i.val+5) := by
  decide +kernel

theorem long_margin {r : Nat} (lo : 5 ≤ r) (hi : r ≤ 104) :
    0 < gain r ∧ ∀ j, j < 9 → intercept j r + gain r < intercept 9 r := by
  have z := long_table ⟨r-5,by omega⟩
  dsimp only at z
  rw [Nat.sub_add_cancel lo] at z
  exact ⟨z.1,fun j hj => z.2 ⟨j,hj⟩⟩

theorem short_table : ∀ i : Fin 12,
    shortBound (i.val+5) + 371 * shortGain (i.val+5) <
      intercept 9 (i.val+5) + 35 * gain (i.val+5) ∧
    10 * shortGain (i.val+5) ≤ gain (i.val+5) := by
  decide +kernel

theorem short_margin {r q n : Nat} (lo : 5 ≤ r) (hi : r ≤ 16) (large : 35 ≤ q)
    (size : n ≤ 21 + 10*q) :
    shortBound r + n * shortGain r < top q r := by
  have z := short_table ⟨r-5,by omega⟩
  dsimp only at z
  rw [Nat.sub_add_cancel lo] at z
  have cap := Nat.mul_le_mul_right (shortGain r) size
  have slope := Nat.mul_le_mul_left (q-35) z.2
  rw [show 21+10*q = 371+(q-35)*10 by omega,Nat.add_mul,Nat.mul_assoc] at cap
  rw [top_narrow q lo (by omega)]
  have sum : q*gain r = 35*gain r + (q-35)*gain r := by
    rw [←Nat.add_mul,show 35+(q-35)=q by omega]
  omega

theorem peak_table : ∀ i : Fin 17,
    peak (i.val+5) < intercept 9 (i.val+5) + 75*gain (i.val+5) := by
  decide +kernel

theorem peak_margin {r q : Nat} (lo : 5 ≤ r) (hi : r ≤ 21) (large : 75 ≤ q) :
    peak r < top q r := by
  have z := peak_table ⟨r-5,by omega⟩
  dsimp only at z
  rw [Nat.sub_add_cancel lo] at z
  rw [top_narrow q lo (by omega)]
  exact Nat.lt_of_lt_of_le z (Nat.add_le_add_left (Nat.mul_le_mul_right _ large) _)

end Langton.Exclusion.Radius.Law
