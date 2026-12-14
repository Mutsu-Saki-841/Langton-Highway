import CornerArithmetic

/-! The four threshold obstructions, including arbitrarily large
    radii at budget 3822 and arbitrarily high budgets at radius 1663. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Platform

theorem before_cost {R r s p v}
    (pt : Point 3822 R r s p v) (entry : LastAnchor 3822 R s p) :
    v < 1000000 := by
  have bill := pt.2.2
  rcases entry with ⟨j,_,rfl,rfl⟩|⟨j,_,rfl,rfl⟩|⟨impossible,_⟩
  · rw [short_board] at bill
    rw [bill.eq (Short.exact_all _ _).1]
    refine Nat.lt_of_le_of_lt (length_le ..) ?_
    have lim : ∀ j : Fin 17, (Short.row j).e ≤ 49799 := by decide +kernel
    have := lim j
    unfold Short.E shortLast
    omega
  · rw [deep_at] at bill
    rw [bill.eq (Deep.exact_all _).1]
    refine Nat.lt_of_le_of_lt (length_le ..) ?_
    change Law.time _ < 1000000
    have lim : ∀ j : Fin 10, Law.time j.val ≤ 180588 := by decide +kernel
    have := lim j
    rw [Law.time_step]
    unfold deepLast
    omega
  · omega

theorem Complete.cheap_loss {d h} (cert : Complete d h) {R} (large : 4147 ≤ R) :
    ¬Captures 3822 R 208104 := by
  rintro ⟨v,best,s,p,entry,pt⟩
  have upper := before_cost pt entry
  have inside : Placement R (decoded (mask 4)) (later (anchor 4) 2000) :=
    ⟨(places 4 2000).1,Nat.le_trans (places 4 2000).2 large⟩
  obtain ⟨u,bill⟩ := (cert.suite.base.every inside.1 (later (anchor 4) 2000)).2 208104
  have facts := crowd_sound cert.suite.roots 4 2000
  have cost : cost 4 ≤ 3822 := by decide
  have below : 1040000 ≤ u := facts.2 _ _ bill
  have := best.2 _ _ _ ⟨inside,⟨_,cost,facts.1⟩,bill⟩
  omega

theorem Complete.radius_loss {d h} (cert : Complete d h) {B} (paid : 8605 ≤ B) :
    ¬Captures B 1663 6 := by
  rintro ⟨v,best,s,p,entry,pt⟩
  have upper := (cert.six_cap pt entry).2.2 (by decide)
  have := best.2 _ _ _ (cert.b2 paid (by decide))
  omega

theorem Complete.six_loss {d h} (cert : Complete d h) : ¬Captures 8716 8884 6 := by
  rintro ⟨v,best,s,p,entry,pt⟩
  have upper := (cert.six_cap pt entry).1 (by decide) (by decide)
  have := best.2 _ _ _ (cert.b2 (by decide) (by decide))
  omega

theorem Complete.five_loss {d h} (cert : Complete d h) : ¬Captures 8630 15448 5 := by
  rintro ⟨v,best,s,p,entry,pt⟩
  have upper := cert.five_cap pt entry
  have := best.2 _ _ _ (cert.ca (by decide) (by decide))
  omega

theorem Complete.ca_loss {d h} (cert : Complete d h) {R} (wide : 20 ≤ R) :
    Optimum 8630 R 5 8630 ∧ ¬Recovers 8630 R 5 := by
  have hit := cert.ca (by decide : 8630 ≤ 8630) wide
  have best : Optimum 8630 R 5 8630 := by
    refine ⟨⟨_,_,hit⟩,?_⟩
    rintro s p u ⟨_,⟨f,le,price⟩,bill⟩
    rw [←count_unique _ _ _ _ price bill]
    exact le
  exact ⟨best,fun all => omitted (Or.inr rfl) _ (all.2 _ best _ _ hit)⟩

end Langton.Exclusion.Radius.Joint.Corner
