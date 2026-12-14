import EntryWindows
import EntryAudit

/-! Public statements for the conditional optimum. Positions and headings
are normalized for uniqueness. The upper bound itself needs no normalization. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000

/-- Finite support, normalized ant, no defective starts and *eventual* entry. -/
def Feasible (s : State) (m r : Nat) : Prop :=
  s.head = origin ∧ Mass s m ∧ Quiet s r ∧ ∃ e, StandardAt s e

variable {s t : State} {m r e : Nat}

theorem Feasible.nine (h : Feasible s m r) (lo : 9 ≤ r) : Nine s :=
  fun i => shorter ((quietIff _ _).mp h.2.2.1 i) lo

theorem Feasible.bound (h : Feasible s m r) (lo : 9 ≤ r) :
    ∃ e, Exact s e ∧ Limit s m e :=
  conditionalUpper h.2.1 (h.nine lo) h.2.2.2

theorem seedFeasible (hm : 11 ≤ m) (hi : r ≤ 12) : Feasible (seed m) m r := by
  obtain ⟨⟨mass,_,entry⟩,legal⟩ := attained m hm
  exact ⟨rfl,mass,(quietIff _ _).mpr (fun i => shorter (legal i) hi),_,entry.1⟩

theorem feasibleIff (m r : Nat) (lo : 9 ≤ r) (hi : r ≤ 12) :
    (∃ s, Feasible s m r) ↔ 11 ≤ m := by
  constructor
  · rintro ⟨s,h⟩
    obtain ⟨_,_,result⟩ := h.bound lo
    exact result.1
  · exact fun hm => ⟨seed m,seedFeasible hm hi⟩

theorem sameState (same : s.head = t.head) (paint : s.tape = t.tape) : s=t := by
  cases s
  cases t
  exact State.mk.injEq _ _ _ _ |>.mpr ⟨same,paint⟩

theorem atMaximum (h : Feasible s m r) (lo : 9 ≤ r) (entry : Exact s e) :
    e ≤ latest m ∧ (e = latest m ↔ s = seed m) := by
  have result := upper h.2.1 (h.nine lo) entry
  have best := (attained m result.1).1
  refine ⟨result.2.1,?_⟩
  constructor
  · intro equal
    rw [equal] at entry
    have here : Maximizer s m := ⟨h.2.1,h.nine lo,entry⟩
    exact sameState h.1 (uniqueTape here best h.1)
  · intro same
    rw [same] at entry
    exact entry.unique best.2.2

/-- The finite-support maximizer at the normalized pose is precisely
the displayed initial tape. The statement quantifies over the entire
initial tape, not just its restriction to the ant's visited set. -/
theorem exactMaximum (m r : Nat) (hm : 11 ≤ m) (lo : 9 ≤ r) (hi : r ≤ 12) :
    Feasible (seed m) m r ∧ Exact (seed m) (latest m) ∧
    (∀ s, Feasible s m r →
      ∃ e, Exact s e ∧ e ≤ latest m ∧ (e = latest m ↔ s = seed m)) := by
  refine ⟨seedFeasible hm hi,(attained m hm).1.2.2,?_⟩
  intro s h
  obtain ⟨i,w,_⟩ := h.bound lo
  exact ⟨i,w,atMaximum h lo w⟩

theorem uniqueMaximum (m r : Nat) (lo : 9 ≤ r) (hi : r ≤ 12) :
    (∃ s, (Feasible s m r ∧ Exact s (latest m)) ∧
       ∀ t, Feasible t m r ∧ Exact t (latest m) → t=s) ↔ 11 ≤ m := by
  constructor
  · rintro ⟨s,⟨h,_⟩,_⟩
    exact (feasibleIff m r lo hi).mp ⟨s,h⟩
  · intro hm
    obtain ⟨h,w,_⟩ := exactMaximum m r hm lo hi
    exact ⟨seed m,⟨h,w⟩,fun _ z => (atMaximum z.1 lo z.2).2.mp rfl⟩

theorem parity (k : Nat) :
    latest (11+2*k) = 35+24*k ∧ latest (12+2*k) = 38+24*k := by
  unfold latest
  split <;> split <;> omega

theorem peakWords (k : Nat) :
    Complete (seed (11+2*k)) (C ++ copies A (k+1)) 0 ∧
    Complete (seed (12+2*k)) (Q ++ copies A (k+1)) 0 := by
  constructor
  · obtain ⟨n,_,⟨same,w⟩|⟨same,w⟩⟩ := (seedPattern (11+2*k) (by omega)).2
    · rwa [show k+1=n by omega]
    · omega
  · obtain ⟨n,_,⟨same,w⟩|⟨same,w⟩⟩ := (seedPattern (12+2*k) (by omega)).2
    · omega
    · rwa [show k+1=n by omega]

#print axioms seedData
#print axioms seedFeasible
#print axioms feasibleIff
#print axioms atMaximum
#print axioms exactMaximum
#print axioms uniqueMaximum
#print axioms parity
#print axioms peakWords
end Langton.Entry
