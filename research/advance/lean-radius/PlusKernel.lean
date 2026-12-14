import PlusMenu

/-! Six charges per read, all based on the same ten-letter word.
    The direct campaign also certifies the upper error bound except
    at the one placement receiving a separate long-word proof. -/

namespace Langton.Exclusion.Radius.Plus
open Fast

def fee (r u : Nat) : Nat :=
  let d := 2^(10-r)
  if (Cost.ten.map (· / d)).contains (u%1024/d) then 0 else 1

def packet (u : Nat) := 32*fee 5 u + 16*fee 6 u + 8*fee 7 u +
  4*fee 8 u + 2*fee 9 u + fee 10 u

def fares : ByteArray := ⟨Array.ofFn fun i : Fin 1024 => (packet i.val).toUInt8⟩

@[inline] def rate (i : Nat) : UInt8 :=
  if h : i < fares.size then fares.get i h else 0

@[inline] def coin (u : UInt32) : UInt32 := (rate (u%1024).toNat).toUInt32

structure Receipt where
  e : Nat
  f : UInt32
  g : UInt32
  i : UInt32
  j : UInt32
  l : UInt32
  v : UInt32
  board : ByteArray

def Receipt.price (z : Receipt) (r : Nat) : Nat :=
  if r = 5 then z.f.toNat else if r = 6 then z.g.toNat else
  if r = 7 then z.i.toNat else if r = 8 then z.j.toNat else
  if r = 9 then z.l.toNat else z.v.toNat

def rapid (stamp : UInt8) (hint : Nat) :
    Nat → UInt32 → UInt32 → UInt32 →
    UInt32 → UInt32 → UInt32 → UInt32 → UInt32 → UInt32 → ByteArray → Option Receipt
  | 0, _, _, _, _, _, _, _, _, _, _ => none
  | k+1, p, d, h, f, g, i, j, l, v, a =>
    if h == 199862 && k ≤ hint && tail a stamp p d then
      some ⟨cap-(k+1),f,g,i,j,l,v,a⟩
    else if inside p then
      if hi : p.toNat < a.size then
        let b := a.get p.toNat hi == stamp
        let q := nextDir d b
        let z := (2*h + if b then 1 else 0) % 1048576
        let w := if k ≤ cap-10 then coin z else 0
        let t := a.set p.toNat (if b then 0 else stamp) hi
        rapid stamp hint k (move p q) q z
          (f+w/32) (g+w/16%2) (i+w/8%2) (j+w/4%2) (l+w/2%2) (v+w%2) t
      else none
    else none

def tryBoard (cells : Shape) (stamp : UInt8) (a : ByteArray) : Option Receipt :=
  if fits cells then
    rapid stamp (Fast.hint cells - (fuel-cap)) cap 295296 0 1 0 0 0 0 0 0 (paint stamp cells a)
  else none

def rival : Menu.Key := (0xB2F3,(-92,-75))

def guard (p : Site) (e : Nat) : Bool := decide (20*e < 6003676+2434*radius p)

def test (strict : Bool) (s : Shape) (p : Site) (z : Receipt) : Bool :=
  decide (20 ≤ z.e) && (guard p z.e || (!strict && Menu.realizes s p rival)) &&
  [6,7,8,9,10].all fun r => Menu.permit strict s p z.f.toNat r (z.price r)

def batch (s : Shape) : List Site → Nat → ByteArray → Bool
  | [], _, _ => true
  | p::rest, j, a =>
    match tryBoard (translates s p) j.toUInt8 a with
    | none => false
    | some z =>
      test false s p z &&
      (if j = 255 then batch s rest 1 blankBytes
       else batch s rest (j+1) z.board)

def near (s : Shape) : Bool := batch s (direct s) 1 blankBytes

def single (s : Shape) (p : Site) : Bool :=
  (tryBoard (translates s p) 1 blankBytes).any (test true s p)

def scan (p : Site) (c : Int) : Nat → Nat → List Nat → Job → Bool
  | 0, _, _, _ => false
  | k+1, a, tags, s =>
    if terminal c s then s.lowLog == s.highLog && bounds p (cap-(k+1)) a tags.length &&
      guard p (cap-(k+1))
    else permitted c s && scan p c k (a+count c s) (record c s tags) (tick c s)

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
    single s p && (bridge p cells || along s n (later p 1))

def rays (s : Shape) : Bool :=
  (boundary s).all fun p => special.contains (s,p) || along s tries p

end Langton.Exclusion.Radius.Plus
