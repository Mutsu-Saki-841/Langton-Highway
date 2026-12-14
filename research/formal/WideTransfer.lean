import WideBase
import Translation

namespace Langton

theorem jump_undo (d : Nat) (p : Point) : jumpPoint d (undoPoint d p) = p := by
  simp [jumpPoint, undoPoint]

theorem undo_jump (d : Nat) (p : Point) : undoPoint d (jumpPoint d p) = p := by
  simp [jumpPoint, undoPoint]

theorem jump_add (i j : Nat) (p : Point) :
    jumpPoint (i+j) p = jumpPoint j (jumpPoint i p) := by
  simp only [jumpPoint, Prod.mk.injEq]
  constructor <;> omega

theorem undo_add (i j : Nat) (p : Point) :
    undoPoint (i+j) p = undoPoint i (undoPoint j p) := by
  simp only [undoPoint, Prod.mk.injEq]
  constructor <;> omega

theorem jump_height (d : Nat) (p : Point) :
    height (jumpPoint d p) = height p + 4*(d:Int) := by
  simp only [height, jumpPoint]
  omega

theorem low_jump (c : Int) (d : Nat) (a : Head) :
    low (c+4*(d:Int)) (jumpHead d a) = low c a := by
  simp [low, jumpHead, jump_height]

theorem jumpHead_succ (d : Nat) (a : Head) :
    jumpHead (d+1) a = pushHead (jumpHead d a) := by
  simp only [jumpHead, pushHead, jump_add]
  rfl

theorem jumpState_succ (d : Nat) (s : State) :
    jumpState (d+1) s = shift (jumpState d s) := by
  simp only [jumpState, shift, jumpHead_succ, undo_add]
  rfl

theorem jumpState_zero (s : State) : jumpState 0 s = s := by
  simp [jumpState, jumpHead, jumpPoint, undoPoint]

theorem pullState_zero (s : State) : pullState 0 s = s := by
  simp [pullState, jumpPoint, undoPoint]

theorem jump_pull (d : Nat) (s : State) : jumpState d (pullState d s) = s := by
  simp [jumpState, jumpHead, pullState, jump_undo]

theorem pull_jump (d : Nat) (s : State) : pullState d (jumpState d s) = s := by
  simp [jumpState, jumpHead, pullState, undo_jump]

theorem run_jumpState (d n : Nat) (s : State) :
    run n (jumpState d s) = jumpState d (run n s) := by
  induction d with
  | zero => rw [jumpState_zero, jumpState_zero]
  | succ d ih => rw [jumpState_succ, Seam.run_shift, ih, jumpState_succ]

theorem step_jumpState (d : Nat) (s : State) :
    step (jumpState d s) = jumpState d (step s) :=
  run_jumpState d 1 s

theorem step_pullState (d : Nat) (s : State) :
    step (pullState d s) = pullState d (step s) := by
  have eq := congrArg (pullState d) (step_jumpState d (pullState d s))
  rw [jump_pull, pull_jump] at eq
  exact eq.symm

theorem bit_pullState (d : Nat) (s : State) : bit (pullState d s) = bit s := by
  simp [bit, black, pullState, jump_undo]

theorem fee_pullState (illegal : Nat → Nat) (d : Nat) (s : State) :
    fee illegal (pullState d s) = fee illegal s := by
  simp only [fee, bit_pullState]
  rfl

theorem run_pullState (d n : Nat) (s : State) :
    run n (pullState d s) = pullState d (run n s) := by
  have eq := congrArg (pullState d) (run_jumpState d n (pullState d s))
  rw [jump_pull, pull_jump] at eq
  exact eq.symm

theorem cost_pullState (illegal : Nat → Nat) (d n : Nat) (s : State) :
    cost illegal n (pullState d s) = cost illegal n s := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih => rw [cost, cost, fee_pullState, step_pullState, ih]

namespace RightAgree
open Seam
variable {c : Int} {s t : State}

theorem black_eq (h : RightAgree c s t) (ht : low c t.head = false) :
    black s = black t := by
  unfold black
  rw [h.1]
  exact h.2 _ (by simpa [low] using ht)

theorem bit_eq (h : RightAgree c s t) (ht : low c t.head = false) :
    bit s = bit t := by
  simp only [bit, h.black_eq ht]

theorem fee_eq (h : RightAgree c s t) (illegal : Nat → Nat)
    (ht : low c t.head = false) : fee illegal s = fee illegal t := by
  simp only [fee, h.1, h.bit_eq ht]

theorem step_eq (h : RightAgree c s t) (ht : low c t.head = false) :
    RightAgree c (step s) (step t) := by
  have bound : c ≤ height t.head.pos := by simpa [low] using ht
  constructor
  · simp only [step, h.1, h.black_eq ht]
  · intro p hp
    simp only [step, flip, h.1, h.2 p hp, h.2 _ bound]

/-- A suffix living on the terminal side is unaffected by the seam.
Record not only its state and cost, but also exactly which visits it adds. -/
theorem suffix (h : RightAgree c s t) (illegal : Nat → Nat) (n : Nat)
    (stay : ∀ i, i < n → low c (run i t).head = false) :
    RightAgree c (run n s) (run n t) ∧ cost illegal n s = cost illegal n t ∧
    visits c true n s = [] ∧ visits c false n s = visits c false n t := by
  induction n generalizing s t with
  | zero => exact ⟨h, rfl, rfl, rfl⟩
  | succ n ih =>
    have h0 : low c t.head = false := stay 0 (Nat.zero_lt_succ n)
    have h' : low c s.head = false := by rw [h.1, h0]
    have e : event s = event t := by simp only [event, h.1, h.black_eq h0]
    obtain ⟨a,b,d,f⟩ := ih (h.step_eq h0) (fun i hi => stay (i+1) (Nat.succ_lt_succ hi))
    refine ⟨a, ?_, ?_, ?_⟩
    · rw [cost, cost, h.fee_eq illegal h0, b]
    · simp [visits, h', d]
    · simp [visits, h', h0, e, f]

theorem run_of_low (h : RightAgree c s t) (n : Nat)
    (stay : ∀ i, i < n → low c (run i t).head = false) :
    RightAgree c (run n s) (run n t) :=
  (h.suffix (fun _ => 0) n stay).1

theorem cost_of_low (h : RightAgree c s t) (illegal : Nat → Nat) (n : Nat)
    (stay : ∀ i, i < n → low c (run i t).head = false) :
    cost illegal n s = cost illegal n t :=
  (h.suffix illegal n stay).2.1

end RightAgree
end Langton
