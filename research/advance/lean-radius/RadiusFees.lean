import RadiusRegister
import RadiusCounts

/-! The full replay fees measure genuine window starts, including
    the exact boundary convention at the first complete word. -/

namespace Langton.Exclusion.Radius.Factor
open Motif

set_option maxHeartbeats 30000000 in
set_option maxRecDepth 8192 in
theorem dictionary104 : legal104 = (List.range 104).map (cycle 104) := by
  decide +kernel

theorem membership {l : List Nat} {w : Nat}
    (dict : l = (List.range 104).map (cycle w)) (s : State) (i : Nat) :
    (Std.HashSet.ofList l).contains (block s w i) = !missing s w i := by
  rw [Bool.eq_iff_iff,Std.HashSet.contains_ofList,List.contains_iff_mem,dict]
  simp only [List.mem_map,missing,Bool.not_not,List.any_eq_true,beq_iff_eq]
  apply exists_congr; intro j; exact and_congr Iff.rfl eq_comm

theorem raw_fee (w : Nat) (test : Nat → Bool) (s : State) (f : Nat → Nat) (n : Nat) :
    Sensor.fee f (@Sensor.run (codec w test) n s) = f (raw w test s n) := by
  letI := codec w test
  rw [Sensor.fee,equal_reads]
  rfl

theorem exact {w : Nat} (hw : 0 < w) (test : Nat → Bool) {s : State}
    (initial : s.head.hist = 1) (f : Nat → Nat) (p : Nat → Bool)
    (padding : ∀ u, u < 2^w → f u = 0)
    (step : ∀ i, f (raw w test s (i+(w-1))) = if p i then 1 else 0)
    (n : Nat) :
    @Sensor.cost (codec w test) f (n+(w-1)) s = amount p n := by
  letI := codec w test
  have first (a : Nat) (ha : a < w) : Sensor.cost f a s = 0 := by
    induction a with
    | zero => rfl
    | succ a ih =>
      rw [last_fee,ih (by omega),raw_fee,padding _ ((early_iff _ _ _ initial a).mpr ha)]
  induction n with
  | zero => rw [Nat.zero_add,first _ (by omega)]; rfl
  | succ n ih => rw [Nat.succ_add,last_fee,ih,raw_fee,step,amount_next]

theorem bill_exact {w : Nat} (hw : 0 < w) (test : Nat → Bool)
    {l : List Nat} (dict : l = (List.range 104).map (cycle w))
    {s : State} (initial : s.head.hist = 1) {r : Nat} (hr : r ≤ w) (e : Nat) :
    @Sensor.cost (codec w test) (bill w l r) (e+(w-1)) s = defects s r e := by
  apply exact hw test initial _ (missing s r)
  · intro u early
    exact if_pos early
  · intro i
    have first : block s w i / 2^(w-r) = block s r i :=
      pack_prefix _ (fun _ => Nat.lt_succ_of_le (Windows.bit_bound _)) hr
    have phases : (fun z => z / 2^(w-r)) ∘ cycle w = cycle r := by
      funext a
      exact pack_prefix _ (fun _ => Nat.lt_succ_of_le (Windows.letter_bound _)) hr
    have codes : l.map (· / 2^(w-r)) = (List.range 104).map (cycle r) := by
      rw [dict,List.map_map,phases]
    have ok : ¬raw w test s (i+(w-1)) < 2^w := by rw [early_iff _ _ _ initial]; omega
    simp only [bill,missFee,if_neg ok,window hw,readFee,first,membership codes]
    cases missing s r i <;> rfl

end Langton.Exclusion.Radius.Factor
