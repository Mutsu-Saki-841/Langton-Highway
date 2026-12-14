import RadiusDriverProof
import RadiusLawKernel

/-! Sentinel and residue arithmetic, with no assumptions on the
    run classification predicate. -/

namespace Langton.Exclusion.Radius.Factor
open Motif

abbrev codec (w : Nat) (test : Nat → Bool) : Codec := ⟨update w test⟩

def reg (w : Nat) (test : Nat → Bool) (s : State) (n : Nat) :=
  (@Sensor.run (codec w test) n s).head.hist

def raw (w : Nat) (test : Nat → Bool) (s : State) (n : Nat) :=
  2 * reg w test s n + bit (run n s)

theorem reg_step (w : Nat) (test : Nat → Bool) (s : State) (n : Nat) :
    reg w test s (n+1) = advanceRaw (2^w) test (raw w test s n) := by
  letI := codec w test
  rw [reg,last_run,raw,←equal_reads]
  rfl

theorem raw_half (w : Nat) (test : Nat → Bool) (s : State) (n : Nat) :
    raw w test s n / 2 = reg w test s n := by
  have := Windows.bit_bound (run n s)
  rw [raw]; omega

theorem residue (size : Nat) (test : Nat → Bool) (u : Nat) :
    advanceRaw size test u % size = u % size := by
  rw [advanceRaw]
  split
  · rfl
  · simp [Nat.add_mod]

theorem enough {size : Nat} (test : Nat → Bool) {u : Nat} (h : size ≤ u) :
    size ≤ advanceRaw size test u := by
  rw [advanceRaw,if_neg (Nat.not_lt_of_ge h)]
  refine Nat.le_trans ?_ (Nat.le_add_right _ _)
  apply Nat.le_mul_of_pos_right
  omega

theorem top {w : Nat} (test : Nat → Bool) (s : State) (initial : s.head.hist = 1) (n : Nat) :
    2^(min n w) ≤ reg w test s n ∧
      (n < w → reg w test s n < 2^(n+1)) := by
  induction n with
  | zero =>
    rw [show reg w test s 0 = 1 from initial]
    simp
  | succ n ih =>
    rw [reg_step]
    have bound := Windows.bit_bound (run n s)
    by_cases early : n+1 < w
    · have low : 2^n ≤ reg w test s n := by
        simpa only [Nat.min_eq_left (show n ≤ w by omega)] using ih.1
      have high := ih.2 (by omega)
      have h : raw w test s n < 2^(n+1+1) := by rw [raw,Nat.pow_succ']; omega
      have le : 2^(n+1+1) ≤ 2^w := Nat.pow_le_pow_right (by decide) early
      rw [advanceRaw,if_pos (Nat.lt_of_lt_of_le h le),Nat.min_eq_left (by omega)]
      refine ⟨?_,fun _ => h⟩
      rw [Nat.pow_succ',raw]
      omega
    · have ok : 2^w ≤ raw w test s n := by
        rw [raw]
        by_cases late : w ≤ n
        · rw [Nat.min_eq_right late] at ih
          omega
        · have eq : w = n+1 := by omega
          rw [Nat.min_eq_left (by omega)] at ih
          conv => lhs; rw [eq,Nat.pow_succ']
          omega
      rw [Nat.min_eq_right (by omega)]
      exact ⟨enough _ ok,fun h => False.elim (early h)⟩

theorem early_iff (w : Nat) (test : Nat → Bool) (s : State) (initial : s.head.hist = 1)
    (n : Nat) : raw w test s n < 2^w ↔ n+1 < w := by
  have z := top (w:=w) test s initial (n+1)
  rw [reg_step] at z
  constructor
  · intro h
    apply Nat.lt_of_not_ge
    intro le
    rw [advanceRaw,if_pos h,Nat.min_eq_right le] at z
    omega
  · intro early
    have hi := (top (w:=w) test s initial n).2 (by omega)
    have b := Windows.bit_bound (run n s)
    have le : 2^(n+1+1) ≤ 2^w := Nat.pow_le_pow_right (by decide) early
    rw [Nat.pow_succ'] at le
    rw [raw]
    omega

theorem extract (w : Nat) (test : Nat → Bool) (s : State) (i n : Nat) :
    reg w test s (i+n) % 2^w =
      (2^n * reg w test s i + block s n i) % 2^w := by
  induction n with
  | zero => simp [block,Windows.pack]
  | succ n ih =>
    rw [←Nat.add_assoc,reg_step,residue,raw,Nat.pow_succ',Nat.mul_assoc]
    rw [block] at ih ⊢
    rw [Windows.pack_succ,←Nat.add_assoc,←Nat.mul_add]
    rw [Nat.add_mod, Nat.mul_mod, ih, ←Nat.mul_mod, ←Nat.add_mod]

theorem word (w : Nat) (test : Nat → Bool) (s : State) (i : Nat) :
    reg w test s (i+w) % 2^w = block s w i := by
  have small : block s w i < 2^w := Windows.pack_bound _ (fun _ => Windows.bit_bound _) _
  rw [extract,Nat.add_mod,Nat.mul_mod_right,Nat.zero_add,Nat.mod_mod,Nat.mod_eq_of_lt small]

theorem window {w : Nat} (hw : 0 < w) (test : Nat → Bool) (s : State) (i : Nat) :
    raw w test s (i+(w-1)) % 2^w = block s w i := by
  rw [←residue _ test,←reg_step,show i+(w-1)+1=i+w by omega,word]

end Langton.Exclusion.Radius.Factor
