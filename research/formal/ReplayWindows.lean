import Ant
import Standard

/-!
Relate the finite observer to the raw read sequence. No assumption on
the future motion of the ant, or the size of the ink support, is needed.
-/
namespace Langton

/-- Ten reads beginning at i, with the earliest bit most significant. -/
def read10 (s : State) (i : Nat) : Nat :=
  (List.range 10).foldl (fun w j => 2*w + bit (run (i+j) s)) 0

/-- All forbidden windows are counted, including overlapping ones. -/
def badStarts (s : State) (N : Nat) : List Nat :=
  (List.range N).filter (fun i => !(dictionary.contains (read10 s i)))

namespace Windows

def pack (b : Nat → Nat) (n : Nat) : Nat :=
  (List.range n).foldl (fun w j => 2*w + b j) 0

theorem pack_succ (b : Nat → Nat) (n : Nat) :
    pack b (n+1) = 2 * pack b n + b n := by
  simp [pack, List.range_succ]

theorem pack_bound (b : Nat → Nat) (hb : ∀ j, b j ≤ 1) (n : Nat) :
    pack b n < 2^n := by
  induction n with
  | zero => simp [pack]
  | succ n ih =>
    rw [pack_succ, Nat.pow_succ]
    have := hb n
    omega

theorem pack_eq (b d : Nat → Nat) (hb : ∀ j, b j ≤ 1) (hd : ∀ j, d j ≤ 1) (n : Nat) :
    pack b n = pack d n ↔ ∀ j, j < n → b j = d j := by
  induction n with
  | zero => simp [pack]
  | succ n ih =>
    rw [pack_succ, pack_succ]
    constructor
    · intro h j hj
      have x := hb n
      have y := hd n
      by_cases h' : j = n
      · subst j; omega
      · exact ih.mp (by omega) j (by omega)
    · intro h
      have hh := ih.mpr (fun i hi => h i (by omega))
      rw [hh, h n (by omega)]

theorem bit_bound (s : State) : bit s ≤ 1 := by
  unfold bit
  split <;> decide

theorem letter_bound (i : Nat) : letter i ≤ 1 := by
  have hx : word.all (fun d => decide (d ≤ 1)) = true := by decide
  have hi : i % 104 < word.length := by rw [length_word]; omega
  rw [letter, List.getElem?_eq_getElem hi]
  exact of_decide_eq_true (List.all_eq_true.mp hx _ (List.getElem_mem hi))

theorem run_split (m n : Nat) (s : State) : run (m+n) s = run n (run m s) := by
  induction m generalizing s with
  | zero => simp [run]
  | succ m ih => rw [Nat.succ_add, run, run, ih]

theorem run_last (s : State) (n : Nat) : run (n+1) s = step (run n s) :=
  run_split n 1 s

theorem cost_last (s : State) (n : Nat) :
    cost illegal (n+1) s = cost illegal n s + fee illegal (run n s) := by
  induction n generalizing s with
  | zero => simp [cost, run]
  | succ n ih =>
    rw [cost, ih, cost, run, Nat.add_assoc]

theorem hist_step (s : State) (n : Nat) :
    (run (n+1) s).head.hist = remember (run n s).head.hist (bit (run n s)) := by
  rw [run_last]; rfl

theorem short_pow (n : Nat) (h : n < 9) : 2^(n+1) ≤ 512 :=
  Nat.pow_le_pow_right (by decide : 0 < (2 : Nat)) (show n+1 ≤ 9 from h)

theorem early (s : State) (h : s.head.hist = 1) (n : Nat) (hn : n ≤ 9) :
    2^n ≤ (run n s).head.hist ∧ (run n s).head.hist < 2^(n+1) := by
  induction n with
  | zero => simp [run, h]
  | succ n ih =>
    have h₁ := ih (by omega)
    have h₂ := short_pow n hn
    have h₃ := bit_bound (run n s)
    rw [hist_step, remember, if_pos (by omega), Nat.pow_succ 2 (n+1), Nat.pow_succ]
    rw [Nat.pow_succ] at h₁
    omega

theorem late (s : State) (h : s.head.hist = 1) (n : Nat) :
    512 ≤ (run (n+9) s).head.hist := by
  induction n with
  | zero => exact (early s h 9 (by decide)).1
  | succ n ih =>
    rw [Nat.succ_add, hist_step, remember, if_neg (by omega)]
    omega

theorem early_free (s : State) (h : s.head.hist = 1) (n : Nat) (hn : n ≤ 9) :
    cost illegal n s = 0 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have h₁ := early s h n (by omega)
    have h₂ := short_pow n hn
    rw [cost_last, ih (by omega), fee, if_pos (by omega)]

def reads (s : State) (i : Nat) : Nat := bit (run i s)

/-- The marker affects the high bits but leaves the residue modulo 512 intact. -/
theorem hist_mod (s : State) (n : Nat) :
    (run n s).head.hist % 512 =
      (2^n * s.head.hist + pack (reads s) n) % 512 := by
  induction n with
  | zero => simp [pack, run]
  | succ n ih =>
    rw [hist_step, remember, pack_succ, Nat.pow_succ, Nat.mul_comm (2^n) 2, Nat.mul_assoc]
    change _ = (2 * (2^n * s.head.hist) + (2 * pack (reads s) n + bit (run n s))) % 512
    split <;> omega

theorem read10_eq (s : State) (i : Nat) :
    read10 s i = pack (reads (run i s)) 10 := by
  have he : (fun j => bit (run (i+j) s)) = reads (run i s) := by
    funext j
    rw [run_split]; rfl
  exact congrArg (fun b => pack b 10) he

theorem tenth (s : State) :
    (2 * (run 9 s).head.hist + bit (run 9 s)) % 1024 = pack (reads s) 10 := by
  have h := hist_mod s 9
  have b := pack_bound (reads s) (fun j => bit_bound _) 9
  have c := bit_bound (run 9 s)
  rw [show (2:Nat)^9 = 512 from rfl] at h b
  rw [show 10 = 9+1 from rfl, pack_succ]
  change _ = 2 * pack (reads s) 9 + bit (run 9 s)
  omega

theorem fee_at (s : State) (h : s.head.hist = 1) (i : Nat) :
    fee illegal (run (i+9) s) = illegal (read10 s i) := by
  have hi := late s h i
  rw [fee, if_neg (by omega), run_split, tenth, read10_eq]

end Windows

/-- A dictionary match means literal equality to a cyclic ten-letter block. -/
theorem read10_mem_iff (s : State) (i : Nat) :
    read10 s i ∈ dictionary ↔
      ∃ j, j < 104 ∧ ∀ k, k < 10 → bit (run (i+k) s) = letter (j+k) := by
  simp only [dictionary, List.mem_map, List.mem_range]
  apply exists_congr
  intro j
  apply and_congr_right
  intro _
  rw [eq_comm]
  exact Windows.pack_eq (fun k => bit (run (i+k) s)) (fun k => letter (j+k))
    (fun _ => Windows.bit_bound _) (fun _ => Windows.letter_bound _) 10

theorem mem_badStarts (s : State) (N i : Nat) :
    i ∈ badStarts s N ↔ i < N ∧
      ¬ ∃ j, j < 104 ∧ ∀ k, k < 10 → bit (run (i+k) s) = letter (j+k) := by
  rw [← read10_mem_iff]
  simp [badStarts]

theorem cost_eq_windows (s : State) (N : Nat) (h : s.head.hist = 1) :
    cost illegal (N+9) s = (badStarts s N).length := by
  induction N with
  | zero =>
    rw [Windows.early_free s h _ (by decide)]
    rfl
  | succ n ih =>
    rw [Nat.succ_add, Windows.cost_last, Windows.fee_at s h n, ih]
    unfold badStarts illegal
    rw [List.range_succ, List.filter_append, List.length_append, List.filter_cons]
    cases dictionary.contains (read10 s n) <;> rfl

end Langton
