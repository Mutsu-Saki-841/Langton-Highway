import PlatformEnds

/-! Each retained score has a physical witness. Every earlier
    short or deep index loses strictly. The six-run ray keeps
    exactly the earlier indices on its horizontal segment. -/

namespace Langton.Exclusion.Radius.Joint.Platform
open Curves

def Reached (B R r : Nat) (s : Shape) (p : Site) (v : Nat) :=
  Listed B R r s p v ∨ ∃ u ∈ scores B R r, v < u

theorem Reached.under {B R r v s p} (h : Reached B R r s p v) :
    ∃ u ∈ scores B R r, v ≤ u := by
  rcases h with hit|⟨u,seen,higher⟩
  · exact ⟨v,listed_values.mp ⟨_,_,hit⟩,Nat.le_refl _⟩
  · exact ⟨u,seen,Nat.le_of_lt higher⟩

theorem Checks.realized (ok : Checks) {B R r s p u} (paid : 3823 ≤ B)
    (room : 1664 ≤ R) (lo : 5 ≤ r) (hit : Listed B R r s p u) :
    Point B R r s p u := by
  rcases hit with ⟨j,rfl,rfl,rfl⟩ | ⟨j,cost,rfl,rfl,rfl⟩ |
    ⟨late,rfl,rfl,k,pos,rfl,equal⟩
  · have first := (short_data j).2.2.2.2.2.1
    have small := (short_data j).2.2.1
    exact short_hit ok.profiles j (shortLast B R j)
      (by unfold shortLast; omega) (by unfold shortLast; omega) lo
  · apply placed ok.base.long
    · rw [deep_fee]
      unfold deepLast; omega
    · unfold deepLast; omega
  · rw [←(six_same pos).mpr equal]
    exact ok.sixth paid (by unfold n at pos; omega) late

theorem Checks.indexed (ok : Checks) {B R r v} (paid : 3823 ≤ B)
    (room : 1664 ≤ R) (lo : 5 ≤ r) (hit : v ∈ scores B R r) :
    ∃ s p, Point B R r s p v := by
  obtain ⟨s,p,pos⟩ := listed_values.mpr hit
  exact ⟨_,_,ok.realized paid room lo pos⟩

theorem lift_short (ok : ShortProfiles) {B R r s p u} (lo : 5 ≤ r)
    (pt : Point B R r s p u) (seed : ShortPlace s p) : Reached B R r s p u := by
  obtain ⟨j,k,rfl,rfl⟩ := seed
  obtain ⟨⟨_,room⟩,⟨f,low,paid⟩,bill⟩ := pt
  rw [short_board] at paid bill
  rw [short_distance] at room
  have eq := count_unique _ _ _ _ paid (short_cost j k)
  have final := count_unique _ _ _ _ bill (short_bill ok j k lo)
  have le : k ≤ shortLast B R j := by unfold shortLast; omega
  rcases Nat.eq_or_lt_of_le le with hit|below
  · rw [hit] at final ⊢
    exact Or.inl (Or.inl ⟨j,rfl,rfl,final⟩)
  · exact Or.inr ⟨_,score_iff.mpr (Or.inl ⟨j,rfl⟩),by
      rw [final]; exact short_strictly j lo below⟩

theorem lift_deep (ok : Law.LongChecked) {B R r s p u} (lo : 5 ≤ r)
    (pt : Point B R r s p u) (seed : DeepPlace s p) : Reached B R r s p u := by
  obtain ⟨a,rfl,rfl⟩ := seed
  obtain ⟨j,k,rfl⟩ := Law.decompose a
  obtain ⟨⟨_,room⟩,⟨f,low,paid⟩,bill⟩ := pt
  have eq := count_unique _ _ _ _ paid (deep_cost ok _)
  rw [deep_fee] at eq
  rw [deep_radius] at room
  rw [deep_at] at bill
  have final := deep_value ok _ _ bill
  have cost : rootPrice j ≤ B := by omega
  have le : k ≤ deepLast B R j := by unfold deepLast; omega
  rcases Nat.eq_or_lt_of_le le with hit|below
  · rw [hit] at final ⊢
    exact Or.inl (Or.inr (Or.inl ⟨j,cost,rfl,rfl,final⟩))
  · exact Or.inr ⟨_,score_iff.mpr (Or.inr (Or.inl ⟨j,cost,rfl⟩)),by
      rw [final]; exact deep_strictly j lo below⟩

theorem lift_six (ok : Curves.Certified) {B R r s p u} (wide : 105 ≤ r)
    (pt : Point B R r s p u) (seed : Early.Ray s p) : Reached B R r s p u := by
  obtain ⟨rfl,k,rfl⟩ := seed
  have le := six_index pt.1.2
  have eq := Curves.six ok k wide pt.2.2
  have top := Y_mono le r
  rcases Nat.eq_or_lt_of_le top with hit|lose
  · exact Or.inl (Or.inr (Or.inr ⟨wide,eq.trans hit,rfl,k,le,rfl,(six_same le).mp hit⟩))
  · exact Or.inr ⟨_,score_iff.mpr (Or.inr (Or.inr ⟨wide,rfl⟩)),by omega⟩

theorem Checks.wide (ok : Checks) {B R r s p u} (room : 1664 ≤ R)
    (late : 72589 ≤ r) (pt : Point B R r s p u) : Reached B R r s p u := by
  rcases ok.cases pt.1.1 p with ⟨_,small|row⟩|short|long
  · have bound := small R r pt.1.2 (by omega) u pt.2.2
    exact Or.inr ⟨Y (n R) r,score_iff.mpr (Or.inr (Or.inr ⟨by omega,rfl⟩)),
      Nat.lt_of_lt_of_le (bound.lower (by omega)) (Y_base (by omega) _)⟩
  · exact lift_six ok.curves (by omega) pt row
  · exact lift_short ok.profiles (by omega) pt short
  · exact lift_deep ok.base.long (by omega) pt long

end Langton.Exclusion.Radius.Joint.Platform
