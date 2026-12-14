import RadiusThresholds
import PlusExamples

/-! Integer scaling avoids rounding conventions. The asymptotic
    centre is growth(r) R/20 + 4 min(r,52R) at every length r ≥ 5. -/

namespace Langton.Exclusion.Radius.Plus
open Law Motif

def growth (r : Nat) : Nat := gain (min r 104)

def centre (R r : Nat) : Nat := growth r * R + 80*min r (52*R)

theorem growth_short {r : Nat} (h : r ≤ 104) : growth r = gain r :=
  congrArg gain (Nat.min_eq_left h)

theorem growth_wide {r : Nat} (h : 104 ≤ r) : growth r = 2752 := by
  rw [growth,Nat.min_eq_right h]; decide

set_option maxHeartbeats 4000000 in
theorem core_table : ∀ i : Fin 100, let r := i.val+5
    gain r ≤ 2752 ∧ (22 ≤ r → 2434 ≤ gain r) ∧ (r < 10 → gain r ≤ 1096) ∧
    Law.intercept 9 r ≤ 153468 ∧
    (6 ≤ r → 67911 + gain r * 183 + 80*r < 20*Law.intercept 9 r) := by
  decide +kernel

theorem core_bounds {r : Nat} (lo : 5 ≤ r) (hi : r ≤ 104) :
    gain r ≤ 2752 ∧ (22 ≤ r → 2434 ≤ gain r) ∧ (r < 10 → gain r ≤ 1096) ∧
    Law.intercept 9 r ≤ 153468 ∧
    (6 ≤ r → 67911 + gain r * 183 + 80*r < 20*Law.intercept 9 r) := by
  have z := core_table ⟨r-5,by omega⟩
  dsimp only at z; rwa [Nat.sub_add_cancel lo] at z

theorem large_growth {r : Nat} (lo : 22 ≤ r) : 2434 ≤ growth r := by
  by_cases hi : r ≤ 104
  · rw [growth_short hi]; exact (core_bounds (by omega) hi).2.1 lo
  · rw [growth_wide (by omega)]; decide

theorem centre_large {r R : Nat} (lo : 22 ≤ r) :
    2434*R + 80*min r (52*R) ≤ centre R r :=
  Nat.add_le_add_right (Nat.mul_le_mul_right _ (large_growth lo)) _

theorem centre_small {r R : Nat} (lo : 5 ≤ r) : centre R r ≤ 6912 * R := by
  have up : growth r ≤ 2752 := by
    by_cases hi : r ≤ 104
    · rw [growth_short hi]; exact (core_bounds lo hi).1
    · rw [growth_wide (by omega)]; decide
  have := Nat.mul_le_mul_right R up
  unfold centre; omega

theorem centre_mono {r R n : Nat} (h : n ≤ R) :
    centre n r ≤ centre R r := by
  have := Nat.mul_le_mul_left (growth r) h
  unfold centre; omega

theorem centre_strict {r R n : Nat} (lo : 22 ≤ r) (h : n < R) :
    centre n r < centre R r := by
  have pos := large_growth lo
  have := Nat.mul_lt_mul_of_pos_left h (show 0 < growth r by omega)
  unfold centre; omega

theorem product (r q : Nat) :
    gain r * (20*q) = 20*(q * gain r) := by rw [Nat.mul_left_comm,Nat.mul_comm (gain r) q]

theorem top_upper {R q r : Nat} (room : 20*q ≤ R) (lo : 5 ≤ r) :
    20 * top q r < 6003676 + centre R r := by
  by_cases hi : r ≤ 104
  · rw [top_narrow q lo hi,centre,growth_short hi]
    have bound := (core_bounds lo hi).2.2.2.1
    have cap := Nat.mul_le_mul_left (gain r) room
    rw [product] at cap
    omega
  · rw [top_wide q (by omega),centre,growth_wide (by omega),topTime]
    omega

theorem top_lower {R q r : Nat} (room : R ≤ 183+20*q) (lo : 6 ≤ r) :
    67911 + centre R r < 20 * top q r := by
  by_cases hi : r ≤ 104
  · rw [top_narrow q (by omega) hi,centre,growth_short hi]
    have bound := (core_bounds (by omega) hi).2.2.2.2 lo
    have cap := Nat.mul_le_mul_left (gain r) room
    rw [Nat.mul_add,product] at cap
    omega
  · rw [top_wide q (by omega),centre,growth_wide (by omega),topTime]
    omega

end Langton.Exclusion.Radius.Plus
