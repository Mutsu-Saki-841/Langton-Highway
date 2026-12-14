import PlusKernel

/-! Five strict comparisons on the catalogue outside the 4 by 4 box.
    A single replay charges all six windows. For a copied ray we only
    need the equality of the short counts, with no rate restriction. -/

namespace Langton.Exclusion.Radius.Extension
open Fast

def extras := catalogue.filter fun s => !(Cost.square s)

def limit (r f : Nat) :=
  Menu.affine r (if f < Menu.exactStart r then Menu.atMostStart r else f)

def test (z : Plus.Receipt) : Bool :=
  decide (20 ≤ z.e) && [6,7,8,9,10].all fun r => decide (z.price r < limit r z.f.toNat)

def batch (s : Shape) : List Site → Nat → ByteArray → Bool
  | [], _, _ => true
  | p::rest, j, a =>
    match Plus.tryBoard (translates s p) j.toUInt8 a with
    | none => false
    | some z =>
      test z &&
      (if j = 255 then batch s rest 1 blankBytes
       else batch s rest (j+1) z.board)

def near (s : Shape) : Bool := batch s (direct s) 1 blankBytes

def single (cells : Shape) : Bool :=
  (Plus.tryBoard cells 1 blankBytes).any test

def scan (c : Int) : Nat → Job → Bool
  | 0, _ => false
  | k+1, s =>
    if terminal c s then s.lowLog == s.highLog && decide (20 ≤ cap-(k+1))
    else permitted c s && scan c k (tick c s)

def primary (cells : Shape) : Bool :=
  deep 256 cells && match common with
    | none => false
    | some (s,_,_) => scan 22 (cap-preSteps) (lay cells s)

def alternate (cells : Shape) (c : Int) : Bool :=
  decide (22 ≤ c) && deep (c+4) cells && scan c cap (lay cells start)

def bridge (cells : Shape) : Bool :=
  fits cells && (primary cells || cuts.any (alternate cells))

def along (s : Shape) : Nat → Site → Bool
  | 0, _ => false
  | n+1, p =>
    let cells := translates s p
    single cells && (bridge cells || along s n (later p 1))

def rays (s : Shape) : Bool :=
  nonnegative s && (boundary s).all fun p => along s tries p

end Langton.Exclusion.Radius.Extension
