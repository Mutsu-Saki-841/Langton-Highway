import RadiusRayKernel

/-! An evaluator for strips of arbitrary positive width 4d. The two
    lists of readings support simultaneous reweighting of a single
    trace. Departures are recorded, including steps out of the band. -/

namespace Langton.Exclusion.Radius.Driver

abbrev Update := Nat → Nat → Nat

def move (f : Update) (d : Nat) (c : Int) (s : Job) : Job :=
  let b := lookup s.a s.x s.y
  let q := rotate s.dir b
  let x := mx s.x q
  let y := my s.y q
  let z := f s.hist (if b then 1 else 0)
  let h := -s.x-s.y
  let k := -x-y
  let l := if touches c h k then (x-2*d,y-2*d,q,z)::s.lowLog else s.lowLog
  let r := if touches (c+4*d) h k then (x,y,q,z)::s.highLog else s.highLog
  ⟨x,y,q,z,l,r,write s.a s.x s.y (!b)⟩

def inBand (d : Nat) (c : Int) (s : Job) : Bool :=
  decide (-s.x-s.y < c+4*d) && !decide (-s.x-s.y < c)

def raw (s : Job) : Nat := 2*s.hist + if lookup s.a s.x s.y then 1 else 0

structure Walk where
  job : Job
  full : List Nat
  copied : List Nat

def scan (f : Update) (d : Nat) (c : Int) : Nat → List Nat → List Nat → Job → Option Walk
  | 0, full, copied, s => some ⟨s,full,copied⟩
  | k+1, full, copied, s =>
    if valid s.a s.x s.y then
      let u := raw s
      let patch := if inBand d c s then u::copied else copied
      scan f d c k (u::full) patch (move f d c s)
    else none

def execute (f : Update) (d : Nat) (c : Int) (t : Nat) (cells : Shape) : Option Walk :=
  if fits cells then scan f d c t [] [] (lay cells start) else none

def total (fee : Nat → Nat) (xs : List Nat) : Nat :=
  xs.foldl (fun a u => a+fee u) 0

def joined (z : Walk) : Bool := z.job.lowLog == z.job.highLog

def high (d : Nat) (c : Int) (z : Walk) : Bool :=
  decide (c+4*d ≤ -z.job.x-z.job.y)

def lowEnd (c : Int) (z : Walk) : Bool :=
  decide (-z.job.x-z.job.y < c)

end Langton.Exclusion.Radius.Driver
