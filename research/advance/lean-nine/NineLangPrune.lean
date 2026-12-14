import NineLangCycle

/-! A failing triple on a tail without E would have a failing
neighbour of strictly smaller elimination age. After three previous
blocks are available this is impossible. -/
namespace Langton.Nine
open Entry Windows Thirteen
set_option maxRecDepth 40000
set_option maxHeartbeats 60000000

theorem memFour {x : Token} (h : x ≠ .e) : x ∈ four := by
  cases x <;> simp_all [four]

def NoE (c : Chain) (k : Nat) : Prop := ∀ j, k ≤ j → c.name j ≠ .e

def Chain.pass (c : Chain) (i : Nat) :=
  ok (c.name i) (c.name (i+1)) (c.name (i+2))

def Chain.time (c : Chain) (i : Nat) :=
  age (c.name i) (c.name (i+1)) (c.name (i+2))

variable {c : Chain} {i k : Nat}

theorem rejected (free : NoE c k) (le : k ≤ i) (bad : c.pass i ≠ true) :
    (1 ≤ c.time i ∧ c.time i ≤ 3) ∧
    (left (c.name i) (c.name (i+1)) (c.name (i+2)) = true ∨
     right (c.name i) (c.name (i+1)) (c.name (i+2)) = true) := by
  have x := List.all_eq_true.mp checkFour _ (memFour (free i le))
  have y := List.all_eq_true.mp x _ (memFour (free (i+1) (by omega)))
  have z := List.all_eq_true.mp y _ (memFour (free (i+2) (by omega)))
  unfold Chain.pass at bad
  simp only [rule,Bool.or_eq_true,Bool.and_eq_true,Bool.not_eq_true',decide_eq_true_eq] at z
  exact z.resolve_left (fun h => Or.elim h bad (c.triple i).notDenied)

theorem leftDrop (free : NoE c k) (le : k ≤ i)
    (h : left (c.name (i+1)) (c.name (i+2)) (c.name (i+3)) = true) :
    c.pass i ≠ true ∧ c.time i < c.time (i+1) := by
  have t := List.all_eq_true.mp h _ (memFour (free i le))
  simp only [Bool.or_eq_true,Bool.not_eq_true'] at t
  have lower := t.resolve_right (c.four i).notDenied
  simp only [Nine.lower,Bool.and_eq_true,Bool.not_eq_true',decide_eq_true_eq] at lower
  exact ⟨Bool.not_eq_true _ |>.mpr lower.1,lower.2⟩

theorem rightDrop (free : NoE c k) (le : k ≤ i)
    (h : right (c.name i) (c.name (i+1)) (c.name (i+2)) = true) :
    c.pass (i+1) ≠ true ∧ c.time (i+1) < c.time i := by
  have t := List.all_eq_true.mp h _ (memFour (free (i+3) (by omega)))
  simp only [Bool.or_eq_true,Bool.not_eq_true'] at t
  have lower := t.resolve_right (c.four i).notDenied
  simp only [Nine.lower,Bool.and_eq_true,Bool.not_eq_true',decide_eq_true_eq] at lower
  exact ⟨Bool.not_eq_true _ |>.mpr lower.1,lower.2⟩

theorem ageDescent (free : NoE c k) (n i : Nat) (far : k+n ≤ i)
    (small : c.time i ≤ n) (bad : c.pass i ≠ true) : False := by
  induction n generalizing i with
  | zero =>
    have lower := (rejected free far bad).1.1
    omega
  | succ n ih =>
    cases i with
    | zero => omega
    | succ i =>
      rcases (rejected free (by omega) bad).2 with l|r
      · obtain ⟨prev,lt⟩ := leftDrop free (i:=i) (by omega) l
        exact ih i (by omega) (by omega) prev
      · obtain ⟨next,lt⟩ := rightDrop free (i:=i+1) (by omega) r
        exact ih (i+1+1) (by omega) (by omega) next

theorem afterThree (free : NoE c k) (i : Nat) (far : k+3 ≤ i) : c.pass i = true := by
  apply Classical.byContradiction
  intro bad
  exact ageDescent free 3 i far (rejected free (by omega) bad).1.2 bad

theorem descentOften (drop : Descent) (fin : FiniteInk (c.site 0)) : Often c := by
  intro k
  apply Classical.byContradiction
  intro absent
  have free : NoE c k := fun j le hit => absent ⟨j,le,hit⟩
  obtain ⟨F,fall⟩ := drop
  let value := fun i => F (c.site i) (c.name i) (c.name (i+1))
  obtain ⟨i,le,lowest⟩ := minimum (P:=fun i => k+3 ≤ i) value ⟨k+3,by omega⟩
  have strict : value (i+1) < value i := by
    unfold value
    rw [c.jump]
    exact fall _ _ _ _ (c.finite fin i) (afterThree free i le) (c.three i)
  exact (Nat.not_lt_of_ge (lowest (i+1) (by omega))) strict

/-- All language and trajectory arguments, with the local potential
bound supplied separately through the descent interface. -/
theorem viaDescent (drop : Descent) {s : State} (fin : FiniteInk s)
    (leg : Entry.Nine s) : ∃ e, StandardAt s e := by
  obtain ⟨c,i,start⟩ := chainStart fin leg
  have here : FiniteInk (c.site 0) := by rw [start]; exact finiteRun fin _
  obtain ⟨j,p,hp,std⟩ := (descentOften drop here).entry
  rw [start,← run_split] at std
  exact ⟨i+j,p,hp,std⟩

#print axioms afterThree
#print axioms viaDescent
end Langton.Nine
