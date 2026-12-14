import FourReplay

/-!
After the last mismatch the four shapes use the same absolute physical tail.
The 12-cut is needed at small prices.  The 22-cut is used only for induction
from price 231.  None of the following unbounded claims are sampled.
-/

namespace Langton.Four

theorem result (d : Key) (b : Nat) (hb : first d ≤ b) : Result d b := by
  by_cases small : b ≤ 231
  · exact closed d b hb small
  obtain ⟨k,rfl⟩ := Nat.exists_eq_add_of_le (by omega : 231 ≤ b)
  have := bounds d
  have base := closed d 231 (by omega) (by omega)
  have high := slab d
  have left : low 22 (run (stop d 231) (seed d 231)).head = true := by
    rw [base.common.1]
    decide
  have prof (f : Nat → Nat) :=
    pump f 22 (stop d 231) (seed d 231) rfl left high.white high.sync k
  have time : stop d (231+k) = stop d 231 + k*220 := by
    unfold stop E
    omega
  have rates : D d (231+k) = D d 231 + k*47 := by unfold D; omega
  obtain ⟨side,ten⟩ := prof illegal
  have five := (prof Motif.pay).2
  rw [high.steps] at side ten five
  rw [high.ten] at ten
  rw [high.five] at five
  constructor
  · rw [time,translate]
    exact ⟨side.1.trans base.common.1,
      fun p hp => (side.2 p (by omega)).trans (base.common.2 p hp)⟩
  · rw [time,translate,five]
    have a := base.five
    omega
  · rw [time,translate,ten,rates]
    have a := base.ten
    omega

private theorem self : LeftAgree 22 end1176 end1176 := ⟨rfl,fun _ _ => rfl⟩

private theorem low_base :
    (∀ i : Fin 105, low 12 (run i.val end1176).head = true) ∧
    (∀ j : Fin 104, low 12 (run j.val Tail.anchor).head = true) ∧
    cost Motif.pay 10 end1176 = 1 := by native_decide

theorem stays (t : Nat) : low 12 (run t end1176).head = true := by
  by_cases early : t < 105
  · exact low_base.1 ⟨t,early⟩
  let k := (t-105) / 104
  let i := (t-105) % 104
  have eq : t = 105 + (104*k+i) := by
    rw [show 104*k + i = t-105 from Nat.div_add_mod (t-105) 104]
    omega
  have hi : i < 104 := Nat.mod_lt _ (by decide)
  have anchor := (Tail.begin_tail self).1
  have tile := (Tail.forever anchor k).1.follow i (fun x hx => Tail.stays x (by omega))
  rw [eq,Tail.run_add,Tail.run_add,tile.1.1]
  have h := low_base.2.1 ⟨i,hi⟩
  simp only [low,decide_eq_true_eq,Tail.slideHead,Tail.slide,height] at h ⊢
  omega

/-- Full absolute agreement below height 12, including all later steps. -/
theorem joint (d : Key) (b : Nat) (hb : first d ≤ b) (t : Nat) :
    LeftAgree 12 (run (E d b - 1 + t) (seed d b)) (run t end1176) := by
  rw [Tail.run_add]
  exact (result d b hb).common.run_of_low t (fun i _ => stays i)

theorem same_bit (d : Key) (b : Nat) (hb : first d ≤ b) (t : Nat) :
    bit (run (E d b - 1 + t) (seed d b)) = bit (run t end1176) :=
  (joint d b hb t).bit_eq (stays t)

theorem reads (d : Key) (b : Nat) (hb : first d ≤ b) (t : Nat) :
    bit (run (E d b + t) (seed d b)) = letter (99+t) := by
  have h := positive d b hb
  rw [show E d b + t = E d b - 1 + (1+t) by omega,same_bit d b hb]
  exact Tail.infinite self t

theorem earliest (d : Key) (b : Nat) (hb : first d ≤ b) :
    StandardFrom (seed d b) (E d b) ∧
    ∀ i, StandardFrom (seed d b) i → E d b ≤ i := by
  refine ⟨⟨99,reads d b hb⟩,?_⟩
  intro i ok
  apply Classical.byContradiction
  intro h
  have eq := standard_period ok (E d b - 1) (by omega)
  rw [same_bit d b hb 104,← Nat.add_zero (E d b - 1),same_bit d b hb 0] at eq
  exact Tail.intro_bad eq

theorem exact_five (d : Key) (b : Nat) (hb : first d ≤ b)
    (N : Nat) (h : E d b ≤ N) : Motif.defects (seed d b) 5 N = b := by
  have pos := positive d b hb
  have r := result d b hb
  rw [Motif.five_exact,Motif.stable _ _ _ (earliest d b hb).1 h,← Motif.cost_count _ _ rfl]
  rw [show E d b + 9 = stop d b + 10 by unfold stop; omega,Motif.cost_add]
  rw [r.common.cost_of_low Motif.pay 10 (fun i _ => stays i),low_base.2.2]
  exact r.five

theorem exact_ten (d : Key) (b : Nat) (hb : first d ≤ b) :
    TotalDefects (seed d b) (D d b) := by
  have r := result d b hb
  apply total_of_cost _ _ (stop d b + 105) rfl
  intro t
  rw [Nat.add_assoc,Tail.cost_add,r.common.cost_of_low illegal _ (fun i _ => stays i),
      Tail.zero_more self t]
  exact r.ten

/-- Every price from the indicated threshold onward, including the early
prices below the common strip template. -/
theorem all_prices (d : Key) (b : Nat) (hb : first d ≤ b) :
    (cells d b).length = mass d ∧ (cells d b).Nodup ∧
    (∀ p, (seed d b).tape p = true ↔ p ∈ cells d b) ∧
    StandardFrom (seed d b) (E d b) ∧
    (∀ j, StandardFrom (seed d b) j → E d b ≤ j) ∧
    (∀ N, E d b ≤ N → Motif.defects (seed d b) 5 N = b) ∧
    TotalDefects (seed d b) (D d b) ∧
    (∀ t, LeftAgree 12 (run (E d b - 1 + t) (seed d b)) (run t end1176)) := by
  obtain ⟨a,c,f⟩ := geometry d b
  obtain ⟨g,h⟩ := earliest d b hb
  exact ⟨a,c,f,g,h,exact_five d b hb,exact_ten d b hb,joint d b hb⟩

theorem improves_ten (d : Key) (h : d.val < 3) (b : Nat) (hb : 225 ≤ b) :
    D 3 b < D d b := by
  have bound : ∀ j : Key, j.val < 3 → discount j < 5463 := by decide
  have h' := bound d h
  unfold D
  rw [show discount 3 = 5463 by decide]
  omega

end Langton.Four

#print axioms Langton.Four.all_prices
#print axioms Langton.Four.improves_ten
