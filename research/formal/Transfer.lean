import Ant

/-!
Locality of the marked walk on the starting side of a diagonal cut.
Only the initial ink is translated in `shiftSeed`. In contrast, `shift`
translates both the head and the ink.
-/

namespace Langton

def shiftSeed (k : Nat) (s : State) : State :=
  ⟨s.head, fun p => s.tape (p.1 + 2 * (k : Int), p.2 + 2 * (k : Int))⟩

def LeftAgree (c : Int) (s t : State) : Prop :=
  s.head = t.head ∧ ∀ p, height p < c → s.tape p = t.tape p

namespace LeftAgree
variable {c : Int} {s t : State}

theorem black_eq (h : LeftAgree c s t) (ht : low c t.head = true) :
    black s = black t := by
  unfold black
  rw [h.1]
  exact h.2 _ (of_decide_eq_true ht)

theorem bit_eq (h : LeftAgree c s t) (ht : low c t.head = true) :
    bit s = bit t := by
  simp only [bit, h.black_eq ht]

theorem fee_eq (h : LeftAgree c s t) (illegal : Nat → Nat)
    (ht : low c t.head = true) : fee illegal s = fee illegal t := by
  simp only [fee, h.1, h.bit_eq ht]

theorem step_eq (h : LeftAgree c s t) (ht : low c t.head = true) :
    LeftAgree c (step s) (step t) := by
  constructor
  · simp only [step, h.1, h.black_eq ht]
  · intro p hp
    simp only [step, flip, h.1, h.2 p hp, h.2 _ (of_decide_eq_true ht)]

theorem run_of_low (h : LeftAgree c s t) (n : Nat)
    (stay : ∀ i, i < n → low c (run i t).head = true) :
    LeftAgree c (run n s) (run n t) := by
  induction n generalizing s t with
  | zero => exact h
  | succ n ih =>
    apply ih (h.step_eq (stay 0 (Nat.zero_lt_succ n)))
    exact fun i hi => stay (i+1) (Nat.succ_lt_succ hi)

theorem cost_of_low (h : LeftAgree c s t) (illegal : Nat → Nat) (n : Nat)
    (stay : ∀ i, i < n → low c (run i t).head = true) :
    cost illegal n s = cost illegal n t := by
  induction n generalizing s t with
  | zero => rfl
  | succ n ih =>
    have low0 : low c t.head = true := stay 0 (Nat.zero_lt_succ n)
    rw [cost, cost, h.fee_eq illegal low0]
    exact congrArg (fee illegal t + ·) (ih (h.step_eq low0)
      (fun i hi => stay (i+1) (Nat.succ_lt_succ hi)))

end LeftAgree
end Langton
