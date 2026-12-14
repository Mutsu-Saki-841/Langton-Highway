import JointClockPlane

/-! The optimal upper correction for the entry time differs from
    that for finite windows. Its unique maximizing placement has
    radius 20 and five-window cost 8630. -/

namespace Langton.Exclusion.Radius.Joint.Clock
open Curves

def Top (B R : Nat) := 8630 ≤ B ∧ R = 20

theorem key_time (test : Cost.HotTimes) :
    Onset (boardAt (decoded 0x0CA3) (20,-5)) 300655 := by
  have mem : ((translates (decoded 0x0CA3) (20,-5),8630,169247),300655,24)
      ∈ Cost.schedule := by decide
  have check := test ((translates (decoded 0x0CA3) (20,-5),8630,169247),300655,24) mem
  dsimp only at check
  exact Cost.onset_sound check

theorem key_cost (test : Cost.HotRuns) :
    Count 5 (boardAt (decoded 0x0CA3) (20,-5)) 8630 := by
  have mem : (translates (decoded 0x0CA3) (20,-5),8630,169247) ∈ Cost.hot := by decide
  obtain ⟨_,_,_,_,t,_,vals⟩ := Cost.hot_values test mem
  exact ⟨t,fun n h => (vals.2.2 n h).1⟩

theorem at_twenty {B : Nat} (high : 8630 ≤ B) :
    ceiling B 20 = 1260*6912 := by
  have le := slots_le B
  unfold ceiling x y; omega

theorem Verified.pointwise (ok : Verified) {B R s p e} (pt : timed B R s p e) :
    1260*e ≤ error + ceiling B R ∧
      (1260*e = error + ceiling B R ↔ Top B R ∧ Key s p) := by
  obtain ⟨mem,⟨f,budget,charged⟩,time⟩ := pt
  rcases ok.exception mem.1 p with key|regular
  · obtain ⟨rfl,rfl⟩ := key
    have eq := onset_unique _ _ _ time (key_time ok.base.bounds.times)
    have cost := count_unique 5 _ _ _ charged (key_cost ok.base.hot)
    have wide : 20 ≤ R := mem.2
    have high : 8630 ≤ B := by omega
    rw [eq]; unfold error
    by_cases exactWidth : R = 20
    · rw [exactWidth,at_twenty high]
      exact ⟨Nat.le_refl _,fun _ => ⟨⟨high,rfl⟩,rfl,rfl⟩,fun _ => rfl⟩
    · have h := ceiling_long B R
      unfold y at h
      have strict : 1260*300655 < 1260*293743+ceiling B R := by omega
      exact ⟨Nat.le_of_lt strict,iff_of_false (Nat.ne_of_lt strict)
        (fun hit => exactWidth hit.1.2)⟩
  · have lt := Nat.lt_of_lt_of_le (regular e f time charged)
      (Nat.add_le_add_left (ceiling_mono budget mem.2) error)
    refine ⟨Nat.le_of_lt lt,iff_of_false (Nat.ne_of_lt lt) ?_⟩
    rintro ⟨⟨high,rfl⟩,rfl,rfl⟩
    rw [onset_unique _ _ _ time (key_time ok.base.bounds.times),at_twenty high] at lt
    exact Nat.lt_irrefl _ lt

theorem Verified.upper (ok : Verified) {B R e} (win : TimeBest B R e) :
    1260*e ≤ error + ceiling B R ∧
      (1260*e = error + ceiling B R ↔ Top B R) := by
  obtain ⟨s,p,pt⟩ := win.1
  obtain ⟨le,criterion⟩ := ok.pointwise pt
  refine ⟨le,fun eq => (criterion.mp eq).1,?_⟩
  rintro ⟨high,rfl⟩
  have member : Placement 20 (decoded 0x0CA3) (20,-5) :=
    ⟨decoded_ok (by decide),by decide⟩
  have price := win.2 _ _ _ ⟨member,⟨8630,high,key_cost ok.base.hot⟩,key_time ok.base.bounds.times⟩
  rw [at_twenty high] at le ⊢
  unfold error at *; omega

theorem Verified.unique (ok : Verified) {B R e s p} (high : Top B R)
    (win : TimeBest B R e) (pt : timed B R s p e) : Key s p :=
  ((ok.pointwise pt).2.mp ((ok.upper win).2.mpr high)).2

theorem Verified.sharp (ok : Verified) (B : Nat) (high : 8630 ≤ B) :
    TimeBest B 20 300655 ∧ 1260*300655 = error + ceiling B 20 := by
  obtain ⟨e,win⟩ := ok.base.times B 20
  have eq := (ok.upper win).2.mpr ⟨high,rfl⟩
  have first := eq
  rw [at_twenty high] at first
  unfold error at first
  rw [show (300655:Nat)=e by omega]
  exact ⟨win,eq⟩

end Langton.Exclusion.Radius.Joint.Clock
