import JointBands

/-! The largest upward deviation is caused by one early placement.
    Its five-letter charge is 8605, exactly the extra condition in
    the two-budget problem. -/

namespace Langton.Exclusion.Radius.Joint
open Motif

def Top (B R r : Nat) := 8605 ≤ B ∧ Plus.Top R r
def obstacle (s : Shape) (p : Site) := s = decoded 0xB2F3 ∧ p = (-92,-75)

theorem obstacle_centre {B R r : Nat} (h : Top B R r) :
    centre B R r = 63*Plus.centre R r := by
  obtain ⟨cost,rfl,lo,hi⟩ := h
  have le := covered (u:=92) (B:=B) (R:=92) (by unfold y; omega) r
  have bound := Plus.centre_large (r:=r) (R:=92) (by omega)
  have shortBound := short_cap B 92 r
  unfold x at shortBound
  have slow := Nat.mul_le_mul (slots_le B) (show min r (52*92) ≤ 242 by omega)
  have win : long B 92 r = 63*Plus.centre 92 r := by
    rw [long,show y B 92 = 63*92 by unfold y; omega,Plus.centre,Nat.mul_left_comm]
    omega
  rw [centre,win]
  unfold delay
  omega

theorem pay_upper (ok : Plus.Bounds) (hot : Cost.HotRuns) {B R r u f s p}
    (placed : Placement R s p) (paid : Count 5 (boardAt s p) f) (small : f ≤ B)
    (room : 63*radius p ≤ 20*f) (lo : 22 ≤ r) (actual : Count r (boardAt s p) u) :
    1260*u < upperError + centre B R r ∨ Top B R r ∧ obstacle s p := by
  have inside := placed.2
  have avail := long_le B R r
  have budget := covered (B:=B) (R:=R) (u:=radius p) (by unfold y; omega) r
  have h := ok.pointwise ⟨placed.1,Nat.le_refl _⟩ (by omega) actual
  by_cases earlier : 20*u < 6003676 + Plus.centre (radius p) r
  · left; unfold upperError; omega
  obtain ⟨⟨size,band⟩,rfl,rfl⟩ := h.2.mp (by omega)
  have cost := count_unique _ _ _ _ (obstacle_cost hot) paid
  have high : 8605 ≤ B := by omega
  by_cases boundary : R = 92
  · exact Or.inr ⟨⟨high,boundary,band⟩,rfl,rfl⟩
  left
  have margin := covered (B:=B) (R:=R) (u:=93) (by unfold y; omega) r
  have gap := Plus.centre_strict lo (show 92 < 93 by decide)
  rw [size] at h
  unfold upperError
  omega

theorem Tests.exception (ok : Tests) {B R r u s p} (lo : 5 ≤ r) (pt : Point B R r s p u) :
    1260*u < upperError + centre B R r ∨ Top B R r ∧ obstacle s p := by
  obtain ⟨placed,⟨f,small,paid⟩,actual⟩ := pt
  rcases ok.scope.cases placed.1 p with ⟨regular,ctrl⟩|⟨j,k,rfl,same⟩|⟨n,rfl,rfl⟩
  · by_cases hi : r ≤ 21
    · have h := ordinary_cheap regular lo hi actual
      left; unfold upperError; omega
    have large : 22 ≤ r := by omega
    rcases ctrl with guard|dyn
    · rcases guard.1 f paid with room|cheap
      · exact pay_upper ok.bounds ok.hot placed paid small room large actual
      have h := cheap r u actual
      left; unfold upperError; omega
    exact Or.inl (dynamic_strict dyn placed.2 small paid large actual)
  · rw [same] at paid actual
    exact Or.inl (short_strict ok.profiles ok.scope.area.base.short ok.families
      j k placed.2 small paid lo actual)
  · rw [deep_at] at paid actual
    exact Or.inl (deep_strict ok.scope.area.base.long n placed.2 small paid lo actual)

theorem Tests.attain (ok : Tests) {B R r u s p} (h : Top B R r) (key : obstacle s p)
    (placed : Placement R s p) (actual : Count r (boardAt s p) u) :
    1260*u = upperError + centre B R r := by
  have lo : 5 ≤ r := Nat.le_trans (by decide) h.2.2.1
  have z := (ok.bounds.pointwise placed lo actual).2.mpr ⟨h.2,key⟩
  rw [obstacle_centre h]
  unfold upperError; omega

theorem Tests.pointwise (ok : Tests) {B R r u s p} (lo : 5 ≤ r) (pt : Point B R r s p u) :
    1260*u ≤ upperError + centre B R r ∧
      (1260*u = upperError + centre B R r ↔ Top B R r ∧ obstacle s p) := by
  have result (h : Top B R r ∧ obstacle s p) := ok.attain h.1 h.2 pt.1 pt.2.2
  rcases ok.exception lo pt with strict|high
  · exact ⟨Nat.le_of_lt strict,fun e => False.elim (Nat.ne_of_lt strict e),result⟩
  · exact ⟨Nat.le_of_eq (result high),fun _ => high,result⟩

theorem Tests.upper (ok : Tests) {B R r v} (lo : 5 ≤ r) (win : Optimum B R r v) :
    1260*v ≤ upperError + centre B R r ∧
      (1260*v = upperError + centre B R r ↔ Top B R r) := by
  obtain ⟨s,p,h⟩ := win.1
  have z := ok.pointwise lo h
  refine ⟨z.1,fun e => (z.2.mp e).1,?_⟩
  intro high
  have placed : Placement R (decoded 0xB2F3) (-92,-75) :=
    ⟨decoded_ok (by decide),by rw [high.2.1]; decide⟩
  obtain ⟨u,actual⟩ := (ok.scope.area.base.every placed.1 (-92,-75)).2 r
  have le := win.2 _ _ u ⟨placed,⟨8605,high.1,obstacle_cost ok.hot⟩,actual⟩
  have eq := ok.attain high ⟨rfl,rfl⟩ placed actual
  have := z.1
  omega

theorem Tests.unique (ok : Tests) {B R r v s p} (high : Top B R r) (win : Optimum B R r v)
    (pt : Point B R r s p v) : obstacle s p := by
  have lo : 5 ≤ r := Nat.le_trans (by decide) high.2.2.1
  exact ((ok.pointwise lo pt).2.mp ((ok.upper lo win).2.mpr high)).2

end Langton.Exclusion.Radius.Joint
