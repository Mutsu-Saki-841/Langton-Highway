import Ant
import Standard

/-!
Finite prefix of the seven-cell 0x1176 seed at anchor (-42,-15).
The abstract tape is the entire integer lattice. For evaluation we store
exactly its black cells. The correspondence below holds for every location,
including sites never visited in the finite run.
-/
namespace Langton

def seed1176Cells : List Point :=
  [(-41,-15), (-40,-15), (-42,-14), (-41,-14), (-40,-14), (-42,-13), (-42,-12)]

def seed1176 : State := ⟨origin, fun p => seed1176Cells.contains p⟩

namespace Replay

abbrev Ink := Std.HashSet Point

structure Packed where
  head : Head
  ink : Ink

def view (a : Packed) : State := ⟨a.head, fun p => a.ink.contains p⟩

def toggle (w : Ink) (p : Point) : Ink :=
  if w.contains p then w.erase p else w.insert p

def tick (a : Packed) : Packed :=
  ⟨nextHead a.head (a.ink.contains a.head.pos), toggle a.ink a.head.pos⟩

theorem toggle_spec (w : Ink) (p : Point) :
    (fun q => (toggle w p).contains q) = flip p (fun q => w.contains q) := by
  funext q
  by_cases h : q = p
  · subst q
    cases e : w.contains p <;> simp [toggle, flip, e]
  · cases e : w.contains p <;> simp [toggle, flip, h, Ne.symm h, e]

theorem tick_spec (a : Packed) : view (tick a) = step (view a) := by
  exact congrArg (State.mk (nextHead a.head (a.ink.contains a.head.pos)))
    (toggle_spec a.ink a.head.pos)

def start : Packed := ⟨origin, Std.HashSet.ofList seed1176Cells⟩

theorem start_spec : view start = seed1176 := by
  exact congrArg (State.mk origin) (funext fun p =>
    Std.HashSet.contains_ofList (l := seed1176Cells) (k := p))

/-- All large loops are tail recursive, with no lattice clipping or step cap. -/
def walk : Nat → Packed → Packed
  | 0, a => a
  | n+1, a => walk n (tick a)

theorem walk_spec (n : Nat) (a : Packed) : view (walk n a) = run n (view a) := by
  induction n generalizing a with
  | zero => rfl
  | succ n ih => rw [walk, ih, tick_spec, run]

def score (f : State → Nat) : Nat → Packed → Nat → Nat
  | 0, _, t => t
  | n+1, a, t => score f n (tick a) (t + f (view a))

theorem score_spec (f : State → Nat) (n : Nat) (a : Packed) (t : Nat) :
    score f n a t = t + weight f n (view a) := by
  induction n generalizing a t with
  | zero => simp [score, weight]
  | succ n ih => rw [score, ih, tick_spec, weight, Nat.add_assoc]

theorem score_start (f : State → Nat) (n : Nat) :
    weight f n seed1176 = score f n start 0 := by
  rw [score_spec, start_spec, Nat.zero_add]

theorem cost_as_weight (n : Nat) (s : State) :
    cost illegal n s = weight (fee illegal) n s := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih => rw [cost, weight, ih]

def trace (c : Int) : Nat → Packed → List Head → List Head
  | 0, _, xs => xs
  | n+1, a, xs =>
    let b := tick a
    trace c n b (xs ++ crossing c a.head b.head)

theorem trace_spec (c : Int) (n : Nat) (a : Packed) (xs : List Head) :
    trace c n a xs = xs ++ crossings c n (view a) := by
  induction n generalizing a xs with
  | zero => simp [trace, crossings]
  | succ n ih =>
    rw [trace, ih, crossings, ← tick_spec, List.append_assoc]
    rfl

theorem trace_start (c : Int) (n : Nat) :
    crossings c n seed1176 = trace c n start [] := by
  rw [trace_spec, start_spec, List.nil_append]

def finish : Packed := walk 22874 start

end Replay

/-- The input to the infinite-tail argument, at time E−1. -/
def end1176Cells : List Point := Replay.finish.ink.toList

def end1176 : State := ⟨⟨(-11,23), 0, 808⟩, fun p => end1176Cells.contains p⟩

theorem replay1176_run : run 22874 seed1176 = end1176 := by
  have hd : Replay.finish.head = ⟨(-11,23), 0, 808⟩ := by native_decide
  rw [← Replay.start_spec, ← Replay.walk_spec]
  change State.mk Replay.finish.head (fun p => Replay.finish.ink.contains p) = end1176
  rw [hd]
  exact congrArg (State.mk ⟨(-11,23), 0, 808⟩) (funext fun p =>
    (Std.HashSet.contains_toList (m := Replay.finish.ink) (k := p)).symm)

theorem replay1176_cost : cost illegal 22874 seed1176 = 10301 := by
  rw [Replay.cost_as_weight, Replay.score_start]
  native_decide

theorem replay1176_cross :
    crossings 26 22874 seed1176 = (crossings 22 22874 seed1176).map pushHead := by
  rw [Replay.trace_start, Replay.trace_start]
  native_decide

theorem replay1176_cross_count : (crossings 22 22874 seed1176).length = 60 := by
  rw [Replay.trace_start]
  native_decide

theorem replay1176_steps : stripSteps 22 22874 seed1176 = 220 := by
  unfold stripSteps
  rw [Replay.score_start]
  native_decide

theorem replay1176_bad : stripCost illegal 22 22874 seed1176 = 47 := by
  unfold stripCost
  rw [Replay.score_start]
  native_decide

theorem replay1176_white : ∀ p, height p < 26 → seed1176.tape p = false := by
  have hs : seed1176Cells.all (fun q => decide (26 ≤ height q)) = true := by decide
  intro p hp
  have hn : p ∉ seed1176Cells := by
    intro hm
    have ht : 26 ≤ height p := of_decide_eq_true (List.all_eq_true.mp hs p hm)
    omega
  change seed1176Cells.contains p = false
  simp [hn]

end Langton
