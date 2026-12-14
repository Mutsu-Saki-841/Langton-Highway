import ExFullKernel

/-! Extra campaign for exact five- and ten-read costs. This executable
    module only imports the existing lean simulators. Theorems connecting
    these checks to the infinite lattice are in the ExCost proof modules. -/

namespace Langton.Exclusion.Cost

open Fast

def ten : List Nat := legal21.map (· / 2048)
def f5 (u : Nat) : Nat := if u%1024 / 32 = 10 then 1 else 0
def f10 (u : Nat) : Nat := if ten.contains (u%1024) then 0 else 1

def fares : ByteArray :=
  ⟨Array.ofFn fun i : Fin 1024 => (2*f5 i.val + f10 i.val).toUInt8⟩

@[inline] def rate (i : Nat) : UInt8 :=
  if h : i < fares.size then fares.get i h else 0

@[inline] def coin (u : UInt32) : UInt32 :=
  (rate (u%1024).toNat).toUInt32

def limit : Nat := 371100

abbrev Result := UInt32 × UInt32 × ByteArray

/-- Both costs use the same observed ten-letter word. Its first five
    bits charge N5. No charge is recorded before the tenth read. -/
def search (stamp : UInt8) (hint : Nat) :
    Nat → UInt32 → UInt32 → UInt32 → UInt32 → UInt32 → ByteArray → Option Result
  | 0, _, _, _, _, _, _ => none
  | k+1, p, d, h, f, g, a =>
    if h == 199862 && k ≤ hint && tail a stamp p d then some (f,g,a)
    else if inside p then
      if hi : p.toNat < a.size then
        let b := a.get p.toNat hi == stamp
        let q := nextDir d b
        let z := (2*h + if b then 1 else 0) % 1048576
        let w := if k ≤ limit-10 then coin z else 0
        let t := a.set p.toNat (if b then 0 else stamp) hi
        search stamp hint k (move p q) q z (f+w/2) (g+w%2) t
      else none
    else none

def trial (cells : Shape) (stamp : UInt8) (a : ByteArray) : Option Result :=
  if fits cells then
    search stamp (Fast.hint cells - (fuel-limit)) limit 295296 0 1 0 0 (paint stamp cells a)
  else none

def single (cells : Shape) : Option (Nat × Nat) :=
  (trial cells 1 blankBytes).map fun r => (r.1.toNat,r.2.1.toNat)

def winner (b : Nat) := translates (decoded 0x453A) (425-2*(b:Int),454-2*(b:Int))

def narrowD9 : Shape :=
  (grid 12 1).filter fun p => (0x06D9 : Nat).testBit p.1.toNat

/-- Isolated candidates with cost above the ordinary-ray cap. -/
def hot : List (Shape × Nat × Nat) :=
  [(translates (decoded 0x0CA3) (20,-5),8630,169247),
   (translates (decoded 0x6F7C) (-80,-63),8315,165583),
   (translates (decoded 0x8AFF) (-33,-5),8147,160028),
   (translates (decoded 0xB2F3) (-92,-75),8605,173750),
   (translates (decoded 0xC473) (-75,-55),8110,161359),
   (translates narrowD9 (-89,-52),8255,161856)]

def square (s : Shape) := s.all fun p =>
  decide (0 ≤ p.1 ∧ p.1 < 4 ∧ 0 ≤ p.2 ∧ p.2 < 4)

def rival (f g : Nat) : Bool :=
  decide (g+5463 < 47*(if f = 280 then 280 else max 281 f))

def accept (box : Bool) (cells : Shape) (f g : Nat) : Bool :=
  decide (f ≤ 8630 ∧ g ≤ 173750) &&
  (decide (f ≤ 8011) || hot.contains (cells,f,g)) &&
  (!box || rival f g ||
    (decide (280 ≤ f ∧ f < 288 ∧ g+5463 = 47*f) && cells == winner f))

def batch (s : Shape) (box : Bool) : List Site → Nat → ByteArray → Bool
  | [], _, _ => true
  | p::rest, j, a =>
    let cells := translates s p
    match trial cells j.toUInt8 a with
    | none => false
    | some z =>
      accept box cells z.1.toNat z.2.1.toNat &&
      (if j = 255 then batch s box rest 1 blankBytes
       else batch s box rest (j+1) z.2.2)

def near (s : Shape) : Bool := batch s (square s) (direct s) 1 blankBytes

/-- For a ray we may overcharge the first nine steps. A slack of nine
    is sufficient for each statistic. -/
def permittedPair (box : Bool) (fg : Nat × Nat) : Bool :=
  decide (fg.1 ≤ 8011 ∧ fg.2 ≤ 173750) &&
    (!box || decide (fg.2+5463 < 47*max 280 (fg.1-9)))

def trace (c : Int) : Nat → Job → Nat → Nat → Option (Nat × Nat)
  | 0, _, _, _ => none
  | k+1, j, f, g =>
    if terminal c j then
      if j.lowLog == j.highLog then some (f,g) else none
    else if permitted c j then
      let t := tick c j
      let z := (rate (t.hist%1024)).toNat
      trace c k t (f+z/2) (g+z%2)
    else none

def prepare : Nat → Job → Nat → Nat → Option (Job × Nat × Nat)
  | 0, j, f, g => some (j,f,g)
  | k+1, j, f, g =>
    if decide (level (j.x,j.y) < 256) && permitted 22 j then
      let t := tick 22 j
      let z := (rate (t.hist%1024)).toNat
      prepare k t (f+z/2) (g+z%2)
    else none

def common := prepare preSteps start 0 0

def primary (cells : Shape) : Option (Nat × Nat) :=
  if fits cells && deep 256 cells then
    match common with
    | none => none
    | some (j,f,g) => trace 22 (fuel-preSteps) (lay cells j) f g
  else none

def alternate (cells : Shape) (c : Int) : Option (Nat × Nat) :=
  if fits cells && decide (0 < c) && deep (c+4) cells then
    trace c fuel (lay cells start) 0 0
  else none

def pass (box : Bool) (z : Option (Nat × Nat)) : Bool :=
  z.any (permittedPair box)

def bridge (box : Bool) (cells : Shape) : Bool :=
  pass box (primary cells) || cuts.any (fun c => pass box (alternate cells c))

def retry (box : Bool) (cells : Shape) : Bool :=
  (single cells).any (fun p => accept box cells p.1 p.2)

def along (s : Shape) (box : Bool) : Nat → Site → Bool
  | 0, _ => false
  | n+1, p =>
    let cells := translates s p
    bridge box cells || (retry box cells && along s box n (later p 1))

def rays (s : Shape) : Bool :=
  nonnegative s && (boundary s).all fun p =>
    special.contains (s,p) || along s (square s) tries p

def obstruction := translates (decoded 0xBD9F) (-11,6)
def lastOrdinary := translates (decoded 0x8FB5) (-143,-120)

end Langton.Exclusion.Cost
