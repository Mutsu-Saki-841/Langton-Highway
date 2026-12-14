import PlatformWindow

/-! A horizontal section. The cheap endpoint is forced by uniqueness.
    With room for one more deep block even the first saturated width
    already gains strictly when the upper budget is exceeded. -/

namespace Langton.Exclusion.Radius.Joint.Platform

theorem base_block {K : Nat} (large : 121 ≤ K) : Block K (63*K-51) := by
  unfold Block; omega

theorem next_block {K : Nat} (large : 121 ≤ K) : Block (K+1) (63*K+12) := by
  unfold Block; omega

theorem Checks.under (ok : Checks) {K B R e s p} (large : 121 ≤ K)
    (budget : B < 63*K-51) (before : R ≤ Interval.lastTime K)
    (pt : timed B R s p e) : e < H K := by
  have base := base_block large
  have room := Nat.le_of_succ_le (start base)
  have more : timed (63*K-51) (Interval.lastTime K) s p e := by
    obtain ⟨⟨shape,inside⟩,⟨f,bill,h⟩,clock⟩ := pt
    exact ⟨⟨shape,by omega⟩,⟨f,by omega,h⟩,clock⟩
  have peak := ok.time_left base room (Nat.le_refl _)
  have limit := peak.1.2 _ _ _ more
  by_cases eq : e=H K
  · subst e
    obtain ⟨rfl,rfl⟩ := (peak.2 _ _).mp more
    obtain ⟨f,small,h⟩ := pt.2.1
    have fee := count_unique _ _ _ _ h (deep_cost ok.base.long _)
    rw [candidate_fee base] at fee
    omega
  · omega

theorem Checks.over (ok : Checks) {K B R} (large : 121 ≤ K)
    (budget : 63*K+11 < B) (room : firstRadius K+20 ≤ R) :
    timed B R champion (candidate (K+1)) (H (K+1)) ∧
    ∀ r, firstWidth K ≤ r → ∃ v, Point B R r champion (candidate (K+1)) v ∧
      H K+2752 ≤ v := by
  have next := next_block large
  have place : firstRadius (K+1) ≤ R := by unfold firstRadius at *; omega
  have t := deep_time ok.base.long next place
  obtain ⟨f,c,h⟩ := t.2.1
  refine ⟨⟨t.1,⟨f,by omega,h⟩,t.2.2⟩,?_⟩
  intro r wide
  unfold firstWidth at wide
  let q := K+1-41
  have bill : Count r (boardAt champion (candidate (K+1))) (Law.price (lowerWord q) r) := by
    rw [candidate,deep_at,←Law.price_exact ok.base.long]
    exact count_at (Deep.exact_all _).1 _
  refine ⟨_,⟨t.1,⟨f,by omega,h⟩,bill⟩,?_⟩
  have loss := late4 q (r:=r) (by omega)
  unfold q at loss
  unfold q H
  omega

theorem Checks.budget (ok : Checks) {K B R} (large : 121 ≤ K)
    (room : firstRadius K+20 ≤ R) (before : R ≤ Interval.lastTime K) :
    (TimeBest B R (H K) ↔ 63*K-51 ≤ B ∧ B ≤ 63*K+11) ∧
    ∀ r, firstWidth K ≤ r →
      (Optimum B R r (H K) ↔ 63*K-51 ≤ B ∧ B ≤ 63*K+11) := by
  have enough : firstRadius K ≤ R := by omega
  by_cases cheap : B < 63*K-51
  · constructor
    · constructor
      · rintro ⟨⟨s,p,pt⟩,_⟩
        have := ok.under large cheap before pt
        omega
      · omega
    · intro r _
      constructor
      · rintro ⟨⟨s,p,pt⟩,_⟩
        obtain ⟨e,h,ge⟩ := ok.window pt
        have := ok.under large cheap before h
        omega
      · omega
  by_cases costly : 63*K+11 < B
  · obtain ⟨t,all⟩ := ok.over large costly room
    constructor
    · constructor
      · intro best
        have := best.2 _ _ _ t
        unfold H at this; omega
      · omega
    · intro r late
      constructor
      · intro best
        obtain ⟨u,pt,low⟩ := all r late
        have := best.2 _ _ _ pt
        omega
      · omega
  have block : Block K B := by unfold Block; omega
  refine ⟨⟨fun _ => block.2,fun _ => (ok.time_left block enough before).1⟩,?_⟩
  intro r late
  exact ⟨fun _ => block.2,fun _ => (ok.width block enough before).mpr late⟩

theorem horizontal {K : Nat} (large : 121 ≤ K) :
    firstRadius K+20 ≤ Interval.lastTime K ↔ 130 ≤ K := by
  unfold firstRadius Interval.lastTime; omega

end Langton.Exclusion.Radius.Joint.Platform
