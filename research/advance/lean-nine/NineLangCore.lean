import NineAlphabet
import EntryCheck

/-! Common lemmas for the nine-bit language. A collision check names
the first of two consecutive visits to the same site and verifies the
actual visit history to the next one. -/
namespace Langton.Nine
open Windows Entry
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000

variable {s : State} {w u v : Word}

theorem tailNine (h : Entry.Nine s) (i : Nat) : Entry.Nine (run i s) := by
  intro j
  rw [← run_split]
  exact h _

theorem dropBlock (h : Block s w) (i : Nat) : Block (run i s) (w.drop i) := by
  by_cases le : i ≤ w.length
  · have eq : Block s (w.take i ++ w.drop i) := by rwa [List.take_append_drop]
    have cut := ((blockAppend _ _ _).mp eq).2
    rwa [List.length_take,Nat.min_eq_left le] at cut
  · rw [List.drop_eq_nil_of_le (by omega)]
    rfl

theorem takeBlock (h : Block s w) (i : Nat) : Block s (w.take i) := by
  have eq : Block s (w.take i ++ w.drop i) := by rwa [List.take_append_drop]
  exact ((blockAppend _ _ _).mp eq).1

theorem appendRead (h : Block s w) :
    Block s (w++[black (run w.length s)]) := (blockAppend _ _ _).mpr ⟨h,rfl⟩

theorem blockEq (a : Block s u) (b : Block s v) (k : u.length = v.length) : u=v := by
  unfold Block at *
  rw [k] at a
  exact a.symm.trans b

def lastBits (w : Word) (k : Nat) := w.drop (w.length-k)

theorem lastGate (h : Block s w) (leg : Entry.Nine s) (le : 9 ≤ w.length) :
    accept9 (lastBits w 9) = true := by
  have k := dropBlock h (w.length-9)
  rw [Block,List.length_drop,show w.length-(w.length-9)=9 by omega] at k
  unfold lastBits
  rw [← k]
  exact accept_window (leg _)

theorem firstGate (h : Block s w) (leg : Entry.Nine s) (le : 9 ≤ w.length) :
    accept9 (w.take 9) = true := by
  have k := takeBlock h 9
  rw [Block,List.length_take,Nat.min_eq_left le] at k
  rw [← k]
  exact accept_window (leg 0)

/-- At offset i, does the next visit to the same position read
the same bit? If it does, this finite word cannot be a real trace. -/
def clash (w : Word) (i : Nat) : Bool :=
  match w.drop i with
  | [] => false
  | b::tail => probe (0,0) (trace (nextPos (0,0) 0 b) (turn 0 b) tail) == some b

theorem firstConflict {s : State} {b : Bool} {tail : Word} (h : Block s (b::tail)) :
    probe (0,0) (trace (nextPos (0,0) 0 b) (turn 0 b) tail) ≠ some b := by
  obtain ⟨rfl,rest⟩ := (blockCons _ _ _).mp h
  have fit := (inspect _ _ _ _ _ (nextPose (startPose s)) rest).1
  intro e
  have falseBit := fit _ _ e
  rw [Frame.zero] at falseBit
  simp [step,flip,Frame.current,black] at falseBit

theorem noClash (h : Block s w) (i : Nat) : clash w i = false := by
  have tail := dropBlock h i
  unfold clash
  cases e : w.drop i with
  | nil => rfl
  | cons b t =>
    rw [e] at tail
    simp [firstConflict tail]

theorem minimum {α : Type} {P : α → Prop} (r : α → Nat) (h : ∃ a, P a) :
    ∃ a, P a ∧ ∀ b, P b → r a ≤ r b := by
  obtain ⟨a,ha⟩ := h
  generalize he : r a = n
  induction n using Nat.strongRecOn generalizing a with
  | ind n ih =>
    by_cases low : ∃ b, P b ∧ r b < n
    · obtain ⟨b,hb,lt⟩ := low
      exact ih _ lt b hb rfl
    · refine ⟨a,ha,?_⟩
      intro b hb
      by_cases le : r a ≤ r b
      · exact le
      · exact False.elim (low ⟨b,hb,by omega⟩)

end Langton.Nine
