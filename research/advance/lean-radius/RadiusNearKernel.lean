import ExCostKernel

/-! Executable direct replay for the radius theorem. The common path
    computes the five- and ten-window totals. A second pass for one
    length is needed only if its trivial upper bound is too large. -/

namespace Langton.Exclusion.Radius
open Fast

def limits : List Nat :=
  [0,0,0,0,0,8630,34715,67408,109416,145469,173750,
   200000,220000,249000,249000,277000,277000,277000,300000,300000,300000,300000]

def peak (r : Nat) := (limits[r]?).getD 0

def tests : List Nat := [6,7,8,9,11,12,14,17,21]

def representative (r : Nat) :=
  if r ≤ 12 then r else if r ≤ 14 then 14 else if r ≤ 17 then 17 else 21

def cap : Nat := 320400

/-- The output contains a certified stopping time, the exact five- and
    ten-window costs, and the stamped board after those moves. -/
abbrev Result := Nat × UInt32 × UInt32 × ByteArray

def rapid (stamp : UInt8) (hint : Nat) :
    Nat → UInt32 → UInt32 → UInt32 → UInt32 → UInt32 → ByteArray → Option Result
  | 0, _, _, _, _, _, _ => none
  | k+1, p, d, h, f, g, a =>
    if h == 199862 && k ≤ hint && tail a stamp p d then some (cap-(k+1),f,g,a)
    else if inside p then
      if hi : p.toNat < a.size then
        let b := a.get p.toNat hi == stamp
        let q := nextDir d b
        let z := (2*h + if b then 1 else 0) % 1048576
        let w := if k ≤ cap-10 then Cost.coin z else 0
        let t := a.set p.toNat (if b then 0 else stamp) hi
        rapid stamp hint k (move p q) q z (f+w/2) (g+w%2) t
      else none
    else none

def tryBoard (cells : Shape) (stamp : UInt8) (a : ByteArray) : Option Result :=
  if fits cells then
    rapid stamp (Fast.hint cells - (fuel-cap)) cap 295296 0 1 0 0 (paint stamp cells a)
  else none

/-- A 21-bit block is charged when its first r bits are absent. -/
def words (divisor : Nat) := Std.HashSet.ofList (legal21.map (· / divisor))

def readFee (divisor : Nat) (dict : Std.HashSet Nat) (u : Nat) : Nat :=
  if dict.contains (u/divisor) then 0 else 1

def charge (r : Nat) := readFee (2^(21-r)) (words (2^(21-r)))

def review (bill : Nat → Nat) (elapsed : Nat) :
    Nat → UInt32 → UInt32 → UInt32 → Nat → ByteArray → Option Nat
  | 0, _, _, _, z, _ => some z
  | k+1, p, d, h, z, a =>
    if inside p then
      if hi : p.toNat < a.size then
        let b := a.get p.toNat hi == 1
        let q := nextDir d b
        let u := 2*h + if b then 1 else 0
        let amount := if k < elapsed-20 then bill u.toNat else 0
        let next := a.set p.toNat (if b then 0 else 1) hi
        review bill elapsed k (move p q) q (u%1048576) (z+amount) next
      else none
    else none

def recount (cells : Shape) (e r : Nat) : Option Nat :=
  review (readFee (2^(21-r)) (words (2^(21-r)))) e e 295296 0 1 0 (paint 1 cells blankBytes)

def passes (cells : Shape) (e g r : Nat) : Bool :=
  decide ((if r ≤ 10 then g else e) ≤ peak r) ||
   (recount cells e r).any (fun n => decide (n ≤ peak r))

def good (cells : Shape) (e f g : Nat) : Bool :=
  decide (f ≤ peak 5 ∧ g ≤ peak 10) && tests.all (passes cells e g)

def batch (s : Shape) : List Site → Nat → ByteArray → Bool
  | [], _, _ => true
  | p::rest, j, a =>
    let cells := translates s p
    match tryBoard cells j.toUInt8 a with
    | none => false
    | some (e,f,g,b) =>
      good cells e f.toNat g.toNat &&
      (if j = 255 then batch s rest 1 blankBytes
       else batch s rest (j+1) b)

def near (s : Shape) : Bool := batch s (direct s) 1 blankBytes

def single (s : Shape) : Bool :=
  (tryBoard s 1 blankBytes).any (fun z => good s z.1 z.2.1.toNat z.2.2.1.toNat)

def shapes4 := inBox 4 4

end Langton.Exclusion.Radius
