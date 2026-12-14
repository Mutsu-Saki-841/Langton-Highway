import ExTerminal

/-! A 96 by 64 bitset for kernel checks of the blank and seven-cell entries.
    No large array or HashSet occurs in this finite computation. -/

namespace Langton.Exclusion.White

abbrev Snapshot := Nat × Nat × Nat × Nat

def inside (p : Nat) : Bool :=
  decide (96 ≤ p ∧ p < 6048 ∧ 0 < p%96 ∧ p%96 < 95)

def move (p d : Nat) : Nat :=
  if d=0 then p+96 else if d=1 then p+1 else if d=2 then p-96 else p-1

def calcPath : Nat → Nat → Nat → Nat → Nat → Option Snapshot
  | 0,p,d,h,a => some (p,d,h,a)
  | n+1,p,d,h,a =>
    if inside p then
      let b := a.testBit p
      let q := turn d b
      calcPath n (move p q) q (remember h (if b then 1 else 0)) (a ^^^ (2^p))
    else none

def start : Snapshot := (3136,0,1,0)
def play (n : Nat) (s : Snapshot) := calcPath n s.1 s.2.1 s.2.2.1 s.2.2.2

def position (p : Nat) : Site := ((p%96:Int)-64,(p/96:Int)-32)

def within (q : Site) : Prop :=
  -64 ≤ q.1 ∧ q.1 < 32 ∧ -32 ≤ q.2 ∧ q.2 < 32

instance (q : Site) : Decidable (within q) := by unfold within; infer_instance

def key (q : Site) : Nat := (q.1+64).toNat + 96*(q.2+32).toNat
def read (a : Nat) (q : Site) : Bool := if within q then a.testBit (key q) else false

def state (p d h a : Nat) : State := ⟨⟨position p,d,h⟩,read a⟩
def unpack (s : Snapshot) := state s.1 s.2.1 s.2.2.1 s.2.2.2

theorem within_of {p : Nat} (ok : inside p) : within (position p) := by
  simp only [inside,decide_eq_true_eq,position,within] at *
  omega

theorem index_eq (p : Nat) : key (position p) = p := by
  unfold key position
  simp only
  omega

theorem back {q : Site} (h : within q) : position (key q) = q := by
  unfold within at h
  apply Prod.ext <;> simp only [position,key] <;> omega

theorem ink_here {p : Nat} (ok : inside p) (a : Nat) :
    read a (position p) = a.testBit p := by
  rw [read,if_pos (within_of ok),index_eq]

theorem recolour {p : Nat} (ok : inside p) (a : Nat) :
    read (a ^^^ (2^p)) = flip (position p) (read a) := by
  funext q
  by_cases hit : q = position p
  · subst q
    rw [ink_here ok,flip,if_pos rfl,ink_here ok,Nat.testBit_xor,Nat.testBit_two_pow_self]
    cases a.testBit p <;> decide
  · rw [flip,if_neg hit,read,read]
    split
    · rename_i small
      have ne : p ≠ key q := by
        intro eq
        exact hit (by rw [eq,back small])
      rw [Nat.testBit_xor,Nat.testBit_two_pow_of_ne ne]
      cases a.testBit (key q) <;> decide
    · rfl

theorem move_ok {p : Nat} (ok : inside p) (d : Nat) :
    position (move p d) = advance (position p) d := by
  simp only [inside,decide_eq_true_eq] at ok
  match d with
  | 0 | 1 | 2 | _+3 =>
    apply Prod.ext <;> simp [move,position,advance] <;> omega

theorem one {p : Nat} (ok : inside p) (d h a : Nat) :
    step (state p d h a) =
      state (move p (turn d (a.testBit p))) (turn d (a.testBit p))
        (remember h (if a.testBit p then 1 else 0)) (a ^^^ (2^p)) := by
  simp only [step,state,black,nextHead,ink_here ok,move_ok ok,recolour ok]

def Fits (s : State) : Prop := fitting s.head.pos.1 s.head.pos.2 = true
def Segment (s : State) (n : Nat) (t : State) : Prop :=
  run n s = t ∧ ∀ i < n, Fits (run i s)

theorem path {n p d h a : Nat} {y : Snapshot} (ok : calcPath n p d h a = some y) :
    Segment (state p d h a) n (unpack y) := by
  induction n generalizing p d h a with
  | zero =>
    rw [calcPath,Option.some.injEq] at ok
    subst y
    exact ⟨rfl,fun i hi => False.elim (by omega)⟩
  | succ n ih =>
    rw [calcPath] at ok
    split at ok
    · rename_i pos
      have rest := ih ok
      rw [←one pos] at rest
      refine ⟨rest.1,?_⟩
      intro i hi
      cases i with
      | zero =>
        have q := within_of pos
        simp only [Fits,run,state,fitting,decide_eq_true_eq,within] at *
        omega
      | succ i => exact rest.2 i (by omega)
    · contradiction

theorem start_eq : unpack start = allWhite := by
  apply congrArg (State.mk origin)
  funext q
  simp [read,start]

theorem segment {n : Nat} {x y : Snapshot} (ok : play n x = some y) :
    Segment (unpack x) n (unpack y) := path ok

theorem Segment.join {s t u : State} {n m : Nat}
    (a : Segment s n t) (b : Segment t m u) : Segment s (n+m) u := by
  constructor
  · rw [Windows.run_split,a.1,b.1]
  · intro i hi
    by_cases small : i < n
    · exact a.2 i small
    · obtain ⟨k,rfl⟩ := Nat.exists_eq_add_of_le (Nat.le_of_not_gt small)
      rw [Windows.run_split,a.1]
      exact b.2 k (by omega)


end Langton.Exclusion.White
