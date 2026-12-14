import NineEntryFive
import NineEntryWitness

/-! Two checks on the lower endpoint. The short word isolates one
bad start. The 71-bit word needs only five initial black cells. -/
namespace Langton.Nine
open Entry Windows Guard
set_option maxRecDepth 60000
set_option maxHeartbeats 160000000

def window8 (w : Word) := (List.range 104).any (fun p => stdWord p 8 == w)

theorem gate8 (s : State) : window8 (see 8 s) = true ↔ atStart s 8 := by
  simp only [window8,List.any_eq_true,List.mem_range,beq_iff_eq,atStart,legal]
  exact exists_congr fun p => and_congr_right fun _ => eq_comm.trans (see_std s p 8)

def smallWindow (i r : Nat) := ((first71++stdWord 0 11).drop i).take r

theorem first8 : ∀ i : Fin 71, window8 (smallWindow i 8) = true := by decide

theorem first9 : ∀ i : Fin 71,
    gate (smallWindow i 9) = decide (i.val ≠ 41 ∧ i.val ≠ 49 ∧ i.val ≠ 54) := by decide

theorem smallView {i r : Nat} (hi : i < 71) (hr : r ≤ 12) :
    see r (run i five) = smallWindow i r := by
  have begin : see 11 (run first71.length five) = (stdWord 0 11).take 11 := by
    rw [(see_std _ 0 _).mpr (fun j _ => fiveWord.2 j)]
    decide
  have eq := alongBridge fiveWord.1 begin i (by rw [fiveData.1]; exact hi)
  rw [← seeTake _ r 12 hr,eq,List.take_take,Nat.min_eq_left hr]
  rfl

theorem fiveQuiet : Quiet five 8 := by
  apply (quietIff _ _).mpr
  intro i
  by_cases early : i < 71
  · rw [← gate8,smallView early (by decide)]
    exact first8 ⟨i,early⟩
  · exact Thirteen.allFactors (fiveEntry.1.later (show 71 ≤ i by omega)) 8 0

theorem fiveSites (i : Nat) :
    atStart (run i five) 9 ↔ i ≠ 41 ∧ i ≠ 49 ∧ i ≠ 54 := by
  by_cases early : i < 71
  · rw [← gate_iff,smallView early (by decide)]
    have cert : gate (smallWindow i 9) = decide (i ≠ 41 ∧ i ≠ 49 ∧ i ≠ 54) :=
      first9 ⟨i,early⟩
    rw [cert,decide_eq_true_eq]
  · exact ⟨by intros; omega,fun _ =>
      Thirteen.allFactors (fiveEntry.1.later (show 71 ≤ i by omega)) 9 0⟩

theorem fiveSharp :
    five.head = origin ∧ Mass five 5 ∧ Quiet five 8 ∧
    LastBad five 9 54 ∧ Exact five 71 := by
  refine ⟨rfl,fiveMass,fiveQuiet,⟨?_,?_⟩,fiveEntry⟩
  · rw [fiveSites]; omega
  · intro j hj
    rw [fiveSites]; omega

#print axioms fiveSites
#print axioms fiveSharp
end Langton.Nine
