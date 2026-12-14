import PlusKernel
import RadiusLawKernel

/-! The finite witnesses are checked by replay, independent of the
    direct and frontier campaigns. A separate check supplies all
    short-family intercepts and the arithmetic crossover points. -/

namespace Langton.Exclusion.Radius.Plus
open Menu

def hit (r f : Nat) (a : Key) : Bool :=
  anchored (decoded a.1) &&
  (tryBoard (translates (decoded a.1) a.2) 1 blankBytes).any fun z =>
    decide (20 ≤ z.e) && z.f.toNat == f && z.price r == best r f

def bin (r f : Nat) : Bool :=
  let w := winners r f
  !w.isEmpty && w.all (hit r f)

def finiteBins (r : Nat) : Bool :=
  (List.range (max 285 (exactStart r))).all (bin r)

/-- At k=15 even the cheapest family lies beyond every crossover. -/
def family (j : Fin 17) : Bool :=
  (tryBoard (Law.shortShape j) 1 blankBytes).any fun z =>
    let b := z.f.toNat
    decide (20 ≤ z.e ∧ 285 ≤ b) &&
    [6,7,8,9,10].all fun r =>
      (List.range 15).all (fun k =>
        permit false (decoded (Law.shortCode j).1) (later (Law.shortCode j).2 k)
          (b+k) r (z.price r + k*slope r)) &&
      (if j.val = 4 then decide (b=285 ∧ z.price r + Menu.offset r = slope r * b)
       else decide (z.price r + Menu.offset r < slope r * b))

def running (r : Nat) : Nat → Nat
  | 0 => best r 0
  | b+1 => max (running r b) (best r (b+1))

def ceiling (r b : Nat) :=
  if b < atMostStart r then running r b else affine r b

def crossing (r : Nat) : Bool :=
  let e := exactStart r
  let w := atMostStart r
  decide (affine r (e-1) < best r (e-1) ∧
    affine r (w-1) < running r (w-1) ∧ running r (w-1) < affine r w)

end Langton.Exclusion.Radius.Plus
