import EntryExact
import Main13

/-! Last defective starts under eventual entry. No restriction on the
number of black cells is used in this module. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000

def Quiet (s : State) (r : Nat) : Prop := ∀ n, number s r n = 0

def LastBad (s : State) (r i : Nat) : Prop :=
  ¬ atStart (run i s) r ∧ ∀ j, i < j → atStart (run j s) r

variable {s : State} {e i j r : Nat}

theorem quietIff (s : State) (r : Nat) :
    Quiet s r ↔ ∀ i, atStart (run i s) r := Thirteen.zeroIff s r

theorem quietMid (has : ∃ e, StandardAt s e) (lo : 9 ≤ r) (hi : r ≤ 12) :
    Quiet s r ↔ Nine s := by
  rw [quietIff]
  exact ⟨fun h i => shorter (h i) lo,fun h i => shorter (extend h has i) hi⟩

theorem quietTailMid (has : ∃ e, StandardAt s e) (lo : 9 ≤ r) (hi : r ≤ 12)
    (i : Nat) : Quiet (run i s) r ↔ Quiet (run i s) 9 := by
  obtain ⟨n,w⟩ := has
  exact (quietMid ⟨n,continueAt w i⟩ lo hi).trans (quietIff _ _).symm

theorem forcedNow (later : StandardAt s e) (h : Thirteen.Good s) : StandardAt s 0 := by
  rcases Thirteen.dichotomy s h with now|⟨t,axial⟩
  · exact now
  have eq := periodicAfter later (t+28*e) (by omega)
  rw [Nat.add_assoc,axial,axial] at eq
  unfold Thirteen.push axis at eq
  rw [show (21+28*e)%28=21 by omega,show (21+(28*e+104))%28=13 by omega] at eq
  contradiction

theorem quietLong (has : ∃ e, StandardAt s e) (lo : 13 ≤ r) :
    Quiet s r ↔ StandardAt s 0 := by
  obtain ⟨n,w⟩ := has
  rw [quietIff]
  exact ⟨fun h => forcedNow w (fun i => shorter (h i) lo),fun h => Thirteen.allFactors h r⟩

theorem StandardAt.later (start : StandardAt s e) (ge : e ≤ i) : StandardAt s i := by
  have w := continueAt start (i-e)
  unfold StandardAt at w
  rw [← run_split,show i-e+e=i by omega] at w
  exact w

theorem Exact.when (a : Exact s e) : StandardAt s i ↔ e ≤ i := by
  constructor
  · intro h
    by_cases early : i < e
    · exact False.elim (a.2 i early h)
    · omega
  · exact a.1.later

theorem Exact.unique (a : Exact s e) (b : Exact s i) : e=i :=
  Nat.le_antisymm (a.when.mp b.1) (b.when.mp a.1)

theorem quietTailLong (entry : Exact s e) (lo : 13 ≤ r) (i : Nat) :
    Quiet (run i s) r ↔ e ≤ i :=
  (quietLong ⟨e,continueAt entry.1 i⟩ lo).trans entry.when

theorem afterIff (s : State) (i r : Nat) :
    Quiet (run i s) r ↔ ∀ j, i ≤ j → atStart (run j s) r := by
  rw [quietIff]
  constructor
  · intro h j le
    rw [show j=i+(j-i) by omega,run_split]
    exact h _
  · intro h j
    rw [← run_split]
    exact h _ (by omega)

theorem lastIff (s : State) (r i : Nat) :
    LastBad s r i ↔ ¬ Quiet (run i s) r ∧ Quiet (run (i+1) s) r := by
  rw [afterIff,afterIff]
  constructor
  · rintro ⟨bad,good⟩
    exact ⟨fun all => bad (all _ (by omega)),good⟩
  · rintro ⟨fails,good⟩
    refine ⟨?_,good⟩
    intro ok
    apply fails
    intro j le
    by_cases same : i=j
    · rwa [← same]
    · exact good j (by omega)

/-- For each starting index, the last violation predicate agrees
for all four lengths, including when there is no violation. -/
theorem lastMid (has : ∃ e, StandardAt s e) (lo : 9 ≤ r) (hi : r ≤ 12) (i : Nat) :
    LastBad s r i ↔ LastBad s 9 i := by
  rw [lastIff,lastIff,quietTailMid has lo hi,quietTailMid has lo hi]

theorem lastLong (entry : Exact s e) (lo : 13 ≤ r) (i : Nat) :
    LastBad s r i ↔ e=i+1 := by
  rw [lastIff,quietTailLong entry lo,quietTailLong entry lo]
  omega

#print axioms quietMid
#print axioms quietTailMid
#print axioms quietTailLong
#print axioms lastMid
#print axioms lastLong
end Langton.Entry
