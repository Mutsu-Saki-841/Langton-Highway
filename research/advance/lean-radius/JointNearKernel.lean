import RadiusRayKernel

/-! A supplementary short-circuit for the joint budget-radius law.
    A direct position is accepted as soon as either a standard tail
    is certified or sufficient five-window cost has already accrued.
    The extra four charges cover the sentinel at the initial times. -/

namespace Langton.Exclusion.Radius.Joint
open Fast

def deadline : Nat := 300184

def threshold (p : Site) : Nat := (63*radius p + 19)/20 + 4

def sweep (stamp : UInt8) (hint : Nat) :
    Nat → UInt32 → UInt32 → UInt32 → UInt32 → ByteArray → Option ByteArray
  | 0, _, _, _, _, _ => none
  | k+1, p, d, h, left, a =>
    if left == 0 || (h == 199862 && k ≤ hint && tail a stamp p d) then some a
    else if inside p then
      if hi : p.toNat < a.size then
        let b := a.get p.toNat hi == stamp
        let q := nextDir d b
        let z := (2*h + if b then 1 else 0) % 1048576
        let t := a.set p.toNat (if b then 0 else stamp) hi
        sweep stamp hint k (move p q) q z (if z%32 == 10 then left-1 else left) t
      else none
    else none

def trial (cells : Shape) (p : Site) (stamp : UInt8) (a : ByteArray) : Option ByteArray :=
  if fits cells && decide (threshold p < 4294967296) then
    sweep stamp (Fast.hint cells - (fuel-deadline)) deadline 295296 0 1 (threshold p).toUInt32
      (paint stamp cells a)
  else none

def batch (s : Shape) : List Site → Nat → ByteArray → Bool
  | [], _, _ => true
  | p::rest, j, a =>
    match trial (translates s p) p j.toUInt8 a with
    | none => false
    | some b =>
      if j = 255 then batch s rest 1 blankBytes else batch s rest (j+1) b

def near (s : Shape) : Bool := batch s (direct s) 1 blankBytes

end Langton.Exclusion.Radius.Joint
