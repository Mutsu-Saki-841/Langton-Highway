import PlatformPrices

/-! Sufficient rectangles. At small radii a long-family witness
    excludes the ordinary envelope, at large radii a short-family
    witness or the six-run endpoint does. -/

namespace Langton.Exclusion.Radius.Joint.Platform
open Curves Motif

def Region (B R r : Nat) :=
  3823 ≤ B ∧ 1664 ≤ R ∧ 5 ≤ r ∧
    (8717 ≤ B ∨ 72589 ≤ r ∨ (r=5 ∧ 8631 ≤ B ∧ 1930 ≤ R) ∨
      (6 ≤ r ∧ 5349 ≤ B ∧ 8887 ≤ R) ∨ (11 ≤ r ∧ 7221 ≤ R))

def ValueRegion (B R r : Nat) :=
  Region B R r ∨ (6 ≤ r ∧ 5348 ≤ B ∧ 8885 ≤ R) ∨
    (r=5 ∧ 3823 ≤ B ∧ 15449 ≤ R)

theorem below_104 {s p v r} (ordinary : Ordinary s p) (actual : Count r (boardAt s p) v)
    (lo : 5 ≤ r) (hi : r ≤ 104) : v ≤ peak r ∨ (22 ≤ r ∧ v ≤ 320904) := by
  obtain ⟨e,std,_,small,prof⟩ := ordinary.1
  rw [actual.eq std]
  by_cases narrow : r ≤ 21
  · exact Or.inl (small _ lo narrow)
  have t := tiers prof (r:=r) (by omega)
  right; omega

theorem below_deep {s p v r} (ok : Law.LongChecked)
    (ordinary : Ordinary s p) (actual : Count r (boardAt s p) v)
    (lo : 5 ≤ r) (hi : r ≤ 72588) : v < Law.top 75 r := by
  obtain ⟨e,std,_,small,prof⟩ := ordinary.1
  rw [actual.eq std]
  by_cases narrow : r ≤ 21
  · exact Nat.lt_of_le_of_lt (small _ lo narrow) (Law.peak_margin lo narrow (by decide))
  by_cases middle : r ≤ 104
  · exact first_part ok prof (by decide) (by omega) middle
  rw [narrow_long (by omega) hi]
  have t := tiers prof (r:=r) (by omega)
  omega

theorem six_huge {r R : Nat} (space : 7221 ≤ R) (hi : r ≤ 72588) :
    Y (n R) r = 149078+6*r := by
  unfold Y n; omega

theorem joint_slope {u r R : Nat} (space : 7221 ≤ R)
    (lo : 105 ≤ r) (hi : r ≤ 72588) (bill : Early.Ticket u (min r (52*R))) :
    u < shortValue 4 3538 r ∨ u < Y (n R) r := by
  rw [narrow_short lo hi,six_huge space hi]
  unfold Early.Ticket cap at bill
  omega

theorem lower_offer {B R r s p v u} (got : Reached B R r s p u) (low : v < u)
    (t : Shape) (q : Site) : Reached B R r t q v := by
  obtain ⟨z,seen,le⟩ := got.under
  exact Or.inr ⟨z,seen,by omega⟩

theorem Checks.costly (ok : Checks) {B R r s p u}
    (paid : 8717 ≤ B) (space : 1664 ≤ R) (lo : 5 ≤ r) (hi : r ≤ 72588)
    (form : Ordinary s p) (pt : Point B R r s p u) : Reached B R r s p u := by
  have entry := placed ok.base.long (Law.win 75) r (B:=B) (R:=R)
    (by exact Nat.le_trans (by decide) paid) (by exact Nat.le_trans (by decide) space)
  have got := lift_deep ok.base.long lo entry ⟨_,rfl,rfl⟩
  exact lower_offer got (below_deep ok.base.long form pt.2.2 lo hi) _ _

theorem Checks.fifth (ok : Checks) {B R s p u} (paid : 8631 ≤ B) (space : 1930 ≤ R)
    (form : Ordinary s p) (pt : Point B R 5 s p u) : Reached B R 5 s p u := by
  have entry := placed ok.base.long 892 5 (B:=B) (R:=R)
    (by exact Nat.le_trans (by decide) paid) (by exact Nat.le_trans (by decide) space)
  have got := lift_deep ok.base.long (by decide) entry ⟨_,rfl,rfl⟩
  have upper := below_104 form pt.2.2 (by decide) (by decide)
  have lt : peak 5 < Law.price 892 5 := by decide
  exact lower_offer got (by omega) _ _

theorem Checks.stop (ok : Checks) (data : Prices) {B R r s p u}
    (paid : 5349 ≤ B) (space : 8887 ≤ R) (lo : 6 ≤ r) (hi : r ≤ 10)
    (form : Ordinary s p) (pt : Point B R r s p u) : Reached B R r s p u := by
  have entry := short_hit ok.profiles 6 4373 (B:=B) (R:=R) (r:=r)
    (by exact Nat.le_trans (by decide) paid) (by exact Nat.le_trans (by decide) space) (by omega)
  have got := lift_short ok.profiles (by omega) entry ⟨_,_,rfl,rfl⟩
  have upper := below_104 form pt.2.2 (by omega) (by omega)
  have lt := (small_six data lo hi).2
  exact lower_offer got (by omega) _ _

theorem Checks.medium (ok : Checks) {B R r s p u}
    (paid : 3823 ≤ B) (space : 7221 ≤ R) (lo : 11 ≤ r) (hi : r ≤ 72588)
    (form : Ordinary s p) (pt : Point B R r s p u) : Reached B R r s p u := by
  have entry := short_hit ok.profiles 4 3538 (B:=B) (R:=R) (r:=r)
    (by exact Nat.le_trans (by decide) paid) (by exact Nat.le_trans (by decide) space) (by omega)
  have got := lift_short ok.profiles (by omega) entry ⟨_,_,rfl,rfl⟩
  by_cases thin : r ≤ 104
  · have upper := below_104 form pt.2.2 (by omega) thin
    by_cases before : r ≤ 21
    · have lt := positive_medium lo before
      exact lower_offer got (by omega) _ _
    · have lt := large_medium (by omega) thin
      have vanish : peak r = 0 := by
        have missing : limits[r]? = none :=
          List.getElem?_eq_none (by rw [show limits.length=22 by decide]; omega)
        rw [peak,missing]; rfl
      exact lower_offer got (by omega) _ _
  · rcases form.2 with small|ray
    · have bill := small R r pt.1.2 (by omega) u pt.2.2
      rcases joint_slope space (by omega) hi bill with lt|lt
      · exact lower_offer got lt _ _
      · exact Or.inr ⟨_,score_iff.mpr (Or.inr (Or.inr ⟨by omega,rfl⟩)),lt⟩
    · exact lift_six ok.curves (by omega) pt ray

theorem Checks.reach (ok : Checks) (data : Prices) {B R r s p u}
    (zone : Region B R r) (pt : Point B R r s p u) : Reached B R r s p u := by
  obtain ⟨paid,space,lo,cases⟩ := zone
  by_cases large : 72589 ≤ r
  · exact ok.wide space large pt
  rcases ok.cases pt.1.1 p with form|short|long
  · by_cases high : 8717 ≤ B
    · exact ok.costly high space lo (by omega) form pt
    by_cases first : r=5
    · subst r
      exact ok.fifth (by omega) (by omega) form pt
    by_cases after : 11 ≤ r
    · exact ok.medium paid (by omega) after (by omega) form pt
    · exact ok.stop data (by omega) (by omega) (by omega) (by omega) form pt
  · exact lift_short ok.profiles lo pt short
  · exact lift_deep ok.base.long lo pt long

end Langton.Exclusion.Radius.Joint.Platform
