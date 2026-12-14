import Sharp13

/-! Consequences for all colourings and the precise zero-defect statements. -/
namespace Langton.Thirteen
open Windows Guard

def StandardNow (s : State) : Prop :=
  ∃ p, p < 104 ∧ ∀ t, reads s t = letter (p+t)

theorem constantBranch (s : State) (h : Good s)
    (right : pack (reads s) 14 = 14871) (i : Nat) :
    reads s i = push i := by
  induction i using Nat.strongRecOn generalizing s with
  | ind i ih =>
    obtain ⟨word,next⟩ := forced h right
    by_cases early : i < 28
    · exact word i early
    have later := ih (i-28) (by omega) (run 28 s) (h.later 28) next
    rw [reads,show i = 28+(i-28) by omega,run_split]
    rw [reads] at later
    rw [later]
    unfold push axis
    rw [show (21+(28+(i-28)))%28 = (21+(i-28))%28 by omega]

/-- This local-to-global implication does not assume finite support. -/
theorem axial (s : State) (h : Good s) (bad : ¬ atStart s 14) :
    ∀ i, reads s i = push i := by
  rcases classify h with ok|left|right
  · exact False.elim (bad ok)
  · exact False.elim (noLeft h left)
  · exact constantBranch s h right

theorem dichotomy (s : State) (h : Good s) :
    StandardNow s ∨ ∃ i, ∀ t, reads s (i+t) = push t := by
  by_cases all : ∀ i, atStart (run i s) 14
  · exact Or.inl (fromHere s all)
  · obtain ⟨i,bad⟩ := Classical.not_forall.mp all
    refine Or.inr ⟨i,?_⟩
    intro t
    rw [reads,run_split]
    exact axial _ (h.later i) bad t

theorem zeroIff (s : State) (r : Nat) :
    (∀ n, number s r n = 0) ↔ ∀ i, atStart (run i s) r := by
  constructor
  · intro h i
    have e := h (i+1)
    unfold number at e
    rw [nextTotal] at e
    have last : charge s r i = 0 := by omega
    simpa [charge] using last
  · intro h n
    unfold number
    induction n with
    | zero => rfl
    | succ n ih => rw [nextTotal,ih]; simp [charge,h n]

theorem allFactors {s : State} (h : StandardNow s) (r i : Nat) :
    atStart (run i s) r := by
  obtain ⟨p,_,hp⟩ := h
  refine ⟨(p+i)%104,by omega,?_⟩
  intro t _
  rw [reads,← run_split,turnPhase,Nat.add_assoc]
  exact hp _

/-- No bad 13-start anywhere iff the entire infinite trace is standard. -/
theorem zeroThirteen (s : State) (hs : FiniteInk s) :
    (∀ n, number s 13 n = 0) ↔ StandardNow s := by
  rw [zeroIff]
  exact ⟨finiteThirteen s hs,fun h => allFactors h 13⟩

theorem laterStandard : StandardNow (step small) := by
  refine ⟨0,by decide,?_⟩
  intro i
  rw [Nat.zero_add]
  have a := afterOne i
  rw [reads,run_split] at a
  exact a

theorem onlyOne (n : Nat) : number small 13 (n+1) = 1 := by
  induction n with
  | zero => simp [number,total,charge,run,failsThirteen]
  | succ n ih =>
    have good : atStart (run (n+1) small) 13 := allFactors laterStandard 13 n
    unfold number at *
    rw [nextTotal,ih]
    simp [charge,good]

/-- Exactly one transient step at the normalized explicit witness. -/
theorem sharpWitness :
    small.head = origin ∧ FiniteInk small ∧ smallCells.length = 14 ∧ smallCells.Nodup ∧
    (∀ n, number small 12 n = 0) ∧ (∀ n, number small 13 (n+1) = 1) ∧
    ¬ StandardNow small ∧ StandardNow (step small) := by
  exact ⟨rfl,smallFinite,fourteenCells.1,fourteenCells.2,
    (zeroIff _ _).mpr passesTwelve,onlyOne,
    fun h => failsThirteen (allFactors h 13 0),laterStandard⟩

theorem minimalCountWindow (r : Nat) :
    (∀ s : State, FiniteInk s → (∀ n, number s r n = 0) → StandardNow s) ↔ 13 ≤ r := by
  simp only [zeroIff]
  exact minimalFiniteWindow r

#print axioms axial
#print axioms dichotomy
#print axioms zeroThirteen
#print axioms sharpWitness
#print axioms minimalCountWindow
end Langton.Thirteen
