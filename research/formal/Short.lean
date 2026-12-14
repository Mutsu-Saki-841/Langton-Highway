import ShortReplay

/-!
All nonnegative translations of the seventeen width-four strip examples.
At their respective last mismatches, the walks coincide with end1176 on
the entire low side. They stay there forever, so even their subsequent
absolute positions and headings agree, with no rotation or translation.
-/
namespace Langton.Short

private theorem agree_trans {s t u : State}
    (a : LeftAgree 22 s t) (b : LeftAgree 22 t u) : LeftAgree 22 s u :=
  ⟨a.1.trans b.1, fun p hp => (a.2 p hp).trans (b.2 p hp)⟩

theorem positive (j : Fin 17) (n : Nat) : 0 < E j n := by
  have h := (entry_bounds j).2.1
  unfold E
  omega

/-- At time E−1 the future is common to every row and every translation.
The remaining charge, including the read at this time, is exactly seven. -/
theorem common (j : Fin 17) (n : Nat) :
    LeftAgree 22 (run (E j n - 1) (seed j n)) end1176 ∧
    cost illegal (E j n - 1) (seed j n) + 7 = D j n := by
  have r := replay j
  have left : low 22 (run (stop j) (base j)).head = true := by
    rw [r.end_state.1]
    decide
  have pumped := pump illegal 22 (stop j) (base j) rfl left (white j) r.sync n
  rw [r.steps,r.bad] at pumped
  have time : E j n - 1 = stop j + n*220 := by
    have h := (entry_bounds j).2.1
    unfold E stop
    omega
  rw [time]
  refine ⟨agree_trans pumped.1 r.end_state, ?_⟩
  rw [seed,pumped.2]
  have h := r.paid
  unfold D
  omega

/-- The 846 sites are specified by the smaller seven-cell witness. -/
def sharedInk := end1176Cells.filter (fun p => decide (height p < 22))

theorem sharedInk_size : sharedInk.length = 846 := by native_decide

theorem sharedInk_nodup : sharedInk.Nodup := by
  have h := Std.HashSet.distinct_toList (m := Replay.finish.ink)
  apply List.Pairwise.filter
  apply h.imp
  intro a b hne eq
  subst b
  simp at hne

theorem sharedInk_spec (j : Fin 17) (n : Nat) (p : Point) :
    p ∈ sharedInk ↔
    height p < 22 ∧ (run (E j n - 1) (seed j n)).tape p = true := by
  rw [sharedInk,List.mem_filter,decide_eq_true_eq,and_comm,← List.contains_iff_mem]
  apply and_congr_right
  intro hp
  simp only [(common j n).1.2 p hp,end1176]

/-- Perpetual residence of the reference walk in the same half-plane. -/
theorem reference_stays (t : Nat) : low 22 (run t end1176).head = true := by
  by_cases early : t < 105
  · exact Tail.intro_stays t early
  let k := (t-105) / 104
  let i := (t-105) % 104
  have eq : t = 105 + (104*k + i) := by
    rw [show 104*k + i = t-105 from Nat.div_add_mod (t-105) 104]
    omega
  have hi : i < 104 := Nat.mod_lt _ (by decide)
  have self : LeftAgree 22 end1176 end1176 := ⟨rfl, fun _ _ => rfl⟩
  have start := (Tail.begin_tail self).1
  have tile := (Tail.forever start k).1.follow i (fun x hx => Tail.stays x (by omega))
  rw [eq,Tail.run_add,Tail.run_add,tile.1.1]
  have h := (Tail.stays i hi).2
  simp only [low,decide_eq_true_eq,Tail.slideHead,Tail.slide,height] at h ⊢
  omega

theorem common_future (j : Fin 17) (n t : Nat) :
    LeftAgree 22 (run (E j n - 1 + t) (seed j n)) (run t end1176) := by
  rw [Tail.run_add]
  exact (common j n).1.run_of_low t (fun i _ => reference_stays i)

theorem reads (j : Fin 17) (n t : Nat) :
    bit (run (E j n + t) (seed j n)) = letter (99+t) := by
  have h := positive j n
  rw [show E j n + t = E j n - 1 + (1+t) by omega,Tail.run_add]
  exact Tail.infinite (common j n).1 t

theorem cost_eq (j : Fin 17) (n t : Nat) :
    cost illegal (E j n + 104 + t) (seed j n) = D j n := by
  have h := positive j n
  rw [show E j n + 104 + t = E j n - 1 + (105+t) by omega,Tail.cost_add,
    Tail.zero_more (common j n).1]
  exact (common j n).2

theorem exact_all (j : Fin 17) (n : Nat) :
    StandardFrom (seed j n) (E j n) ∧
    (∀ t, StandardFrom (seed j n) t → E j n ≤ t) ∧
    TotalDefects (seed j n) (D j n) := by
  refine ⟨⟨99,reads j n⟩,?_,total_of_cost _ _ _ rfl (cost_eq j n)⟩
  intro t ok
  apply Classical.byContradiction
  intro h
  have same := standard_period ok (E j n - 1) (by omega)
  rw [Tail.run_add (E j n - 1) 104] at same
  exact Tail.mismatch (common j n).1 same

end Langton.Short
