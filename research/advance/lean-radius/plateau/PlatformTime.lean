import PlatformCover

/-! Sharp time plateau and its unique winner on each side.
    K=120 already has a larger six-run value at the proposed left edge. -/

namespace Langton.Exclusion.Radius.Joint.Platform
open Motif Curves

theorem candidate_radius {K B : Nat} (budget : Block K B) :
    radius (candidate K) = firstRadius K := by
  rw [candidate,deep_radius]
  unfold lowerWord firstRadius
  unfold Block at budget
  omega

theorem candidate_fee {K B : Nat} (budget : Block K B) :
    Law.price (lowerWord (K-41)) 5 = 63*K-51 := by
  rw [cost4]
  unfold Block at budget
  omega

theorem candidate_time {K B : Nat} (budget : Block K B) :
    Law.time (lowerWord (K-41)) = H K := by
  rw [lowerWord,Law.time_step,show Law.time 4 = 125320 by decide]
  unfold Block at budget
  unfold H; omega

theorem deep_time (ok : Law.LongChecked) {K B R : Nat}
    (budget : Block K B) (room : firstRadius K ≤ R) :
    timed B R champion (candidate K) (H K) := by
  refine ⟨⟨decoded_ok (by decide),by rwa [candidate_radius budget]⟩,
    ⟨_,?_,deep_cost ok (lowerWord (K-41))⟩,?_⟩
  · rw [candidate_fee budget]; exact budget.2.1
  · rw [candidate,deep_at,←candidate_time budget]
    have h := Deep.exact_all (lowerWord (K-41))
    exact ⟨h.1,h.2.1⟩

theorem Checks.six_time (ok : Checks) {B R k : Nat} (cost : 3823 ≤ B)
    (room : 140+2*k ≤ R) :
    timed B R (decoded 0x597F) (later (-140,-123) k) (174156+624*k) := by
  have h := ok.sixth (r:=105) cost room (by decide)
  obtain ⟨e,t⟩ := (ok.base.every h.1.1 (later (-140,-123) k)).1
  have paid := full_count t (r:=e+104*k+6416) (by omega)
  have eq : e = Y k (e+104*k+6416) := Curves.six ok.curves k (by omega) paid
  rw [Clock.six_late (by omega)] at eq
  exact ⟨h.1,h.2.1,eq ▸ t⟩

theorem Checks.six_time_at (ok : Checks) {B R} (cost : 3823 ≤ B) (room : 140 ≤ R) :
    timed B R (decoded 0x597F) (later (-140,-123) (n R)) (Clock.Ytime R) :=
  ok.six_time cost (by unfold n; omega)

theorem Checks.time_rivals (ok : Checks) {B R K e s p} (budget : Block K B)
    (room : firstRadius K ≤ R) (pt : timed B R s p e) :
    e < Clock.Ytime R ∨ (e=Clock.Ytime R ∧ SixHit R s p) ∨
      (e ≤ H K ∧ (e=H K → DeepHit K s p)) := by
  let r := e+104+firstWidth K+104*n R+6416
  have actual := time_window (r:=r) pt (by unfold r; omega)
  have result := ok.comparison budget room (by unfold r; omega) actual
  have long (k : Nat) (le : k ≤ n R) : Y k r = 174156+624*k :=
    Clock.six_late (by unfold r; omega)
  rcases result with low|⟨k,b,rfl,rfl,eq⟩|⟨short,_⟩|good
  · rw [long _ (Nat.le_refl _)] at low
    exact Or.inl low
  · rw [long _ b] at eq
    by_cases tied : k=n R
    · exact Or.inr (Or.inl ⟨by unfold Clock.Ytime; omega,rfl,by rw [tied]⟩)
    · exact Or.inl (by unfold Clock.Ytime; omega)
  · have mn : m R ≤ n R := by unfold n m; omega
    unfold U at short
    exact Or.inl (by unfold Clock.Ytime; omega)
  · exact Or.inr (Or.inr good)

theorem Checks.time_left (ok : Checks) {K B R} (budget : Block K B)
    (room : firstRadius K ≤ R) (before : R ≤ Interval.lastTime K) :
    TimeBest B R (H K) ∧ ∀ s p, timed B R s p (H K) ↔ DeepHit K s p := by
  have low : Clock.Ytime R < H K := clock_left budget before
  have winner := deep_time ok.base.long budget room
  refine ⟨⟨⟨_,_,winner⟩,?_⟩,?_⟩
  · intro s p e pt
    rcases ok.time_rivals budget room pt with lt|⟨eq,_⟩|⟨le,_⟩ <;> omega
  · intro s p
    constructor
    · intro pt
      rcases ok.time_rivals budget room pt with lt|⟨eq,_⟩|good
      · omega
      · omega
      · exact good.2 rfl
    · rintro ⟨rfl,rfl⟩; exact winner

theorem Checks.time_right (ok : Checks) {K B R} (budget : Block K B)
    (after : Interval.lastTime K < R) :
    TimeBest B R (Clock.Ytime R) ∧ ∀ s p, timed B R s p (Clock.Ytime R) ↔ SixHit R s p := by
  have high : H K < Clock.Ytime R := clock_right budget after
  have left := start budget
  have room : firstRadius K ≤ R := by omega
  have big := (active budget room (Nat.le_refl _)).1
  have cost := (normalize.mp budget).1
  have winner := ok.six_time_at (R:=R) (B:=B) (by omega) (by omega)
  refine ⟨⟨⟨_,_,winner⟩,?_⟩,?_⟩
  · intro s p e pt
    rcases ok.time_rivals budget room pt with lt|⟨eq,_⟩|⟨le,_⟩ <;> omega
  · intro s p
    constructor
    · intro pt
      rcases ok.time_rivals budget room pt with lt|⟨_,eq⟩|⟨le,_⟩
      · omega
      · exact eq
      · omega
    · rintro ⟨rfl,rfl⟩; exact winner

theorem Checks.time_small (ok : Checks) {K B R e s p} (budget : Block K B)
    (small : R < firstRadius K) (pt : timed B R s p e) : e < H K := by
  have startTime := ok.time_left budget (Nat.le_refl _) (Nat.le_of_succ_le (start budget))
  have more : timed B (firstRadius K) s p e :=
    ⟨⟨pt.1.1,Nat.le_trans pt.1.2 (Nat.le_of_lt small)⟩,pt.2⟩
  have up := startTime.1.2 _ _ _ more
  by_cases hit : e=H K
  · subst e
    obtain ⟨rfl,rfl⟩ := (startTime.2 _ _).mp more
    have bad : radius (candidate K) ≤ R := pt.1.2
    rw [candidate_radius budget] at bad
    omega
  · omega

theorem Checks.clock (ok : Checks) {K B R e} (budget : Block K B) (best : TimeBest B R e) :
    (e = H K ↔ firstRadius K ≤ R ∧ R ≤ Interval.lastTime K) ∧
    (firstRadius K ≤ R → e = max (H K) (Clock.Ytime R)) := by
  by_cases small : R < firstRadius K
  · obtain ⟨s,p,pt⟩ := best.1
    have := ok.time_small budget small pt
    omega
  by_cases before : R ≤ Interval.lastTime K
  · have found := best.unique (ok.time_left budget (by omega) before).1
    have bound : Clock.Ytime R < H K := clock_left budget before
    omega
  · have after : Interval.lastTime K < R := by omega
    have found := best.unique (ok.time_right budget after).1
    have bound : H K < Clock.Ytime R := clock_right budget after
    omega

theorem Checks.previous (ok : Checks) :
    firstRadius 120 = 1734 ∧ H 120 = 671368 ∧
    ∀ B, 7509 ≤ B → timed B 1734 (decoded 0x597F) (-1734,-1717) 671484 := by
  refine ⟨by decide,by decide,?_⟩
  intro B low
  exact ok.six_time (k:=797) (by omega) (by decide)

end Langton.Exclusion.Radius.Joint.Platform
