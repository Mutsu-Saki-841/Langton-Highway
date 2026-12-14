import RadiusLongWords

/-! The fifth component permits a finite, non-growing good run.
    Accounting for every start at length 104 is enough to rule out
    omitted components simultaneously at all larger lengths. -/

namespace Langton.Exclusion.Radius.Factor
open Motif

def excess (s : State) (d i : Nat) : Bool :=
  !missing s (104+d) i && decide (serial s i < 1 ∨ 5 < serial s i)

theorem pointwise (s : State) (d i : Nat) :
    (if missing s (104+d) i then 1 else 0 : Nat) +
    (if piece s 1 d i then 1 else 0) + (if piece s 2 d i then 1 else 0) +
    (if piece s 3 d i then 1 else 0) + (if piece s 4 d i then 1 else 0) +
    (if piece s 5 d i then 1 else 0) + (if excess s d i then 1 else 0) = 1 := by
  cases h : missing s (104+d) i
  · simp only [piece,excess,h,Bool.not_false,Bool.true_and,
      beq_iff_eq,decide_eq_true_eq]
    generalize serial s i = a
    have all : a=1 ∨ a=2 ∨ a=3 ∨ a=4 ∨ a=5 ∨ (a<1 ∨ 5<a) := by omega
    rcases all with rfl|rfl|rfl|rfl|rfl|out
    · decide
    · decide
    · decide
    · decide
    · decide
    · rw [if_pos out]
      simp [show a≠1 by omega,show a≠2 by omega,show a≠3 by omega,
        show a≠4 by omega,show a≠5 by omega]
  · simp [piece,excess,h]

theorem partition (s : State) (d n : Nat) :
    defects s (104+d) n + amount (piece s 1 d) n + amount (piece s 2 d) n +
      amount (piece s 3 d) n + amount (piece s 4 d) n + amount (piece s 5 d) n +
      amount (excess s d) n = n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [Cost.defects_add,amount_next]
    have regroup (a b c f g h i A B C F G H I : Nat) :
        (a+A)+(b+B)+(c+C)+(f+F)+(g+G)+(h+H)+(i+I) =
        (a+b+c+f+g+h+i)+(A+B+C+F+G+H+I) := by omega
    rw [regroup,ih,pointwise]

theorem excess_le (s : State) (d n : Nat) :
    amount (excess s d) n ≤ amount (excess s 0) n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    have step : excess s d n → excess s 0 n := by
      simp only [excess,Bool.and_eq_true,Bool.not_eq_true',decide_eq_true_eq]
      exact fun z => ⟨consecutive.mp z.1 0 (by omega),z.2⟩
    rw [amount_next,amount_next]
    by_cases h : excess s d n
    · rw [if_pos h,if_pos (step h)]; omega
    · rw [if_neg h]; omega

def retained (m : Nat → Nat) (d : Nat) :=
  (m 1 - d) + (m 2 - d) + (m 3 - d) + (m 4 - d) + (m 5 - d)

theorem complete {s : State} {e : Nat} (initial : s.head.hist = 1)
    (start : StandardFrom s e) (least : ∀ i, StandardFrom s i → e ≤ i)
    {m : Nat → Nat} (labelled : ∀ a : Nat, 1 ≤ a → a ≤ 5 → amount (classAt s a) e = m a)
    (whole : defects s 104 e + retained m 0 = e) (d : Nat) :
    defects s (104+d) e + retained m d = e := by
  have total (k : Nat) :
      defects s (104+k) e + retained m k + amount (excess s k) e = e := by
    have z := partition s k e
    rw [piece_count initial start least,piece_count initial start least,
      piece_count initial start least,piece_count initial start least,
      piece_count initial start least,labelled 1 (by decide) (by decide),
      labelled 2 (by decide) (by decide),labelled 3 (by decide) (by decide),
      labelled 4 (by decide) (by decide),labelled 5 (by decide) (by decide)] at z
    simpa only [retained,Nat.add_assoc] using z
  have before := total 0
  rw [Nat.add_zero,whole] at before
  have after := total d
  have limit := excess_le s d e
  omega

end Langton.Exclusion.Radius.Factor
