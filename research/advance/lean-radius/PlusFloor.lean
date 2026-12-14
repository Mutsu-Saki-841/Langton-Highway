import PlusLower

/-! The optimal lower constant is 67911/20 for positive radii,
    attained precisely at the last radius of each eventual N₅ plateau.
    Including the degenerate radius zero changes it to 3012. -/

namespace Langton.Exclusion.Radius.Plus
open Law

def Bottom (R r : Nat) : Prop :=
  r = 5 ∧ 1644 ≤ R ∧ R = 183+20*index R

theorem below_lane (ok : Evidence) (unit : unitCase) {R r v : Nat}
    (small : R < 164) (pos : 1 ≤ R) (lo : 5 ≤ r) (win : Maximum R (Count r) v) :
    67911 + centre R r < 20*v := by
  have mem : Placement R (decoded 0xEDB2) (1,0) := ⟨decoded_ok (by decide),pos⟩
  obtain ⟨f,g,h⟩ := one_witness unit
  by_cases wide : 10 ≤ r
  · have := lower_count ok win mem wide h
    have := centre_small (R:=R) lo
    omega
  by_cases five : r = 5
  · subst r
    have := win.2 _ _ mem _ f
    rw [centre,show growth 5 = 63 by decide]
    omega
  · have := lower_count ok win mem (by omega) g
    have cap := Nat.mul_le_mul_right R ((core_bounds lo (show r ≤ 104 by omega)).2.2.1
      (by omega))
    rw [centre,growth_short (by omega)]
    omega

theorem above_lane (ok : Evidence) (test : Rivals) {R r v : Nat}
    (large : 164 ≤ R) (lo : 5 ≤ r) (win : Maximum R (Count r) v) :
    67911 + centre R r ≤ 20*v ∧ (67911 + centre R r = 20*v ↔ Bottom R r) := by
  by_cases five : r = 5
  · subst r
    rw [centre,show growth 5 = 63 by decide]
    by_cases late : 1644 ≤ R
    · have turn : threshold 5 ≤ R := late
      have result := (ok.short_unique (by omega) (by decide) (by decide) turn).maximum
        (count_unique _)
      have eq := win.unique result
      rw [top_narrow _ (by decide) (by decide),show Law.intercept 9 5 = 3992 by decide,
        show gain 5 = 63 by decide] at eq
      unfold Bottom index at *
      omega
    · have lower := win.2 _ _ (rival_member (by omega) 5) _ (test.reaches (by decide) (by decide))
      rw [show peak 5 = 8630 by decide] at lower
      unfold Bottom
      omega
  · have lower := win.2 _ _ (winner_mem R large) _ (ok.long.champion_count _ _)
    have strong := top_lower (q:=index R) (R:=R) (r:=r)
      (by unfold index; omega) (by omega)
    unfold Bottom; omega

theorem floor_pos (ok : Evidence) (test : Rivals) (unit : unitCase) {R r v : Nat}
    (pos : 1 ≤ R) (lo : 5 ≤ r) (win : Maximum R (Count r) v) :
    67911 + centre R r ≤ 20*v ∧ (67911 + centre R r = 20*v ↔ Bottom R r) := by
  by_cases large : 164 ≤ R
  · exact above_lane ok test large lo win
  · have := below_lane ok unit (by omega) pos lo win
    unfold Bottom; omega

theorem floor_all (ok : Evidence) (test : Rivals) (unit : unitCase) (zero : ZeroChecks)
    {R r v : Nat} (lo : 5 ≤ r) (win : Maximum R (Count r) v) :
    60240 + centre R r ≤ 20*v ∧
      (60240 + centre R r = 20*v ↔ R=0 ∧ r=5) := by
  by_cases init : R=0
  · subst R
    rw [show centre 0 r = 0 by simp [centre]]
    obtain ⟨best,six⟩ := zero_win zero
    by_cases five : r=5
    · subst r
      rw [win.unique (best.maximum (count_unique _))]; decide
    · have := lower_count ok win best.member (by omega) six
      omega
  · have := (floor_pos ok test unit (by omega) lo win).1
    omega

end Langton.Exclusion.Radius.Plus
