import WideSplice
import WideAccounting

/-!
Width 4d, left entry and right exit. Restrict the terminal comparison to
the region above the larger cut, and put both heads in the frame of the
untranslated template. The time and fee increments count the whole band.
-/

namespace Langton

open Seam

theorem pullState_add (i j : Nat) (s : State) :
    pullState (i+j) s = pullState i (pullState j s) := by
  simp only [pullState, undo_add, jump_add]

theorem RightAgree.trans {c : Int} {s t u : State}
    (h : RightAgree c s t) (g : RightAgree c t u) : RightAgree c s u :=
  ⟨h.1.trans g.1, fun p hp => (h.2 p hp).trans (g.2 p hp)⟩

theorem RightAgree.pull {c : Int} {s t : State} (h : RightAgree c s t) (d : Nat) :
    RightAgree c (pullState d s) (pullState d t) := by
  constructor
  · simp [pullState,h.1]
  · intro p hp
    exact h.2 (jumpPoint d p) (by rw [jump_height]; omega)

private theorem wide_initial {c : Int} {s : State} (d : Nat)
    (empty : ∀ p, height p < c + 4*(d:Int) → s.tape p = false) (j : Nat) :
    glue (c+4*(d:Int)) true s (jumpState d (shiftSeed (j*d) s)) =
      shiftSeed ((j+1)*d) s := by
  change State.mk s.head (fun p => if decide (height p < c+4*(d:Int)) = true
    then s.tape p else s.tape (undoPoint (j*d) (undoPoint d p))) =
    State.mk s.head (fun p => s.tape (undoPoint ((j+1)*d) p))
  congr 1
  funext p
  rw [Nat.succ_mul, undo_add]
  split
  · rename_i h
    have bound := of_decide_eq_true h
    rw [empty p bound]
    apply Eq.symm
    apply empty
    simp only [height,undoPoint] at *
    omega
  · rfl

private theorem last_jump {c : Int} {s t : State} (d i : Nat)
    (terminal : low (c+4*(d:Int)) t.head = false)
    (last : RightAgree (c+4*(d:Int)) (pullState i s) t) :
    low (c+4*(d:Int)) (jumpState d s).head = false := by
  have he : s.head = jumpHead i t.head := by
    rw [← last.1]
    exact congrArg State.head (jump_pull i s).symm
  change low (c+4*(d:Int)) (jumpHead d s.head) = false
  rw [low_jump, he]
  simp [low, jumpHead, jump_height] at terminal ⊢
  omega

theorem pumpRight (illegal : Nat → Nat) (d : Nat) (c : Int) (n : Nat) (s : State)
    (hd : 0 < d)
    (h₀ : low c s.head = true)
    (h₁ : low (c+4*(d:Int)) (run n s).head = false)
    (empty : ∀ p, height p < c+4*(d:Int) → s.tape p = false)
    (sync : crossings (c+4*(d:Int)) n s = (crossings c n s).map (jumpHead d))
    (k : Nat) :
    RightAgree (c+4*(d:Int))
      (pullState (k*d) (run (n+k*wideSteps d c n s) (shiftSeed (k*d) s))) (run n s) ∧
    cost illegal (n+k*wideSteps d c n s) (shiftSeed (k*d) s) =
      cost illegal n s + k*wideCost illegal d c n s := by
  have upper : low (c+4*(d:Int)) s.head = true := by
    simp [low] at h₀ ⊢
    omega
  have aux (j : Nat) :
      ∃ m, m = n + j * wideSteps d c n s ∧
        RightAgree (c+4*(d:Int)) (pullState (j*d) (run m (shiftSeed (j*d) s))) (run n s) ∧
        cost illegal m (shiftSeed (j*d) s) = cost illegal n s + j * wideCost illegal d c n s ∧
        visits (c+4*(d:Int)) true m (shiftSeed (j*d) s) = visits (c+4*(d:Int)) true n s := by
    induction j with
    | zero =>
      refine ⟨n, ?_⟩
      simp [zero_seed, pullState_zero, RightAgree]
    | succ j ih =>
      obtain ⟨m, time, last, amount, left⟩ := ih
      have right₀ : low (c+4*(d:Int)) (jumpState d (shiftSeed (j*d) s)).head = true :=
        (low_jump c d s.head).trans h₀
      have right₁ : low (c+4*(d:Int))
          (run m (jumpState d (shiftSeed (j*d) s))).head = false := by
        rw [run_jumpState]
        exact last_jump d (j*d) h₁ last
      have align : crossings (c+4*(d:Int)) n s =
          crossings (c+4*(d:Int)) m (jumpState d (shiftSeed (j*d) s)) := by
        rw [jump_crossings, lower_word d hd left, sync]
      obtain ⟨m', link, keep, add⟩ :=
        splice_right (c+4*(d:Int)) n m s (jumpState d (shiftSeed (j*d) s))
          upper right₀ h₁ right₁ align
      rw [wide_initial d empty j] at link keep add
      have counts := wide_increments d illegal left keep add
      refine ⟨m', ?_, ?_, ?_, keep⟩
      · rw [counts.1, time, Nat.succ_mul, Nat.add_assoc]
      · rw [run_jumpState] at link
        have alignRight := link.pull d
        rw [pull_jump, Nat.succ_mul j d] at alignRight
        rw [Nat.succ_mul j d, pullState_add]
        exact (alignRight.pull (j*d)).trans last
      · rw [counts.2, amount, Nat.succ_mul, Nat.add_assoc]
  obtain ⟨_, rfl, last, amount, _⟩ := aux k
  exact ⟨last, amount⟩

end Langton
