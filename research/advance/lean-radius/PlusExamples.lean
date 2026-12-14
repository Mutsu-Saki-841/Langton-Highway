import PlusBins

/-! Extra checks at the sharp cases of the two-parameter estimate.
    At radius zero every nonempty anchored shape is tested. -/

namespace Langton.Exclusion.Radius.Plus
open Factor Driver

def originCase (s : Shape) : Bool :=
  (tryBoard (translates s (0,0)) 1 blankBytes).any fun z =>
    decide (20 ≤ z.e) &&
    (if s == decoded 0xF44B then z.f == 3012 && z.g == 12230 else decide (z.f.toNat < 3012))

def unitCase : Bool :=
  (tryBoard (translates (decoded 0xEDB2) (1,0)) 1 blankBytes).any fun z =>
    decide (20 ≤ z.e) && z.f == 5193 && z.g == 20976 && z.v == 103500

def lengths (a : Nat) := ([3817,138,2136,847,0][a-1]?).getD 0

def priceTest (r n : Nat) : Bool :=
  let upper := 6003676 + Law.gain r * 92 + 80*r
  decide (20*n ≤ upper ∧ (20*n = upper ↔ 100 ≤ r) ∧ (r = 104 → n = 313259))

def rivalTest : Bool :=
  (execute longUpdate 10 68 (320197+103) Law.rival6).any fun z =>
    (List.range 83).all (fun i =>
      let r := i+22
      let div := 2^(104-r)
      let f := missFee (2^104) div (Std.HashSet.ofList (legal104.map (· / div)))
      priceTest r (total f z.full)) &&
    (List.range 5).all (fun i =>
      let a := i+1
      total (tagBill a) z.full == lengths a)

end Langton.Exclusion.Radius.Plus
