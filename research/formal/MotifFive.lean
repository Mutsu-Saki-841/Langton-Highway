import Motif

/-!
On every ant trajectory, 01010 is the only nonstandard five-letter
factor that is physically possible. Three identical intermediate reads
give three equal turns after the first move. The resulting square returns
to the first site, which has been flipped exactly once. No initial
direction, history value, or finiteness assumption on the tape is needed.
-/
namespace Langton.Motif

private theorem square (p : Point) (d : Nat) (hd : d < 4) (b : Bool) :
    let d₂ := turn d b
    let d₃ := turn d₂ b
    let d₄ := turn d₃ b
    let p₁ := advance p d
    let p₂ := advance p₁ d₂
    let p₃ := advance p₂ d₃
    advance p₃ d₄ = p ∧ p ≠ p₁ ∧ p ≠ p₂ ∧ p ≠ p₃ := by
  rcases p with ⟨x,y⟩
  have h : d = 0 ∨ d = 1 ∨ d = 2 ∨ d = 3 := by omega
  rcases h with rfl | rfl | rfl | rfl <;> cases b <;>
    simp [advance,turn] <;> omega

private theorem pos_step (s : State) :
    (step s).head.pos = advance s.head.pos (turn s.head.dir (black s)) := rfl
private theorem dir_step (s : State) :
    (step s).head.dir = turn s.head.dir (black s) := rfl

private theorem tape_step (s : State) (p : Point) :
    (step s).tape p = if p = s.head.pos then !(s.tape s.head.pos) else s.tape p := rfl

theorem square_return (s : State)
    (a : black (run 1 s) = black (run 2 s))
    (b : black (run 2 s) = black (run 3 s)) :
    black (run 4 s) = !(black s) := by
  let s₁ := step s
  let s₂ := step s₁
  let s₃ := step s₂
  let d := s₁.head.dir
  let color := black s₁
  let p := s.head.pos
  let p₁ := advance p d
  let p₂ := advance p₁ (turn d color)
  let p₃ := advance p₂ (turn (turn d color) color)
  have d₀ : d < 4 := Nat.mod_lt _ (by decide : 0 < 4)
  have c₂ : black s₂ = color := a.symm
  have c₃ : black s₃ = color := (a.trans b).symm
  have e₃ : s₃.head.pos = p₃ := by
    rw [show s₃ = step s₂ from rfl,pos_step,c₂]
    rfl
  have d₃ : s₃.head.dir = turn (turn d color) color := by
    rw [show s₃ = step s₂ from rfl,dir_step,c₂]
    rfl
  obtain ⟨loop₄,ne₁,ne₂,ne₃⟩ := square p d d₀ color
  have e₄ : (step s₃).head.pos = p := by
    rw [pos_step,e₃,d₃,c₃]
    exact loop₄
  have h₁ : p ≠ s₁.head.pos := ne₁
  have h₂ : p ≠ s₂.head.pos := ne₂
  have h₃ : p ≠ s₃.head.pos := by rw [e₃]; exact ne₃
  change (step s₃).tape (step s₃).head.pos = !(s.tape p)
  rw [e₄,tape_step,if_neg h₃]
  change (step s₂).tape p = _
  rw [tape_step,if_neg h₂]
  change (step s₁).tape p = _
  rw [tape_step,if_neg h₁]
  change (step s).tape p = _
  rw [tape_step,if_pos (show p = s.head.pos from rfl)]

private def digits (a b c d e : Bool) : Nat :=
  2*(2*(2*(2*(if a then 1 else 0) + (if b then 1 else 0)) +
    (if c then 1 else 0)) + (if d then 1 else 0)) + (if e then 1 else 0)

/-- For each admissible standard code, one explicit offset within W.
Entries at impossible codes and at 01010 are immaterial. -/
private def offset (i : Nat) :=
  [0,4,28,5,39,29,6,47,25,40,0,30,1,7,0,32,
   3,0,41,77,24,102,0,31,2,76,23,8,34,50,33,0][i]?.getD 0

set_option maxHeartbeats 1000000 in
private theorem classify (a b c d e : Bool) (h : b = c → c = d → e = !a) :
    let w := digits a b c d e
    w = 10 ∨ (offset w < 104 ∧ cycle 5 (offset w) = w) := by
  revert a b c d e
  decide

private theorem block5 (s : State) (i : Nat) :
    let b := fun k => black (run (i+k) s)
    block s 5 i = digits (b 0) (b 1) (b 2) (b 3) (b 4) := by
  unfold block
  rw [Windows.pack_succ _ 4,Windows.pack_succ _ 3,Windows.pack_succ _ 2,
    Windows.pack_succ _ 1,Windows.pack_succ _ 0]
  simp only [Windows.pack,List.range_zero,List.foldl_nil,Nat.mul_zero,Nat.zero_add,bit,digits]

theorem missing_five_eq_hit (s : State) (i : Nat) : missing s 5 i = hit s i := by
  apply Bool.eq_iff_iff.mpr
  refine ⟨?_,hit_missing s 5 i (by decide)⟩
  intro bad
  let b := fun k => black (run (i+k) s)
  have h : b 1 = b 2 → b 2 = b 3 → b 4 = !(b 0) := by
    simp only [b,Windows.run_split]
    exact square_return (run i s)
  have cases5 := classify (b 0) (b 1) (b 2) (b 3) (b 4) h
  dsimp only at cases5
  rw [show digits (b 0) (b 1) (b 2) (b 3) (b 4) = block s 5 i from (block5 s i).symm] at cases5
  rcases cases5 with eq | ⟨lo,found⟩
  · exact decide_eq_true eq
  · have yes : (List.range 104).any (fun j => block s 5 i == cycle 5 j) = true :=
      List.any_eq_true.mpr ⟨_,List.mem_range.mpr lo,beq_iff_eq.mpr found.symm⟩
    simp [missing,yes] at bad

/-- Counts of all overlapping starts, before any stabilization hypothesis. -/
theorem five_exact (s : State) (N : Nat) : defects s 5 N = count s N := by
  have f : missing s 5 = hit s := funext (missing_five_eq_hit s)
  rw [defects,count,f]

end Langton.Motif
