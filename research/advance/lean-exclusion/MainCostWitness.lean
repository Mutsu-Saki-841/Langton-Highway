import ExCostExamples
import ExCostTiming
import ExCostTicksData

/-! Lower bounds and timed examples. None needs the two exhaustive
    tests, so readers can check this file with much less computation. -/

namespace Langton.Exclusion.Cost

/-- Sharp even in the smaller square domain. For exact 8011 the same
    family has unbounded onset, maximum radius and maximum distance. -/
theorem four_needs_8012 (B : Nat) :
    ∃ s : State, ∃ b : Site, s.head = origin ∧ InRectangle s b 4 4 ∧
      TightCorner s b ∧ s.tape b = true ∧ B < radius b ∧ B < distance b ∧
      ∃ e, B < e ∧ Values s e 8011 157967 :=
  unbounded_8011 blank_ok critical_ok B

theorem caps_attained :
    (∃ s, s.head = origin ∧ (∃ b, InRectangle s b 4 4) ∧ ¬Flagged s ∧ Five s 8630) ∧
    (∃ s, s.head = origin ∧ (∃ b, InRectangle s b 4 4) ∧ ¬Flagged s ∧ Ten s 173750) :=
  sharp_off_rays hot_ok

theorem six_distinct :
    hot.length = 6 ∧ ∀ z ∈ hot, ∀ u ∈ hot, seed z.1 = seed u.1 → z = u :=
  ⟨table_checks.1,fun _ hz _ hu => distinct_hot hot_ok hz hu⟩

theorem ten_attained {f : Nat} (lo : 280 ≤ f) :
    let s := seed (winner f)
    s.head = origin ∧ InRectangle s (425-2*(f:Int),454-2*(f:Int)) 4 4 ∧
    Five s f ∧ Ten s (47*f-5463) :=
  wins candidates_ok lo

theorem ten_last_failure :
    let s := seed obstruction
    s.head = origin ∧ InRectangle s (-11,6) 4 4 ∧
    Five s 279 ∧ Ten s 7701 ∧ 47*279 < 47*280 ∧ 47*280 < 7701+5463 :=
  last_failure obstruction_ok

/-- Explicit earliest time on the 8011 half-line beginning eight
    translations before the point used by the two-check obstruction. -/
theorem critical_line (n : Nat) :
    Values (seed (early n)) (300854+312*n) 8011 157967 :=
  complete_ray critical_ok jump_ok early_ok n

theorem timed_examples : ∀ z ∈ schedule, Values (seed z.1.1) z.2.1 z.1.2.1 z.1.2.2 :=
  exact_six hot_ok schedule_ok

theorem timed_winner (f : Nat) (lo : 280 ≤ f) :
    Values (seed (winner f)) (220*f-37653) f (47*f-5463) :=
  all_winners candidates_ok shallow_ok f lo

theorem timed_failure : Values (seed obstruction) 16148 279 7701 :=
  precise_failure obstruction_ok failure_time_ok

theorem critical_injective (i j : Nat) (same : seed (early i) = seed (early j)) : i = j := by
  have a := critical_line i
  have b := critical_line j
  rw [same] at a
  have one := a.2.1 _ b.1
  have two := b.2.1 _ a.1
  omega

theorem missing_point (l : List State) : ∃ N, ∀ i ≥ N, seed (early i) ∉ l := by
  induction l with
  | nil => exact ⟨0,fun _ _ => by simp⟩
  | cons s l ih =>
    obtain ⟨N,bound⟩ := ih
    by_cases present : ∃ j, seed (early j) = s
    · obtain ⟨j,rfl⟩ := present
      refine ⟨N+j+1,?_⟩
      intro i large hit
      rcases List.mem_cons.mp hit with first | second
      · have := critical_injective i j first
        omega
      · exact bound i (by omega) second
    · refine ⟨N,?_⟩
      intro i large hit
      exact present ⟨i,(List.mem_cons.mp hit).resolve_right (bound _ large)⟩

theorem infinite_8011 (l : List State) :
    ∃ s, s ∉ l ∧ s.head = origin ∧ (∃ p, InRectangle s p 4 4) ∧
      Five s 8011 ∧ Ten s 157967 := by
  obtain ⟨N,large⟩ := missing_point l
  have v := to_end (critical_line N)
  exact ⟨_,large N (Nat.le_refl _),rfl,⟨_,box_of_mask _ _⟩,v.finalFive,v.finalTen⟩

end Langton.Exclusion.Cost
