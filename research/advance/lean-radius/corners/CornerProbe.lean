import CornerKernel

/-! Auxiliary checks for compressing the radius dependence of the
    nongrowing part of the menu. -/

namespace Langton.Exclusion.Radius.Joint.Corner

def shadowRadius (r : Nat) := if r=5 then 154 else 153
def testBudget (r : Nat) := if r=5 then 4489 else 5387
def testValue (r : Nat) :=
  if r=5 then 4489 else if r=6 then 22127 else if r=7 then 43261 else
  if r=8 then 70030 else if r=9 then 93088 else 111283

def keeps (d : Array Card) (h : Hint) (w : Card) (r : Nat) : Bool :=
  (d[h w.fee (shadowRadius r) r]?).any fun u =>
    decide (u.fee ≤ w.fee ∧ radius u.pos ≤ shadowRadius r ∧ w.price r ≤ u.price r)

def obstruction (d : Array Card) (r : Nat) : Bool :=
  let b := testBudget r
  let v := testValue r
  let a := shadowRadius r
  (d.toList.any fun w => decide (w.fee ≤ b ∧ radius w.pos ≤ a ∧ w.price r = v)) &&
  (d.toList.all fun w => decide (w.fee ≤ b →
    w.price r ≤ v ∧ (w.price r = v → a ≤ radius w.pos)))

def shadow (d : Array Card) (h : Hint) :=
  (d.toList.any fun w => w.fee == 0 && radius w.pos == 0) &&
  (d.toList.all fun w => decide (radius w.pos ≤ 159)) &&
  [5,6,7,8,9,10].all fun r => obstruction d r && d.toList.all fun w => keeps d h w r

end Langton.Exclusion.Radius.Joint.Corner
