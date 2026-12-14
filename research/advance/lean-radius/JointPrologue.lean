import JointClockKernel
import JointCentre

/-! A translated square of anchor radius at least r cannot touch
    the open inner box during a verified prefix. The simulation may
    carry those unvisited black cells symbolically. -/

namespace Langton.Exclusion.Radius.Joint.Clock
open Motif Fast

theorem avoids {s : Shape} {p : Site} {r : Nat} {j : Job} (ok : s ∈ shapes4)
    (wide : r ≤ radius p) (inside : central r j) :
    (translates s p).contains (pos j) = false := by
  apply Bool.eq_false_iff.mpr
  intro hit
  obtain ⟨q,mem,whereAt⟩ := List.mem_map.mp (List.contains_iff_mem.mp hit)
  have xy := inside_grid ok mem
  have bound := of_decide_eq_true inside
  unfold radius at wide
  obtain ⟨x,y⟩ := Prod.mk.inj whereAt
  omega

theorem probe_sound {s : Shape} {p : Site} {r k n f limit : Nat} {j : Job}
    (ok : s ∈ shapes4) (wide : r ≤ radius p)
    (path : Mark.run n (boardAt s p) = state (translates s p) j)
    (paid : Cost.score (boardAt s p) 5 n = f)
    (done : probe r limit k n f j) :
    limit ≤ Cost.score (boardAt s p) 5 (n+k) := by
  induction k generalizing n f j with
  | zero =>
    rw [Nat.add_zero,paid]
    exact of_decide_eq_true done
  | succ k ih =>
    rw [probe,Bool.and_eq_true,Bool.and_eq_true] at done
    have clear := avoids ok wide done.1.1
    have move : Mark.run (n+1) (boardAt s p) = state (translates s p) (Exclusion.tick 512 j) := by
      rw [mark_run_last,path,state_move done.1.2 clear]
    rw [show n+k.succ=n+1+k by omega]
    refine ih move ?_ done.2
    rw [(Cost.progress _ _).1,paid,Cost.hist,move]
    rfl

theorem distant_price (start : disks) {s : Shape} {p : Site} (ok : s ∈ shapes4)
    {f : Nat} (paid : Count 5 (boardAt s p) f) :
    (29 ≤ radius p → 182 ≤ f) ∧ (33 ≤ radius p → 199 ≤ f) := by
  rw [disks,Bool.and_eq_true] at start
  have path : Mark.run 0 (boardAt s p) = state (translates s p) Exclusion.start :=
    (state_start _).symm
  constructor
  · intro wide
    exact Nat.le_trans (probe_sound ok wide path rfl start.1) (observed paid)
  · intro wide
    exact Nat.le_trans (probe_sound ok wide path rfl start.2) (observed paid)

def Key (s : Shape) (p : Site) := s = decoded 0x0CA3 ∧ p = (20,-5)
def Centre (s : Shape) (p : Site) := Key s p ∨
  ∀ e f, Onset (boardAt s p) e → Count 5 (boardAt s p) f →
    1260*e < 1260*293743 + 6912*y f (radius p)

theorem batch_sound {s : Shape} {ps : List Site} {j : Nat} {a : ByteArray}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (done : batch s ps j a) : ∀ p ∈ ps, Centre s p := by
  induction ps generalizing j a with
  | nil => simp
  | cons p ps ih =>
    rw [batch] at done
    split at done
    · contradiction
    · rename_i z found
      obtain ⟨next,_,_,_,endAt⟩ := Radius.tryBoard_sound safe low high found
      obtain ⟨ok,rest⟩ := (Bool.and_eq_true _ _).mp done
      intro q hq
      rcases List.mem_cons.mp hq with rfl | hq
      · rw [Bool.or_eq_true] at ok
        rcases ok with main|proper
        · left
          simpa only [Key,principal,Bool.and_eq_true,beq_iff_eq] using main
        · right
          intro e f time cost
          have le := time.2 _ endAt.standard
          rw [cost.eq endAt.standard,boardAt,endAt.five]
          exact Nat.lt_of_le_of_lt (Nat.mul_le_mul_left _ le) (of_decide_eq_true proper)
      · split at rest
        · exact ih (j:=1) virgin (by decide) (by decide) rest q hq
        · exact ih (j:=j+1) next (by omega) (by omega) rest q hq

def Inner := shapes4.all near = true

theorem inner_ok (ok : Inner) {s : Shape} {p : Site}
    (shape : s ∈ shapes4) (mem : p ∈ direct s) (small : radius p < 29) :
    Centre s p := by
  have tests : near s = true := List.all_eq_true.mp ok s shape
  have atsite : p ∈ inner s := List.mem_filter.mpr ⟨mem,decide_eq_true small⟩
  exact batch_sound (s:=s) (ps:=inner s) (j:=1) virgin (by decide) (by decide) tests p atsite

end Langton.Exclusion.Radius.Joint.Clock
