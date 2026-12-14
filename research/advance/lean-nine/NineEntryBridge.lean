import NineLangPrune
import NineEntryExamples

/-! Removing eventuality from the entry theorem once a strict descent
has been proved. Quiet uses the prefix count, so an infinite number
of violations poses no problem for the tail equivalences. -/
namespace Langton.Nine
open Entry Windows Guard Thirteen
set_option maxRecDepth 40000
set_option maxHeartbeats 60000000

def Admissible (s : State) (m r : Nat) : Prop :=
  s.head = origin ∧ Mass s m ∧ Quiet s r

variable {s : State} {m r e : Nat}

theorem asFinite (a : Mass s m) : FiniteInk s := by
  obtain ⟨l,_,_,all⟩ := a
  exact ⟨l,fun q b => (all q).mp b⟩

theorem cutQuiet (h : Quiet s r) {k : Nat} (le : k ≤ r) : Quiet s k :=
  (quietIff _ _).mpr (fun i => shorter ((quietIff _ _).mp h i) le)

theorem noLast (h : Quiet s r) (i : Nat) : ¬ LastBad s r i :=
  fun bad => bad.1 ((quietIff _ _).mp h i)

theorem longNow (fin : FiniteInk s) (lo : 13 ≤ r) :
    Quiet s r ↔ StandardAt s 0 :=
  ⟨fun h => (zeroThirteen s fin).mp (cutQuiet h lo),
    fun h => (quietIff _ _).mpr (allFactors h r)⟩

theorem lastIsEntry (fin : FiniteInk s) (lo : 13 ≤ r) (i : Nat) :
    LastBad s r i ↔ Exact s (i+1) := by
  rw [lastIff,longNow (finiteRun fin i) lo,longNow (finiteRun fin (i+1)) lo]
  change (¬StandardAt s i ∧ StandardAt s (i+1)) ↔ Exact s (i+1)
  constructor
  · rintro ⟨no,yes⟩
    exact ⟨yes,fun j lt before => no (before.later (by omega))⟩
  · exact fun h => ⟨h.2 i (by omega),h.1⟩

theorem smallNine : Quiet small 9 :=
  (quietIff _ _).mpr (fun i => shorter (passesTwelve i) (by decide))

theorem smallEntry : Exact small 1 := by
  refine ⟨⟨0,by decide,?_⟩,?_⟩
  · intro i
    rw [← read_split,afterOne,Nat.zero_add]
  · intro j lt before
    rw [show j=0 by omega] at before
    exact failsThirteen (allFactors before 13 0)

namespace Bridge

theorem quiet (drop : Descent) (fin : FiniteInk s) (lo : 9 ≤ r) (hi : r ≤ 12) :
    Quiet s r ↔ Quiet s 9 := by
  refine ⟨fun h => cutQuiet h lo,?_⟩
  intro h
  have nine : Entry.Nine s := (quietIff _ _).mp h
  exact (quietMid (viaDescent drop fin nine) lo hi).mpr nine

theorem last (drop : Descent) (fin : FiniteInk s) (lo : 9 ≤ r) (hi : r ≤ 12) (i : Nat) :
    LastBad s r i ↔ LastBad s 9 i := by
  rw [lastIff,lastIff,quiet drop (finiteRun fin i) lo hi,
      quiet drop (finiteRun fin (i+1)) lo hi]

theorem quietRange (drop : Descent) (r : Nat) :
    (∀ t : State, FiniteInk t → (Quiet t r ↔ Quiet t 9)) ↔ 9 ≤ r ∧ r ≤ 12 := by
  constructor
  · intro h
    constructor
    · by_cases lo : 9 ≤ r
      · exact lo
      · have bad := (h shortSeed shortFinite).mp (cutQuiet shortQuiet (by omega))
        exact False.elim (noLast bad _ shortSharp.2.2.2.1)
    · by_cases hi : r ≤ 12
      · exact hi
      · have bad := (h small smallFinite).mpr smallNine
        exact False.elim (smallEntry.2 0 (by decide) ((longNow smallFinite (by omega)).mp bad))
  · exact fun k _ fin => quiet drop fin k.1 k.2

theorem lastRange (drop : Descent) (r : Nat) :
    (∀ t : State, FiniteInk t → ∀ i, LastBad t r i ↔ LastBad t 9 i) ↔
    9 ≤ r ∧ r ≤ 12 := by
  constructor
  · intro h
    constructor
    · by_cases lo : 9 ≤ r
      · exact lo
      · have bad := (h shortSeed shortFinite 0).mpr shortSharp.2.2.2.1
        exact False.elim (noLast (cutQuiet shortQuiet (by omega)) _ bad)
    · by_cases hi : r ≤ 12
      · exact hi
      · have bad := (h small smallFinite 0).mp
          ((lastIsEntry smallFinite (by omega) _).mpr smallEntry)
        exact False.elim (noLast smallNine _ bad)
  · exact fun k _ fin => last drop fin k.1 k.2

theorem entryBound (drop : Descent) (mass : Mass s m) (leg : Entry.Nine s) :
    ∃ i, Exact s i ∧ Limit s m i :=
  conditionalUpper mass leg (viaDescent drop (asFinite mass) leg)

theorem removeCondition (drop : Descent) (lo : 9 ≤ r) :
    Admissible s m r ↔ Feasible s m r := by
  constructor
  · rintro ⟨pose,mass,no⟩
    exact ⟨pose,mass,no,viaDescent drop (asFinite mass) ((quietIff _ _).mp (cutQuiet no lo))⟩
  · exact fun h => ⟨h.1,h.2.1,h.2.2.1⟩

theorem existsIff (drop : Descent) (m r : Nat) (lo : 9 ≤ r) (hi : r ≤ 12) :
    (∃ t, Admissible t m r) ↔ 11 ≤ m := by
  simp only [removeCondition drop lo]
  exact feasibleIff m r lo hi

theorem maximum (drop : Descent) (m r : Nat) (hm : 11 ≤ m) (lo : 9 ≤ r) (hi : r ≤ 12) :
    Admissible (Entry.seed m) m r ∧ Exact (Entry.seed m) (latest m) ∧
    (∀ t, Admissible t m r →
      ∃ i, Exact t i ∧ i ≤ latest m ∧ (i = latest m ↔ t = Entry.seed m)) := by
  simp only [removeCondition drop lo]
  exact exactMaximum m r hm lo hi

theorem unique (drop : Descent) (m r : Nat) (lo : 9 ≤ r) (hi : r ≤ 12) :
    (∃ t, (Admissible t m r ∧ Exact t (latest m)) ∧
       ∀ u, Admissible u m r ∧ Exact u (latest m) → u=t) ↔ 11 ≤ m := by
  simp only [removeCondition drop lo]
  exact uniqueMaximum m r lo hi

end Bridge

#print axioms lastIsEntry
#print axioms Bridge.quietRange
#print axioms Bridge.lastRange
#print axioms Bridge.maximum
end Langton.Nine
