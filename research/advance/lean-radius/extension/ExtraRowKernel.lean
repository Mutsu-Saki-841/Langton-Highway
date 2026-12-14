import ExtraKernel
import PlusBins
import ExCostTicks

/-! A straight twelve-cell support. Compare it to both small-budget
    menus for the square. -/

namespace Langton.Exclusion.Radius.Extension

def row : Shape := translates (grid 12 1) (3,-2)
def bill (r : Nat) := [8,85,173,387,517,606][r-5]?.getD 0
def old (r : Nat) := [77,171,298,416,519][r-6]?.getD 0

def data : Bool :=
  Cost.onsetTest row 1647 103 &&
  (Plus.tryBoard row 1 blankBytes).any fun z =>
    decide (20 ≤ z.e) &&
    [5,6,7,8,9,10].all (fun r => z.price r == bill r) &&
    [6,7,8,9,10].all fun r =>
      decide (Menu.best r 8 = old r ∧ Plus.ceiling r 8 = old r ∧ old r < bill r)

end Langton.Exclusion.Radius.Extension
