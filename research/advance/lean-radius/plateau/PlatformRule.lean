import PlatformRanges

/-! The finite maximum and all co-winners on the certified domain. -/

namespace Langton.Exclusion.Radius.Joint.Platform

def Best (xs : List Nat) (v : Nat) := v ∈ xs ∧ ∀ u ∈ xs, u ≤ v

theorem attained {xs : List Nat} {a : Nat} (nonempty : a ∈ xs) : ∃ v, Best xs v := by
  induction xs generalizing a with
  | nil => contradiction
  | cons h xs ih =>
    by_cases up : ∀ u ∈ xs, u ≤ h
    · refine ⟨h,by simp,?_⟩
      intro u mem
      rcases List.mem_cons.mp mem with rfl|seen
      · exact Nat.le_refl _
      · exact up u seen
    have next : ∃ u ∈ xs, h < u := by
      apply Classical.byContradiction
      intro bad
      exact up fun u hu => Nat.le_of_not_gt fun lt => bad ⟨u,hu,lt⟩
    obtain ⟨t,ht,le⟩ := next
    obtain ⟨v,hv,top⟩ := ih ht
    refine ⟨v,List.mem_cons_of_mem _ hv,?_⟩
    intro u mem
    rcases List.mem_cons.mp mem with rfl|seen
    · exact Nat.le_trans (Nat.le_of_lt le) (top _ ht)
    · exact top _ seen

theorem ValueRegion.minimum {B R r : Nat} (h : ValueRegion B R r) :
    3823 ≤ B ∧ 1664 ≤ R ∧ 5 ≤ r := by
  unfold ValueRegion Region at h
  omega

theorem Checks.enough (ok : Checks) (data : Prices) {B R r s p v}
    (zone : ValueRegion B R r) (pt : Point B R r s p v) :
    ∃ u ∈ scores B R r, v ≤ u := by
  obtain ⟨paid,space,lo⟩ := zone.minimum
  by_cases full : Region B R r
  · exact (ok.reach data full pt).under
  rcases ok.cases pt.1.1 p with h|short|long
  · rcases zone with good|⟨low,cost,room⟩|⟨rfl,base,room⟩
    · exact False.elim (full good)
    · have hi : r ≤ 10 := by unfold Region at full; omega
      have entry := short_hit ok.profiles 6 4372 (B:=B) (R:=R) (r:=r)
        (by exact Nat.le_trans (by decide) cost) (by exact Nat.le_trans (by decide) room) lo
      obtain ⟨u,member,le⟩ := (lift_short ok.profiles lo entry ⟨_,_,rfl,rfl⟩).under
      have upper := below_104 h pt.2.2 lo (by omega)
      have lt := (small_six data low hi).1
      exact ⟨_,member,by omega⟩
    · have hi : B ≤ 8630 := by unfold Region at full; omega
      let k := B-976
      have cheap : shortRoot 6+k = B := by rw [show shortRoot 6=976 by decide]; unfold k; omega
      have close : radius (shortAnchor 6)+2*k ≤ R := by
        rw [show radius (shortAnchor 6)=141 by decide]
        unfold k; omega
      have entry := short_hit ok.profiles 6 k (B:=B) (R:=R) (r:=5) (Nat.le_of_eq cheap) close lo
      obtain ⟨u,member,le⟩ := (lift_short ok.profiles lo entry ⟨_,_,rfl,rfl⟩).under
      have bill := (short_cost 6 k)
      rw [cheap] at bill
      have eq := count_unique _ _ _ _ (short_bill ok.profiles 6 k lo) bill
      obtain ⟨f,small,actual⟩ := pt.2.1
      have := count_unique _ _ _ _ actual pt.2.2
      exact ⟨_,member,by omega⟩
  · exact (lift_short ok.profiles lo pt short).under
  · exact (lift_deep ok.base.long lo pt long).under

theorem Checks.values (ok : Checks) (data : Prices) {B R r v}
    (zone : ValueRegion B R r) : Optimum B R r v ↔ Best (scores B R r) v := by
  obtain ⟨paid,space,lo⟩ := zone.minimum
  constructor
  · rintro ⟨⟨s,p,pt⟩,best⟩
    have far (u : Nat) (h : u ∈ scores B R r) : u ≤ v := by
      obtain ⟨t,q,actual⟩ := ok.indexed paid space lo h
      exact best _ _ _ actual
    obtain ⟨u,mem,high⟩ := ok.enough data zone pt
    have eq := Nat.le_antisymm (far _ mem) high
    exact ⟨eq ▸ mem,far⟩
  · rintro ⟨hit,le⟩
    refine ⟨ok.indexed paid space lo hit,?_⟩
    intro s p u pt
    obtain ⟨z,h,low⟩ := ok.enough data zone pt
    exact Nat.le_trans low (le _ h)

theorem Checks.maxima (ok : Checks) (data : Prices) {B R r}
    (zone : ValueRegion B R r) : ∃ v, Optimum B R r v := by
  have member : endShort B R r 0 ∈ scores B R r := score_iff.mpr (Or.inl ⟨0,rfl⟩)
  obtain ⟨v,best⟩ := attained member
  exact ⟨_,(ok.values data zone).mpr best⟩

theorem Checks.winners (ok : Checks) (data : Prices) {B R r v} (zone : Region B R r)
    (best : Optimum B R r v) (s : Shape) (p : Site) :
    Point B R r s p v ↔ Listed B R r s p v := by
  constructor
  · intro pt
    rcases ok.reach data zone pt with done|⟨u,member,lt⟩
    · exact done
    · have top := ((ok.values data (Or.inl zone)).mp best).2 u member
      omega
  · exact ok.realized zone.1 zone.2.1 zone.2.2.1

end Langton.Exclusion.Radius.Joint.Platform
