import NineEntryDelay
import NineEntryBridge

/-! Counting all defective starts also detects the jump from a fixed
mass calculation to unbounded delays at window lengths below nine. -/
namespace Langton.Nine
open Entry Windows Guard
set_option maxRecDepth 40000
set_option maxHeartbeats 60000000

def hitAt (d i : Nat) : Nat := if i=d then 1 else 0

theorem countOne (d n : Nat) : total (hitAt d) n = if d<n then 1 else 0 := by
  induction n with
  | zero => simp [total]
  | succ n ih =>
    rw [nextTotal,ih,hitAt]
    split <;> split <;> split <;> omega

theorem countAdd (f g : Nat → Nat) (n : Nat) :
    total (fun i => f i + g i) n = total f n + total g n := by
  induction n with
  | zero => rfl
  | succ n ih => rw [nextTotal,nextTotal f,nextTotal g,ih]; omega

theorem familyCharge (n : Nat) : charge (sixteen n) 9 = fun i =>
    hitAt 41 i + hitAt 49 i + hitAt 54 i + hitAt (77+104*n) i := by
  funext i
  by_cases h : i ≠ 41 ∧ i ≠ 49 ∧ i ≠ 54 ∧ i ≠ 77+104*n
  · rw [charge,if_pos ((familySites n i).2.mpr h)]
    simp [hitAt,h.1,h.2.1,h.2.2.1,h.2.2.2]
  · rw [charge,if_neg (fun good => h ((familySites n i).2.mp good))]
    unfold hitAt
    split <;> split <;> split <;> split <;> omega

theorem familyCount (n t : Nat) : number (sixteen n) 9 t =
    (if 41<t then 1 else 0) + (if 49<t then 1 else 0) +
    (if 54<t then 1 else 0) + (if 77+104*n<t then 1 else 0) := by
  rw [number,familyCharge,countAdd,countAdd,countAdd,countOne,countOne,countOne,countOne]

theorem exactlyFour (n t : Nat) (h : 78+104*n ≤ t) : number (sixteen n) 9 t = 4 := by
  rw [familyCount,if_pos (show 41<t by omega),if_pos (show 49<t by omega),
      if_pos (show 54<t by omega),if_pos (show 77+104*n<t by omega)]

def UniformEntry (r : Nat) : Prop :=
  ∀ m, ∃ k, ∀ s : State, Mass s m → Quiet s r → ∃ i, Exact s i ∧ i ≤ k

theorem noUniformEight {r : Nat} (h : r ≤ 8) : ¬ UniformEntry r := by
  intro bound
  obtain ⟨k,all⟩ := bound 16
  obtain ⟨s,i,_,mass,quiet,late,after⟩ := unboundedEight k
  obtain ⟨j,first,le⟩ := all s mass (cutQuiet quiet h)
  have eq := late.unique first
  omega

theorem Bridge.uniform (drop : Descent) (r : Nat) : UniformEntry r ↔ 9 ≤ r := by
  constructor
  · intro h
    by_cases ge : 9 ≤ r
    · exact ge
    · exact False.elim (noUniformEight (by omega) h)
  · intro ge m
    refine ⟨latest m,?_⟩
    intro s mass quiet
    have nine : Entry.Nine s := (quietIff _ _).mp (cutQuiet quiet ge)
    obtain ⟨i,w,_,le,_⟩ := Bridge.entryBound drop mass nine
    exact ⟨i,w,le⟩

#print axioms familyCount
#print axioms exactlyFour
#print axioms noUniformEight
#print axioms Bridge.uniform
end Langton.Nine
