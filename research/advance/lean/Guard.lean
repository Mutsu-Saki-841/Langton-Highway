import GuardData

/-!
A forward 93-letter window is sufficient to force a 21-letter factor.
Only the kernel is used for the finite checks in this file.
-/
namespace Langton.Guard
open Windows
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

def code (i n : Nat) : Nat := pack (fun j => letter (i+j)) n

def legal (b : Nat → Nat) (n : Nat) : Prop :=
  ∃ j, j < 104 ∧ ∀ t, t < n → b t = letter (j+t)

def atStart (s : State) (n : Nat) : Prop :=
  legal (reads s) n

def accept21 (u : Nat) : Bool :=
  let j := phase (u/2)
  decide (j < 104 ∧ code j 21 = u)

/-- Follow all bit extensions, pruning only by the permitted 14-bit suffixes. -/
def tree (test : Nat → Bool) : Nat → Nat → Bool
  | 0, w => test w
  | k+1, w =>
      (!admit14 ((2*w)%16384) || tree test k (2*w)) &&
      (!admit14 ((2*w+1)%16384) || tree test k (2*w+1))

theorem table14 : ∀ j : Fin 104, admit14 (code j 14) = true := by decide

theorem phase20 : ∀ j : Fin 104, phase (code j 20) = j.val := by decide

def finish (x : Nat) : Bool := accept21 x || exceptional.contains x

theorem first : ∀ j : Fin 104, tree finish 7 (code j 14) = true := by decide

def bad93 (w : Nat) : Bool := impossible.any (fun t => t.1 == w)

theorem rest : exceptional.all (tree bad93 72) = true := by decide

theorem split_pack (f : Nat → Nat) (s t : Nat) :
    pack f (s+t) = 2^t * pack f s + pack (fun j => f (s+j)) t := by
  induction t with
  | zero => simp [pack]
  | succ t ih =>
    rw [← Nat.add_assoc, pack_succ, ih, pack_succ, Nat.pow_succ,
        Nat.mul_comm (2^t) 2, Nat.mul_assoc, Nat.mul_add, Nat.add_assoc]

theorem suffix (f : Nat → Nat) (hf : ∀ i, f i ≤ 1) (s : Nat) :
    pack f (s+14) % 16384 = pack (fun j => f (s+j)) 14 := by
  rw [split_pack,Nat.add_comm]
  have hi := pack_bound (fun j => f (s+j)) (fun j => hf _) 14
  rw [show (2:Nat)^14 = 16384 by decide,Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt hi]

theorem permitted (b : Nat → Nat) (hb : ∀ i, b i ≤ 1) (h : legal b 14) :
    admit14 (pack b 14) = true := by
  obtain ⟨j,hj,H⟩ := h
  have he : pack b 14 = code j 14 := by
    exact (pack_eq _ _ hb (fun _ => letter_bound _) 14).mpr H
  rw [he]
  exact table14 ⟨j,hj⟩

theorem follow (b : Nat → Nat) (hb : ∀ i, b i ≤ 1)
    (test : Nat → Bool) (p k : Nat) (hp : 14 ≤ p)
    (h : ∀ i, p < i+14 → i+14 ≤ p+k → legal (fun j => b (i+j)) 14)
    (hcheck : tree test k (pack b p) = true) :
    test (pack b (p+k)) = true := by
  induction k generalizing p with
  | zero => exact hcheck
  | succ k ih =>
    have hbit : admit14 (pack b (p+1) % 16384) = true := by
      rw [show p+1=p-13+14 by omega,suffix _ hb]
      exact permitted _ (fun _ => hb _) (h _ (by omega) (by omega))
    rw [show p+k.succ=p+1+k by omega]
    apply ih (p+1) (by omega) (fun i h₁ h₂ => h i (by omega) (by omega))
    rw [tree, Bool.and_eq_true] at hcheck
    rw [pack_succ] at hbit ⊢
    have two : b p = 0 ∨ b p = 1 := by have := hb p; omega
    rcases two with h₀|h₁
    · rw [h₀, Nat.add_zero] at hbit ⊢
      simpa [hbit] using hcheck.1
    · rw [h₁] at hbit ⊢
      simpa [hbit] using hcheck.2

end Langton.Guard
