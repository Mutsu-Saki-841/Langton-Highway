import PlusKernel

/-! A bank of short-window witnesses. Only the selected witness is used
    by the proof. No soundness or completeness property is assumed about
    the routine that suggests the index. -/

namespace Langton.Exclusion.Radius.Joint.Corner

structure Card where
  code : Nat
  pos : Site
  mobile : Bool
  fee : Nat
  a : Nat
  b : Nat
  c : Nat
  d : Nat
  e : Nat
deriving Repr

def Card.atStep (w : Card) (n : Nat) := later w.pos n

def Card.price (w : Card) (r : Nat) :=
  if r = 5 then w.fee else if r = 6 then w.a else if r = 7 then w.b else
  if r = 8 then w.c else if r = 9 then w.d else w.e

def Card.accepts (w : Card) (z : Plus.Receipt) : Bool :=
  decide (20 ≤ z.e) && z.f.toNat == w.fee && z.g.toNat == w.a &&
    z.i.toNat == w.b && z.j.toNat == w.c && z.l.toNat == w.d && z.v.toNat == w.e

def Card.walk (w : Card) : Nat → Site → Bool
  | 0, _ => false
  | j+1, p =>
    let cells := translates (decoded w.code) p
    (Plus.tryBoard cells 1 blankBytes).any w.accepts &&
      (!w.mobile || Radius.bridge p cells || w.walk j (later p 1))

def Card.valid (w : Card) :=
  anchored (decoded w.code) && decide (w.pos.1 ≤ 0 ∧ w.pos.2 ≤ 0 ∨ w.mobile = false) &&
  w.walk 12 w.pos

def Card.limit (w : Card) : Bool :=
  decide ((w.fee ≤ 5348 →
      w.a ≤ 21826 ∧ w.b ≤ 42522 ∧ w.c ≤ 69122 ∧ w.d ≤ 91844 ∧ w.e ≤ 109665) ∧
    w.fee ≤ 8630 ∧ w.a ≤ 34715 ∧ w.b ≤ 67408 ∧ w.c ≤ 109416 ∧
    w.d ≤ 145469 ∧ w.e ≤ 173750 ∧
    (w.a = 34715 ∨ w.b = 67408 ∨ w.c = 109416 ∨ w.d = 145469 ∨ w.e = 173750 →
      w.code = 0xB2F3 ∧ w.pos = (-92,-75) ∧ w.mobile = false ∧ w.fee = 8605))

def Card.read (s : String) : Card :=
  match (s.splitOn ",").map (fun x => x.toInt?.getD 0) with
  | [m,x,y,t,f,a,b,c,d,e] => ⟨m.toNat,(x,y),decide (t = 1),f.toNat,
      a.toNat,b.toNat,c.toNat,d.toNat,e.toNat⟩
  | _ => ⟨0,(0,0),false,0,0,0,0,0,0⟩

def readCards (parts : List String) : Array Card :=
  (parts.flatMap fun t => (t.splitOn ";").map Card.read).toArray

/-- This proposal matrix can be replaced by any function of the same type.
    A bad suggestion can only prevent the exhaustive test from passing. -/
abbrev Hint := Nat → Nat → Nat → Nat

def stride := 8631
def row (f R : Nat) := min f 8630 + min R 164 * stride

def plane (bank : Array Card) (r : Nat) : Array Nat := Id.run do
  let mut a := Array.replicate (stride * 165) 0
  for h : i in [:bank.size] do
    let w := bank[i]
    let j := row w.fee (radius w.pos)
    let z := (1+w.price r) * bank.size + i
    if z > (a[j]?).getD 0 then a := a.setIfInBounds j z
  for v in [:165] do
    let mut before := 0
    for f in [:stride] do
      let j := f + stride*v
      let above := if v = 0 then 0 else (a[j-stride]?).getD 0
      let cell := (a[j]?).getD 0
      let next := max before (max above cell)
      a := a.setIfInBounds j next
      before := next
  return a

def planes (bank : Array Card) : Array (Array Nat) :=
  #[plane bank 5, plane bank 6, plane bank 7,
                plane bank 8, plane bank 9, plane bank 10]

def makeHint (bank : Array Card) (tabs : Array (Array Nat)) : Hint :=
  fun f R r =>
    let tab := (tabs[r-5]?).getD #[]
    ((tab[row f R]?).getD 0) % bank.size

def wins (bank : Array Card) (pick : Hint) (f R r v : Nat) : Bool :=
  (bank[pick f R r]?).any fun w =>
    decide (w.fee ≤ f ∧ radius w.pos ≤ R ∧
      (v < w.price r ∨ (r = 5 ∧ v = w.price r)))

def beaten (bank : Array Card) (pick : Hint) (p : Site) (z : Plus.Receipt) :=
  let f := z.f.toNat
  let R := radius p
  wins bank pick f R 5 f && wins bank pick f R 6 z.g.toNat &&
  wins bank pick f R 7 z.i.toNat && wins bank pick f R 8 z.j.toNat &&
  wins bank pick f R 9 z.l.toNat && wins bank pick f R 10 z.v.toNat

def named (bank : Array Card) (s : Shape) (p : Site) (moves : Bool) : Bool :=
  bank.toList.any fun w =>
    let k := (w.pos.1-p.1).toNat/2
    (w.mobile || (!moves && k == 0)) && w.atStep k == p && decoded w.code == s

def blank (bank : Array Card) (pick : Hint) :=
  (Plus.tryBoard [] 1 blankBytes).any fun z =>
    decide (20 ≤ z.e) && beaten bank pick (0,0) z

def batch (bank : Array Card) (pick : Hint) (s : Shape) : List Site → Nat → ByteArray → Bool
  | [], _, _ => true
  | p :: ps, j, a =>
    match Plus.tryBoard (translates s p) j.toUInt8 a with
    | none => false
    | some z =>
      decide (20 ≤ z.e) && (beaten bank pick p z || named bank s p false) &&
      (if j = 255 then batch bank pick s ps 1 blankBytes
       else batch bank pick s ps (j+1) z.board)

def along (bank : Array Card) (pick : Hint) (s : Shape) : Nat → Site → Bool
  | 0, _ => false
  | i+1, p =>
    let cells := translates s p
    (Plus.tryBoard cells 1 blankBytes).any fun z =>
      decide (20 ≤ z.e) &&
      (((beaten bank pick p z || named bank s p true) && Radius.bridge p cells) ||
       ((beaten bank pick p z || named bank s p false) && along bank pick s i (later p 1)))

def near (bank : Array Card) (pick : Hint) (s : Shape) :=
  batch bank pick s (direct s) 1 blankBytes

def rays (bank : Array Card) (pick : Hint) (s : Shape) :=
  (boundary s).all fun p => special.contains (s,p) || along bank pick s tries p

end Langton.Exclusion.Radius.Joint.Corner
