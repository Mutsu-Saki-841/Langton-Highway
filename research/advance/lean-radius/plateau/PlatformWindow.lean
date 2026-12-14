import PlatformTime

/-! Exact cost, radius and window cuts for the fourth-residue plateau. -/

namespace Langton.Exclusion.Radius.Joint.Platform
open Factor Curves

theorem fourth_wide (q : Nat) {r : Nat} (late : 104 ≤ r) :
    Law.price (lowerWord q) r = 125320+6912*q -
      ((1040*q+6982-r)+(1040*q+6422-r)+(1040*q+5646-r)+(1040*q+6406-r)) := by
  rw [Law.price_wide _ late,lowerWord,Law.time_step,show Law.time 4=125320 by decide,retained]
  simp only [Law.mass_step,show Law.mass 4 1 = 6878 by decide,
    show Law.mass 4 2 = 6318 by decide,show Law.mass 4 3 = 5542 by decide,
    show Law.mass 4 4 = 6302 by decide,show Law.mass 4 5 = 0 by decide,
    show Law.increment 1 = 1040 by decide,show Law.increment 2 = 1040 by decide,
    show Law.increment 3 = 1040 by decide,show Law.increment 4 = 1040 by decide,
    show Law.increment 5 = 0 by decide]
  omega

theorem charge (ok : Law.LongChecked) {K B : Nat} (budget : Block K B) (r : Nat) :
    Law.price (lowerWord (K-41)) r = H K ↔ firstWidth K ≤ r := by
  unfold Block at budget
  unfold firstWidth H
  by_cases hi : 104 ≤ r
  · rw [fourth_wide _ hi]; omega
  · have le := Law.price_mono ok (lowerWord (K-41)) (show r ≤ 104 by omega)
    rw [fourth_wide _ (Nat.le_refl _)] at le
    omega

theorem deep_window (ok : Law.LongChecked) {K B R r} (budget : Block K B)
    (room : firstRadius K ≤ R) (late : firstWidth K ≤ r) :
    Point B R r champion (candidate K) (H K) := by
  rw [←(charge ok budget r).mpr late,candidate]
  apply placed ok
  · rw [candidate_fee budget]; exact budget.2.1
  · rw [←deep_radius]
    exact Nat.le_trans (Nat.le_of_eq (candidate_radius budget)) room

theorem Checks.three (ok : Checks) {K B R r} (budget : Block K B)
    (room : firstRadius K ≤ R) (late : firstWidth K ≤ r) (funds : 976+m R ≤ B) :
    Optimum B R r (max (H K) (max (Y (n R) r) (U (m R) r))) := by
  obtain ⟨big,wide⟩ := active budget room late
  have cost := (normalize.mp budget).1
  have d := deep_window ok.base.long budget room late
  have y := ok.sixth (B:=B) (R:=R) (r:=r) (k:=n R)
    (by omega) (by unfold n; omega) (by omega)
  have u := ok.rapid (B:=B) (R:=R) (r:=r) (k:=m R)
    funds (by unfold m; omega) (by omega)
  refine ⟨?_,fun s p v hit => (ok.comparison budget room late hit).upper⟩
  rcases Nat.le_total (Y (n R) r) (U (m R) r) with a|a
  · rw [Nat.max_eq_right a]
    rcases Nat.le_total (H K) (U (m R) r) with b|b
    · rw [Nat.max_eq_right b]; exact ⟨_,_,u⟩
    · rw [Nat.max_eq_left b]; exact ⟨_,_,d⟩
  · rw [Nat.max_eq_left a]
    rcases Nat.le_total (H K) (Y (n R) r) with b|b
    · rw [Nat.max_eq_right b]; exact ⟨_,_,y⟩
    · rw [Nat.max_eq_left b]; exact ⟨_,_,d⟩

theorem Checks.on_shelf (ok : Checks) {K B R r} (budget : Block K B)
    (room : firstRadius K ≤ R) (late : firstWidth K ≤ r) (limit : R ≤ Interval.last K r) :
    Optimum B R r (H K) ∧ ∀ s p, Point B R r s p (H K) ↔ Catalogue K R r s p := by
  obtain ⟨big,wide⟩ := active budget room late
  have cost := (normalize.mp budget).1
  obtain ⟨sy,su⟩ := (cutoff budget).mpr limit
  have ordinary : Y (n R) r ≤ H K := sy
  have fast : U (m R) r ≤ H K := su
  have funds : 976+m R ≤ B := Nat.le_of_lt (price_bound budget su)
  have best := ok.three budget room late funds
  rw [Nat.max_eq_left (show max (Y (n R) r) (U (m R) r) ≤ H K by omega)] at best
  refine ⟨best,?_⟩
  intro s p
  constructor
  · intro pt
    rcases ok.comparison budget room late pt with low|⟨k,le,rfl,rfl,eq⟩|⟨u,hit⟩|⟨_,hit⟩
    · omega
    · have same := Y_unique (K:=K) (by unfold Block at budget; omega) le eq.symm ordinary
      subst k
      exact Or.inr (Or.inl ⟨⟨rfl,rfl⟩,eq.symm⟩)
    · exact Or.inr (Or.inr ⟨hit (by omega),by omega⟩)
    · exact Or.inl (hit rfl)
  · rintro (⟨rfl,rfl⟩ | ⟨⟨rfl,rfl⟩,eq⟩ | ⟨⟨rfl,rfl⟩,eq⟩)
    · exact deep_window ok.base.long budget room late
    · rw [←eq]; exact ok.sixth (by omega) (by unfold n; omega) (by omega)
    · rw [←eq]; exact ok.rapid funds (by unfold m; omega) (by omega)

theorem Checks.shelf (ok : Checks) {K B R r} (budget : Block K B)
    (late : firstWidth K ≤ r) :
    Optimum B R r (H K) ↔ firstRadius K ≤ R ∧ R ≤ Interval.last K r := by
  constructor
  · intro best
    have room : firstRadius K ≤ R := by
      obtain ⟨s,p,pt⟩ := best.1
      obtain ⟨e,h,le⟩ := ok.window pt
      apply Nat.le_of_not_gt
      intro small
      have := ok.time_small budget small h
      omega
    obtain ⟨big,wide⟩ := active budget room late
    have cost := (normalize.mp budget).1
    have y := best.2 _ _ _ (ok.sixth (k:=n R) (by omega) (by unfold n; omega) (by omega))
    have funds : 976+m R ≤ B := by
      by_cases enough : 976+m R ≤ B
      · exact enough
      · have q := best.2 _ _ _ (ok.rapid (k:=B-976) (by omega)
            (by unfold m at enough; omega) (by omega))
        have := price_bound (t:=B-976) (r:=r) budget q
        omega
    have u := best.2 _ _ _ (ok.rapid funds (by unfold m; omega) (by omega))
    exact ⟨room,(cutoff budget).mp ⟨y,u⟩⟩
  · rintro ⟨room,limit⟩
    exact (ok.on_shelf budget room late limit).1

theorem Checks.width (ok : Checks) {K B R r} (budget : Block K B)
    (room : firstRadius K ≤ R) (before : R ≤ Interval.lastTime K) :
    Optimum B R r (H K) ↔ firstWidth K ≤ r := by
  constructor
  · intro best
    obtain ⟨s,p,pt⟩ := best.1
    obtain ⟨e,h,le⟩ := ok.window pt
    obtain ⟨win,same⟩ := ok.time_left budget room before
    have eq : e = H K := Nat.le_antisymm (win.2 _ _ _ h) le
    rw [eq] at h
    obtain ⟨rfl,rfl⟩ := (same _ _).mp h
    have bill : Count r (boardAt champion (candidate K)) (Law.price (lowerWord (K-41)) r) := by
      rw [candidate,deep_at,←Law.price_exact ok.base.long]
      exact count_at (Deep.exact_all _).1 _
    exact (charge ok.base.long budget _).mp (count_unique _ _ _ _ bill pt.2.2)
  · intro late
    exact (ok.shelf budget late).mpr ⟨room,Nat.le_trans before (extend budget)⟩

end Langton.Exclusion.Radius.Joint.Platform
