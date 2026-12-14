import Forcing

/-! Verify finite orbit fragments with a specified read word and a
translation of a reference tape on a domain containing every read. -/
namespace Langton.Guard
open Windows
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

def predicted (b : Nat → Nat) (a : Tape) : Nat → Tape
  | 0 => a
  | i+1 => fun q =>
      if q = (walk b 0 i).1 then !(decide (b i = 1)) else predicted b a i q

structure Aligned (s : State) (o : Point) (a : Tape) (R : Point → Prop) : Prop where
  start : s.head.pos = o
  north : s.head.dir = 0
  colours : ∀ q, R q → s.tape (add o q) = a q

def Check (b : Nat → Nat) (a : Tape) (R : Point → Prop) (i : Nat) : Prop :=
  R (walk b 0 i).1 ∧ predicted b a i (walk b 0 i).1 = decide (b i = 1) ∧ b i ≤ 1

theorem track (s : State) (o : Point) (a : Tape) (R : Point → Prop) (b : Nat → Nat)
    (base : Aligned s o a R) (n : Nat) (h : ∀ i, i < n → Check b a R i) :
    (run n s).head.pos = add o (walk b 0 n).1 ∧
    (run n s).head.dir = (walk b 0 n).2 ∧
    ∀ q, R q → (run n s).tape (add o q) = predicted b a n q := by
  induction n with
  | zero =>
    simp only [run,walk,predicted]
    exact ⟨by simpa [add] using base.start,base.north,base.colours⟩
  | succ n ih =>
    obtain ⟨p,d,tape⟩ := ih (fun i hi => h i (by omega))
    obtain ⟨inside,colour,_⟩ := h n (by omega)
    have ink : black (run n s) = decide (b n = 1) := by
      rw [black,p,tape _ inside,colour]
    rw [run_last]
    refine ⟨?_,?_,?_⟩
    · simp only [walk,step,nextHead,d,p,ink,add_step]
    · simp only [walk,step,nextHead,d,ink]
    · intro q ok
      simp only [step,flip,p,add_cancel,tape _ inside,colour,tape _ ok,predicted]

theorem trackRead (s : State) (o : Point) (a : Tape) (R : Point → Prop) (b : Nat → Nat)
    (base : Aligned s o a R) (n : Nat) (h : ∀ i, i < n → Check b a R i)
    (k : Nat) (hk : k < n) : reads s k = b k := by
  obtain ⟨p,_,tape⟩ := track s o a R b base k (fun i hi => h i (by omega))
  obtain ⟨inside,colour,bitmax⟩ := h k hk
  rw [reads,bit,black,p,tape _ inside,colour]
  split <;> simp_all <;> omega

theorem untouched (b : Nat → Nat) (a : Tape) (q : Point) (n : Nat)
    (h : ∀ i, i < n → q ≠ (walk b 0 i).1) :
    predicted b a n q = a q := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [predicted,if_neg (h n (by omega)),ih (fun i hi => h i (by omega))]

end Langton.Guard
