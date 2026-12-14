import ExKernel

/-! Fast uniform finite replay. Only the index, heading, rolling suffix
    and colour stamp use fixed-width arithmetic. Every successful test
    is related to the exact integer-plane dynamics in ExFastSound. -/

namespace Langton.Exclusion.Fast

@[inline] def inside (p : UInt32) : Bool :=
  768 ≤ p && p < 589056 && 0 < p%768 && p%768 < 767

def cell (p : UInt32) : Site := ((p.toNat%768:Int)-384,(p.toNat/768:Int)-384)

@[inline] def nextDir (d : UInt32) (b : Bool) : UInt32 :=
  (d + if b then 3 else 1) % 4

@[inline] def move (p d : UInt32) : UInt32 :=
  if d==0 then p+768 else if d==1 then p+1 else if d==2 then p-768 else p-1

@[inline] def probe (a : ByteArray) (stamp : UInt8) (p : Site) : Bool :=
  if fitting p.1 p.2 then
    if h : location p.1 p.2 < a.size then a.get (location p.1 p.2) h == stamp else false
  else false

def writeOne (stamp : UInt8) (a : ByteArray) (p : Site) : ByteArray :=
  if h : location p.1 p.2 < a.size then a.set (location p.1 p.2) stamp h else a

def paint (stamp : UInt8) : List Site → ByteArray → ByteArray
  | [], a => a
  | p :: rest, a => paint stamp rest (writeOne stamp a p)

def lastAxis (x dx : Int) : Nat :=
  if dx < 0 then (x+384).toNat/2 else (383-x).toNat/2

def countWhite (p : Site) (d : Nat) : Nat :=
  min (lastAxis p.1 (vx d)) (lastAxis p.2 (vy d)) - 1

def stride (d : Nat) : Int := 768*vy d + vx d

@[inline] def nextIndex (δ : Int) (i : Nat) : Nat :=
  if δ < 0 then i-δ.natAbs else i+δ.natAbs

def clear (a : ByteArray) (stamp : UInt8) (δ : Int) : Nat → Nat → Bool
  | 0, _ => true
  | k+1, i =>
    if h : i < a.size then
      a.get i h != stamp && clear a stamp δ k (nextIndex δ i)
    else false

def lane (a : ByteArray) (stamp : UInt8) (p : Site) (d : Nat) (r : Lane) : Bool :=
  let q := plus p r.1
  let z := rayPos d q 2
  fitting q.1 q.2 &&
  (probe a stamp q == r.2.1) &&
  (probe a stamp (rayPos d q 1) == r.2.2) &&
  clear a stamp (stride d) (countWhite q d) (location z.1 z.2)

def tail (a : ByteArray) (stamp : UInt8) (p d : UInt32) : Bool :=
  decide (d.toNat < 4) && (lanes d.toNat).all (lane a stamp (cell p) d.toNat)

/-- A suffix comparison only decides *when to try* the full certificate.
    A bad time hint can only make the checker fail. -/
def find (stamp : UInt8) (hint : Nat) :
    Nat → UInt32 → UInt32 → UInt32 → ByteArray → Option ByteArray
  | 0, _, _, _, _ => none
  | k+1, p, d, h, a =>
    if h == 199862 && k ≤ hint && tail a stamp p d then some a
    else if inside p then
      if hi : p.toNat < a.size then
        let b := a.get p.toNat hi == stamp
        let q := nextDir d b
        let z := (2*h + if b then 1 else 0) % 1048576
        let t := a.set p.toNat (if b then 0 else stamp) hi
        find stamp hint k (move p q) q z t
      else none
    else none

/-- The maps supply only a cheap lower estimate for the first interesting
    suffix. No proof uses the ordering, correctness or coverage of a hint. -/
def hints : Std.HashMap Site Nat :=
  (before.reverse.zipIdx).reverse.foldl (fun m e => m.insert e.1 e.2) ∅

def hint (cells : Shape) : Nat :=
  fuel - cells.foldl (fun n p => min n (hints.getD p horizon)) horizon

def trial (cells : Shape) (stamp : UInt8) (a : ByteArray) : Option ByteArray :=
  if fits cells then find stamp (hint cells) fuel 295296 0 1 (paint stamp cells a)
  else none

/-- Up to 255 placements share a byte array. Old, lower stamps act as
    white. The next batch always starts from the all-zero constant. -/
def batch (s : Shape) : List Site → Nat → ByteArray → Bool
  | [], _, _ => true
  | p::rest, j, a =>
    match trial (translates s p) j.toUInt8 a with
    | none => false
    | some b =>
      if j = 255 then batch s rest 1 blankBytes
      else batch s rest (j+1) b

def checked (s : Shape) : Bool := batch s (direct s) 1 blankBytes

end Langton.Exclusion.Fast
