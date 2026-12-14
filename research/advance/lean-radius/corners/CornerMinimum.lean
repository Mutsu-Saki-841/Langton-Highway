import CornerShadow

/-! Sharpness among all scalar corrections that depend only on B,
    leaving the 27 positive endpoints unchanged. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Platform

set_option maxHeartbeats 4000000 in
theorem stops_short : ∀ i : Fin 6, ∀ j : Fin 17, let r := i.val+5
    quick (testBudget r) (shadowRadius r) r j < testValue r ∧
      quick (testBudget r) (shadowRadius r-1) r j < testValue r := by
  decide +kernel

set_option maxHeartbeats 4000000 in
theorem stops_deep : ∀ i : Fin 6, ∀ j : Fin 10, let r := i.val+5
    finalValue (testBudget r) (shadowRadius r) r j < testValue r ∧
      finalValue (testBudget r) (shadowRadius r-1) r j < testValue r := by
  decide +kernel

theorem earlier {r R v} (lo : 5 ≤ r) (hi : r ≤ 10)
    (point : R=shadowRadius r ∨ R=shadowRadius r-1)
    (seen : v ∈ growth (testBudget r) R r) : v < testValue r := by
  rcases growth_iff.mp seen with ⟨j,_,rfl⟩|⟨j,_,rfl⟩
  · have t := stops_short ⟨r-5,by omega⟩ j
    dsimp only at t
    rw [Nat.sub_add_cancel lo] at t
    rcases point with rfl|rfl
    · exact t.1
    · exact t.2
  · have t := stops_deep ⟨r-5,by omega⟩ j
    dsimp only at t
    rw [Nat.sub_add_cancel lo] at t
    rcases point with rfl|rfl
    · exact t.1
    · exact t.2

theorem Saved.jump {d h} (ok : Saved d h) {r} (lo : 5 ≤ r) (hi : r ≤ 10) :
    Optimum (testBudget r) (shadowRadius r) r (testValue r) ∧
    ¬Optimum (testBudget r) (shadowRadius r-1) r (testValue r) := by
  have hold := (ok.info lo hi).1
  simp only [obstruction,Bool.and_eq_true,List.any_eq_true,List.all_eq_true,decide_eq_true_eq] at hold
  obtain ⟨⟨w,mem,fee,room,hit⟩,earliest⟩ := hold
  have pos : 1 ≤ shadowRadius r := by unfold shadowRadius; split <;> decide
  rw [ok.values lo hi,ok.values lo hi]
  constructor
  · refine ⟨full_iff.mpr (Or.inl ⟨w,mem,fee,room,hit.symm⟩),?_⟩
    intro u hu
    rcases full_iff.mp hu with ⟨t,seen,low,_,eq⟩|g
    · exact eq.symm ▸ (earliest t seen low).1
    · exact Nat.le_of_lt (earlier lo hi (Or.inl rfl) g)
  · rintro ⟨member,_⟩
    rcases full_iff.mp member with ⟨t,seen,low,small,eq⟩|g
    · have := (earliest t seen low).2 eq.symm; omega
    · have := earlier lo hi (Or.inr rfl) g; omega

theorem Saved.threshold {d h} (ok : Saved d h) {r L}
    (lo : 5 ≤ r) (hi : r ≤ 10) :
    (∃ score, Simple r L score) ↔ shadowRadius r ≤ L := by
  constructor
  · rintro ⟨score,works⟩
    apply Nat.le_of_not_gt
    intro below
    obtain ⟨yes,no⟩ := ok.jump lo hi
    have win := (works _ _ _ (Nat.le_of_lt below)).mp yes
    have eq : testValue r = score (testBudget r) := by
      rcases List.mem_cons.mp win.1 with eq|g
      · exact eq
      · have := earlier lo hi (Or.inl rfl) g; omega
    apply no
    refine (works _ _ _ (by omega)).mpr ⟨List.mem_cons.mpr (Or.inl eq),?_⟩
    intro v member
    rcases List.mem_cons.mp member with same|g
    · omega
    · exact Nat.le_of_lt (earlier lo hi (Or.inr rfl) g)
  · intro enough
    exact ⟨_,ok.simple lo hi enough⟩

end Langton.Exclusion.Radius.Joint.Corner
