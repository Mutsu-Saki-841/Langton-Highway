import RadiusNearKernel

/-! A synchronised observer for all window lengths. The residue carries
    the last twenty reads. Above it we keep a nondecreasing label,
    raised by one at every forbidden length-21 word. A copied strip
    consists of legal words, using only the recorded labels. -/

namespace Langton.Exclusion.Radius

def remember (h b : Nat) : Nat :=
  let u := 2*h+b
  (h/1048576 + pay21 (u%2097152))*1048576 + u%1048576

def tick (c : Int) (s : Job) : Job :=
  let b := lookup s.a s.x s.y
  let d := rotate s.dir b
  let x := mx s.x d
  let y := my s.y d
  let z := remember s.hist (if b then 1 else 0)
  let h := -s.x-s.y
  let k := -x-y
  let l := if touches c h k then (x-2,y-2,d,z)::s.lowLog else s.lowLog
  let r := if touches (c+4) h k then (x,y,d,z)::s.highLog else s.highLog
  ⟨x,y,d,z,l,r,write s.a s.x s.y (!b)⟩

def band (c : Int) (s : Job) : Bool :=
  decide (-s.x-s.y < c+4) && !decide (-s.x-s.y < c)

def permitted (c : Int) (s : Job) : Bool :=
  valid s.a s.x s.y && (!band c s ||
     table21.contains ((2*s.hist + if lookup s.a s.x s.y then 1 else 0)%2097152))

def terminal (c : Int) (s : Job) : Bool :=
  s.hist%1048576 == 199862 && (onLeft c s || onRight c s) && ready s.a s.x s.y s.dir

def record (c : Int) (s : Job) (tags : List Nat) : List Nat :=
  if band c s then tags.insert (s.hist/1048576) else tags

def count (c : Int) (s : Job) : Nat := if band c s then 1 else 0

def radius (p : Site) : Nat := max p.1.natAbs p.2.natAbs

def bounds (p : Site) (e a z : Nat) : Bool :=
  decide (p.1 ≤ 0 ∧ p.2 ≤ 0 ∧ 20 ≤ e ∧ e ≤ cap ∧
    a ≤ 624 ∧ 2*e + 883*a < 845016 + radius p * a ∧
    z ≤ 6 ∧ (z ≤ 4 ∨ e ≤ 203000) ∧ (z ≤ 5 ∨ e ≤ 178000))

def scan (p : Site) (c : Int) : Nat → Nat → List Nat → Job → Bool
  | 0, _, _, _ => false
  | k+1, a, tags, s =>
    if terminal c s then s.lowLog == s.highLog && bounds p (cap-(k+1)) a tags.length
    else permitted c s && scan p c k (a+count c s) (record c s tags) (tick c s)

abbrev Prepared := Job × Nat × List Nat

def pre : Nat → Nat → List Nat → Job → Option Prepared
  | 0, a, tags, s => some (s,a,tags)
  | k+1, a, tags, s =>
    if decide (level (s.x,s.y) < 256) && permitted 22 s then
      pre k (a+count 22 s) (record 22 s tags) (tick 22 s)
    else none

def common := pre preSteps 0 [] start

def primary (p : Site) (cells : Shape) : Bool :=
  deep 256 cells && match common with
    | none => false
    | some (s,a,tags) => scan p 22 (cap-preSteps) a tags (lay cells s)

def alternate (p : Site) (cells : Shape) (c : Int) : Bool :=
  decide (22 ≤ c) && deep (c+4) cells && scan p c cap 0 [] (lay cells start)

def bridge (p : Site) (cells : Shape) : Bool :=
  fits cells && (primary p cells || cuts.any (alternate p cells))

def along (s : Shape) : Nat → Site → Bool
  | 0, _ => false
  | n+1, p =>
    let cells := translates s p
    single cells && (bridge p cells || along s n (later p 1))

def rays (s : Shape) : Bool :=
  (boundary s).all fun p => special.contains (s,p) || along s tries p

end Langton.Exclusion.Radius
