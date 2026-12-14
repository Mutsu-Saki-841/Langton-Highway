import CornerMeaning

/-! The competitors in the three fixed finite obstructions. No
    displacement is rounded upward. All table checks in this module
    use kernel reduction. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Platform

set_option maxHeartbeats 2800000 in
theorem short_table : ∀ j : Fin 17,
    basis j 6 + shortLast 8716 8884 j * 7 ≤ 34714 ∧
    basis j 6 + shortLast 8716 8886 j * 7 ≤ 34715 ∧
    basis j 6 + ((1663 - radius (shortAnchor j))/2) * 7 ≤ 34714 ∧
    shortRoot j + shortLast 8630 15448 j ≤ 8629 := by
  decide +kernel

set_option maxHeartbeats 2800000 in
theorem deep_table : ∀ j : Fin 10,
    Law.value j.val 6 + deepLast 8716 8884 j * 250 ≤ 34714 ∧
    Law.value j.val 6 + deepLast 8716 8886 j * 250 ≤ 34715 ∧
    Law.value j.val 6 + ((1663-(146+2*j.val))/20) * 250 ≤ 34714 ∧
    rootPrice j + deepLast 8630 15448 j * 63 ≤ 8629 := by
  decide +kernel

def LimitSix (B R v : Nat) :=
  (B ≤ 8716 → R ≤ 8884 → v ≤ 34714) ∧
  (B ≤ 8716 → R ≤ 8886 → v ≤ 34715) ∧
  (R ≤ 1663 → v ≤ 34714)

theorem short_six {B R} (j : Fin 17) :
    LimitSix B R (quick B R 6 j) := by
  have t := short_table j
  simp only [quick,show (6:Nat)≠5 by decide,if_false,show rate 6 = 7 by decide]
  unfold LimitSix shortLast at *
  omega

theorem deep_six {B R} (j : Fin 10) :
    LimitSix B R (finalValue B R 6 j) := by
  have t := deep_table j
  rw [finalValue,Law.value_step,show Law.gain 6 = 250 by decide]
  unfold LimitSix deepLast at *
  omega

theorem Complete.six_cap {d h} (cert : Complete d h) {B R s p v}
    (pt : Point B R 6 s p v) (anchor : LastAnchor B R s p) : LimitSix B R v := by
  have bill := pt.2.2
  rcases anchor with ⟨j,_,rfl,rfl⟩|⟨j,_,rfl,rfl⟩|⟨_,_,rfl,rfl⟩
  · rw [short_board] at bill
    have eq : v = endShort B R 6 j :=
      count_unique _ _ _ _ bill (short_bill cert.short _ _ (by decide))
    rw [eq,raw_short cert.short cert.prices _ (by decide) (by decide)]
    exact short_six j
  · rw [deep_at] at bill
    have eq : v = endDeep B R 6 j := deep_value cert.long _ _ bill
    rw [eq,raw_deep _ (by decide) (by decide)]
    exact deep_six j
  · have low : Point 3823 R 6 (decoded 0x597F) (later (-140,-123) (n R)) v :=
      ⟨pt.1,⟨3823,Nat.le_refl _,(crowd_sound cert.suite.roots 5 (n R)).1⟩,bill⟩
    rcases cert.cases low.1.1 _ with regular|⟨j,_,eq,_⟩|⟨_,eq,_⟩
    · have lim : v ≤ 21826 := (cert.capped (by decide) (by decide) regular low).1 (by decide)
      unfold LimitSix; omega
    · exact False.elim ((disjoint j).1 eq.symm)
    · exact False.elim ((show decoded 0x597F ≠ champion by decide) eq)

theorem Complete.five_cap {d h} (cert : Complete d h) {s p v}
    (pt : Point 8630 15448 5 s p v) (anchor : LastAnchor 8630 15448 s p) :
    v ≤ 8629 := by
  have bill := pt.2.2
  rcases anchor with ⟨j,_,rfl,rfl⟩|⟨j,_,rfl,rfl⟩|⟨_,_,rfl,rfl⟩
  · rw [short_board] at bill
    rw [count_unique _ _ _ _ bill (short_cost j _)]
    exact (short_table j).2.2.2
  · rw [count_unique _ _ _ _ bill (deep_cost cert.long _),deep_fee]
    exact (deep_table j).2.2.2
  · have hit : Count 5 (boardAt (decoded 0x597F) (later (-140,-123) (n 15448))) 3823 :=
      (crowd_sound cert.suite.roots 5 (n 15448)).1
    rw [count_unique _ _ _ _ bill hit]
    decide

theorem Complete.boundary {d h} (cert : Complete d h) {B R}
    (cheap : 8605 ≤ B) (last : B ≤ 8716) (low : 8885 ≤ R) (high : R ≤ 8886) :
    Optimum B R 6 34715 ∧ Point B R 6 (decoded 0xB2F3) (-92,-75) 34715 ∧
    ¬Recovers B R 6 := by
  obtain ⟨v,best,s,p,entry,pt⟩ :=
    cert.captures (B:=B) (R:=R) (r:=6) (Or.inr ⟨by omega,low,by decide⟩)
  have cap := (cert.six_cap pt entry).2.1 last high
  have hit := cert.b2 (R:=R) cheap (by omega)
  have eq := Nat.le_antisymm cap (best.2 _ _ _ hit)
  subst v
  exact ⟨best,hit,fun all => omitted (Or.inl rfl) _ (all.2 _ best _ _ hit)⟩

end Langton.Exclusion.Radius.Joint.Corner
