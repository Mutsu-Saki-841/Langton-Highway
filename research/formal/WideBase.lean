import Transfer

/-! Translation by d coarse periods, and additive statistics for a band
of width 4d. All coordinates here are ordinary lattice coordinates. -/

namespace Langton

def jumpPoint (d : Nat) (p : Point) : Point :=
  (p.1 - 2 * (d : Int), p.2 - 2 * (d : Int))

def undoPoint (d : Nat) (p : Point) : Point :=
  (p.1 + 2 * (d : Int), p.2 + 2 * (d : Int))

def jumpHead (d : Nat) (a : Head) : Head :=
  { a with pos := jumpPoint d a.pos }

def jumpState (d : Nat) (s : State) : State :=
  ⟨jumpHead d s.head, fun p => s.tape (undoPoint d p)⟩

def pullState (d : Nat) (s : State) : State :=
  ⟨{ s.head with pos := undoPoint d s.head.pos }, fun p => s.tape (jumpPoint d p)⟩

def RightAgree (c : Int) (s t : State) : Prop :=
  s.head = t.head ∧ ∀ p, c ≤ height p → s.tape p = t.tape p

def wideSteps (d : Nat) (c : Int) (n : Nat) (s : State) : Nat :=
  weight (fun a => if low (c+4*(d:Int)) a.head && !(low c a.head) then 1 else 0) n s

def wideCost (illegal : Nat → Nat) (d : Nat) (c : Int) (n : Nat) (s : State) : Nat :=
  weight (fun a => if low (c+4*(d:Int)) a.head && !(low c a.head)
    then fee illegal a else 0) n s

end Langton
