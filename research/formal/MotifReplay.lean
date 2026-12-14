import MotifCore
import Deep
import Short

/-!
One traversal per input. The whole count includes the next ten reads
after the pump cutoff. The strip total counts departures before that
cutoff. All concrete tapes are the same row-major masks used in the
original proofs.
-/
namespace Langton.Motif
open Replay

def shortTotal (j : Fin 17) (n : Nat) : Nat :=
  [517,290,299,299,285,356,976,339,852,310,312,309,309,498,599,504,299][j.val]?.getD 0 + n

def deepTotal (n : Nat) : Nat :=
  [3060,2599,3024,2637,2532,2998,2861,3183,2873,3992][n%10]?.getD 0 + 63*(n/10)

theorem deep_step (n : Nat) : deepTotal (n+10) = deepTotal n + 63 := by
  unfold deepTotal
  rw [show (n+10)%10 = n%10 by omega]
  omega

private def localPay (c d : Int) (s : State) : Nat :=
  if low d s.head && !(low c s.head) then fee pay s else 0

private def scan (c d : Int) : Nat → Packed → Nat → Nat → Nat × Nat
  | 0, a, u, v => (score (fee pay) 10 a u,v)
  | m+1, a, u, v =>
    let f := fee pay (view a)
    scan c d m (tick a) (u+f) (v+if low d a.head && !(low c a.head) then f else 0)

private theorem weight_pay (m : Nat) (s : State) :
    weight (fee pay) m s = cost pay m s := by
  induction m generalizing s with
  | zero => rfl
  | succ m ih => rw [cost,weight,ih]

private theorem scan_spec (c d : Int) (m : Nat) (a : Packed) (u v : Nat) :
    scan c d m a u v =
      (u + cost pay (m+10) (view a), v + weight (localPay c d) m (view a)) := by
  induction m generalizing a u v with
  | zero => rw [scan,score_spec,weight_pay]; rfl
  | succ m ih =>
    rw [scan,ih,tick_spec,Nat.succ_add,cost,weight,Nat.add_assoc,Nat.add_assoc]
    rfl

private def check (c d : Int) (m : Nat) (a : Packed) := scan c d m a 0 0

private theorem check_spec (c d : Int) (m : Nat) (a : Packed) {s : State} (h : view a = s) :
    check c d m a = (cost pay (m+10) s,weight (localPay c d) m s) := by
  rw [check,scan_spec,h,Nat.zero_add,Nat.zero_add]

private def board (mask : Nat) (p : Point) : Packed :=
  ⟨origin,Std.HashSet.ofList (Deep.maskCells mask p)⟩

private def shortStart (j : Fin 17) :=
  board (Short.row j).mask (Short.row j).anchor

private theorem view_short (j : Fin 17) : view (shortStart j) = Short.base j :=
  congrArg (State.mk origin) (funext fun p =>
    Std.HashSet.contains_ofList (l := Deep.maskCells (Short.row j).mask (Short.row j).anchor) (k := p))

private def deepStart (n : Nat) := board 0x4238 (Deep.boxAnchor n)

private theorem view_deep (n : Nat) : view (deepStart n) = Deep.seed n := by
  unfold deepStart board view
  apply congrArg (State.mk origin)
  funext p
  rw [Bool.eq_iff_iff,Std.HashSet.contains_ofList,List.contains_iff_mem]
  exact (Deep.seed_mask n p).symm

private theorem checked :
    check 22 26 22874 start = (466,1) ∧
    (∀ j : Fin 17, check 22 26 (Short.stop j) (shortStart j) = (shortTotal j 0,1)) ∧
    (∀ j : Fin 10, check 65 105 (Deep.stop j) (deepStart (Deep.index j)) =
      (deepTotal (Deep.index j),63)) ∧
    (check 65 105 Deep.stop7 (deepStart 7)).1 = deepTotal 7 := by
  native_decide

theorem seven_base :
    cost pay (22874+10) seed1176 = 466 ∧ stripCost pay 22 22874 seed1176 = 1 := by
  have a := checked.1
  rw [check_spec _ _ _ _ start_spec,Prod.mk.injEq] at a
  exact a

theorem short_base (j : Fin 17) :
    cost pay (Short.stop j+10) (Short.base j) = shortTotal j 0 ∧
    stripCost pay 22 (Short.stop j) (Short.base j) = 1 := by
  have a := checked.2.1 j
  rw [check_spec _ _ _ _ (view_short j),Prod.mk.injEq] at a
  exact a

theorem deep_base (j : Fin 10) :
    cost pay (Deep.stop j+10) (Deep.base j) = deepTotal (Deep.index j) ∧
    wideCost pay 10 65 (Deep.stop j) (Deep.base j) = 63 := by
  have a := checked.2.2.1 j
  rw [check_spec _ _ _ _ (view_deep _),Prod.mk.injEq] at a
  exact a

theorem deep_seven :
    cost pay (Deep.stop7+10) (Deep.seed 7) = deepTotal 7 := by
  have a := checked.2.2.2
  rw [check_spec _ _ _ _ (view_deep _)] at a
  exact a

end Langton.Motif
