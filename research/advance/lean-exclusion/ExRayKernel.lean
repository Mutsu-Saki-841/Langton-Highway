import ExKernel

/-! Executable checks for whole rays, with two synchronised crossing logs.
    Every recorded head carries 20 previous bits. An optional shared blank
    prefix saves about 16,000 updates on the common cut. -/

namespace Langton.Exclusion

def legal21 : List Nat :=
  [1448716,800280,1600560,1103969,110787,221574,443149,886298,1772596,1448040,
   798928,1597857,1098562,99973,199947,399895,799791,1599582,1102012,106872,
   213744,427489,854978,1709956,1322761,548370,1096740,96328,192656,385313,
   770627,1541255,985359,1970718,1844285,1591418,1085684,74216,148432,296865,
   593730,1187460,277768,555536,1111073,124995,249991,499983,999966,1999933,
   1902714,1708276,1319400,541648,1083297,69442,138885,277771,555542,1111084,
   125017,250035,500071,1000143,2000286,1903420,1709689,1322227,547302,1094604,
   92056,184112,368225,736451,1472902,848652,1697305,1297458,497765,995531,
   1991062,1884973,1672795,1248438,399725,799450,1598901,1100651,104150,208300,
   416600,833200,1666401,1235651,374150,748301,1496603,896054,1792108,1487064,
   876976,1753953,1410755,724358]

def table21 : Std.HashSet Nat := Std.HashSet.ofList legal21
def pay21 (u : Nat) : Nat := if table21.contains u then 0 else 1

abbrev Signal := Int × Int × Nat × Nat

structure Job where
  x : Int
  y : Int
  dir : Nat
  hist : Nat
  lowLog : List Signal
  highLog : List Signal
  a : ByteArray

def start : Job := ⟨0,0,0,1,[],[],blankBytes⟩

def lay (cells : Shape) (s : Job) : Job := {s with a := addBlack cells s.a}

@[inline] def touches (c h k : Int) : Bool := decide (h < c) != decide (k < c)

@[inline] def permitted (c : Int) (s : Job) : Bool :=
  valid s.a s.x s.y &&
    let h := -s.x-s.y
    (decide (h < c ∨ c+4 ≤ h) ||
     table21.contains (2*s.hist + if lookup s.a s.x s.y then 1 else 0))

@[inline] def tick (c : Int) (s : Job) : Job :=
  let b := lookup s.a s.x s.y
  let d := rotate s.dir b
  let x := mx s.x d
  let y := my s.y d
  let z := storeBit s.hist b
  let h := -s.x-s.y
  let k := -x-y
  let l := if touches c h k then (x-2,y-2,d,z)::s.lowLog else s.lowLog
  let r := if touches (c+4) h k then (x,y,d,z)::s.highLog else s.highLog
  ⟨x,y,d,z,l,r,write s.a s.x s.y (!b)⟩

def onLeft (c : Int) (s : Job) : Bool :=
  decide (level (s.x,s.y) < c ∧ level (vel s.dir) ≤ 0) &&
    (lanes s.dir).all (fun r => decide (level (plus (s.x,s.y) r.1) < c))

def onRight (c : Int) (s : Job) : Bool :=
  decide (c+4 ≤ level (s.x,s.y) ∧ 0 ≤ level (vel s.dir)) &&
    (lanes s.dir).all (fun r => decide (c+4 ≤ level (plus (s.x,s.y) r.1)))

def terminal (c : Int) (s : Job) : Bool :=
  s.hist == 199862 && (onLeft c s || onRight c s) && ready s.a s.x s.y s.dir

def scan (c : Int) : Nat → Job → Bool
  | 0, _ => false
  | n+1, s =>
    if terminal c s then s.lowLog == s.highLog
    else permitted c s && scan c n (tick c s)

def pre : Nat → Job → Option Job
  | 0, s => some s
  | n+1, s =>
    if decide (level (s.x,s.y) < 256) && permitted 22 s then pre n (tick 22 s)
    else none

def preSteps : Nat := 15900
def warmed : Option Job := pre preSteps start

def deep (c : Int) (cells : Shape) : Bool :=
  cells.all (fun p => decide (c ≤ level p))

def typical (cells : Shape) : Bool :=
  deep 256 cells && match warmed with
    | none => false
    | some s => scan 22 (fuel-preSteps) (lay cells s)

def alternative (cells : Shape) (c : Int) : Bool :=
  decide (0 < c) && deep (c+4) cells && scan c fuel (lay cells start)

def cuts : List Int :=
  [64,128,192,224,96,160,48,32,40,56,80,144,176,208,240,112,72,88,104,120,136,152,168,184,200,216,232]

def bridge (cells : Shape) : Bool :=
  fits cells && (typical cells || cuts.any (alternative cells))

/-- If all cuts fail at a root, it must pass an ordinary finite check
    before the next root on the same ray can be tried. -/
def oneRay (s : Shape) : Nat → Site → Bool
  | 0, _ => false
  | n+1, p =>
    let cells := translates s p
    bridge cells || (near cells && oneRay s n (later p 1))

def tries : Nat := 96

def nonnegative (s : Shape) : Bool := s.all fun p => decide (0 ≤ p.1+p.2)

def checkRay (s : Shape) : Bool :=
  nonnegative s && (boundary s).all (oneRay s tries)

end Langton.Exclusion
