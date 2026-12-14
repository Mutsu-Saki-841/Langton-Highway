import Std

/-!
The executable part of the exclusion check. This file imports only Std.
All links to the infinite-plane dynamics are proved in the other modules.
Positions use signed integers and the origin faces north. On an escaped
departure the finite simulation fails. ByteArray is only a representation
of tapes of bounded support, with zero outside the array.
-/

namespace Langton.Exclusion

abbrev Site := Int × Int
abbrev Shape := List Site

@[inline] def plus (a b : Site) : Site := (a.1+b.1, a.2+b.2)
@[inline] def minus (a b : Site) : Site := (a.1-b.1, a.2-b.2)
@[inline] def level (p : Site) : Int := -p.1-p.2
@[inline] def vx (d : Nat) : Int := if d == 1 || d == 2 then 2 else -2
@[inline] def vy (d : Nat) : Int := if d == 0 || d == 1 then 2 else -2
def vel (d : Nat) : Site := (vx d, vy d)
def rayPos (d : Nat) (q : Site) (n : Nat) : Site :=
  (q.1 + vx d * n, q.2 + vy d * n)

@[inline] def mx (x : Int) (d : Nat) : Int :=
  if d == 1 then x+1 else if d < 3 then x else x-1
@[inline] def my (y : Int) (d : Nat) : Int :=
  if d == 0 then y+1 else if d == 2 then y-1 else y
@[inline] def rotate (d : Nat) (b : Bool) : Nat := (d + if b then 3 else 1) % 4
@[inline] def storeBit (hist : Nat) (b : Bool) : Nat := (2*hist + if b then 1 else 0) % 1048576

def width : Nat := 768
def blankBytes : ByteArray := ⟨Array.replicate (width*width) 0⟩
@[inline] def fitting (x y : Int) : Bool :=
  decide (-384 ≤ x ∧ x < 384 ∧ -384 ≤ y ∧ y < 384)
@[inline] def location (x y : Int) : Nat := (y+384).toNat*768 + (x+384).toNat
@[inline] def valid (a : ByteArray) (x y : Int) : Bool :=
  fitting x y && decide (location x y < a.size)

@[inline] def lookup (a : ByteArray) (x y : Int) : Bool :=
  if fitting x y then
    if h : location x y < a.size then a.get (location x y) h != 0 else false
  else false

@[inline] def write (a : ByteArray) (x y : Int) (b : Bool) : ByteArray :=
  if h : location x y < a.size then
    a.set (location x y) (if b then 1 else 0) h
  else a

def addBlack : List Site → ByteArray → ByteArray
  | [], a => a
  | p :: rest, a => addBlack rest (write a p.1 p.2 true)

def fits (cells : List Site) : Bool := cells.all (fun p => fitting p.1 p.2)

/-- One bit for each of the first two points, and white thereafter.
    Different headings are listed explicitly. -/
abbrev Lane := Site × Bool × Bool
def lanes : Nat → List Lane
  | 0 => [((-3,-1),true,true),((-2,0),false,true),((-1,0),false,true),
          ((-6,0),true,false),((-5,0),true,false),((-4,0),true,false),
          ((-2,-1),true,false),((-2,1),true,false),((-1,1),true,false),
          ((0,0),true,false),((0,1),true,false),((0,2),true,false),
          ((-8,1),false,false),((-7,0),false,false),((-7,1),false,false),
          ((-6,1),false,false),((-3,0),false,false),((-3,1),false,false),
          ((-1,2),false,false),((-1,3),false,false),((-1,4),false,false),
          ((0,3),false,false)]
  | 1 => [((-1,3),true,true),((0,1),false,true),((0,2),false,true),
          ((-1,2),true,false),((0,0),true,false),((0,4),true,false),
          ((0,5),true,false),((0,6),true,false),((1,0),true,false),
          ((1,1),true,false),((1,2),true,false),((2,0),true,false),
          ((0,3),false,false),((0,7),false,false),((1,3),false,false),
          ((1,6),false,false),((1,7),false,false),((1,8),false,false),
          ((2,1),false,false),((3,0),false,false),((3,1),false,false),
          ((4,1),false,false)]
  | 2 => [((3,1),true,true),((1,0),false,true),((2,0),false,true),
          ((0,-2),true,false),((0,-1),true,false),((0,0),true,false),
          ((1,-1),true,false),((2,-1),true,false),((2,1),true,false),
          ((4,0),true,false),((5,0),true,false),((6,0),true,false),
          ((0,-3),false,false),((1,-4),false,false),((1,-3),false,false),
          ((1,-2),false,false),((3,-1),false,false),((3,0),false,false),
          ((6,-1),false,false),((7,-1),false,false),((7,0),false,false),
          ((8,-1),false,false)]
  | 3 => [((1,-3),true,true),((0,-2),false,true),((0,-1),false,true),
          ((-2,0),true,false),((-1,-2),true,false),((-1,-1),true,false),
          ((-1,0),true,false),((0,-6),true,false),((0,-5),true,false),
          ((0,-4),true,false),((0,0),true,false),((1,-2),true,false),
          ((-4,-1),false,false),((-3,-1),false,false),((-3,0),false,false),
          ((-2,-1),false,false),((-1,-8),false,false),((-1,-7),false,false),
          ((-1,-6),false,false),((-1,-3),false,false),((0,-7),false,false),
          ((0,-3),false,false)]
  | _ => []

@[inline] def escaped (dx x : Int) : Bool :=
  if dx < 0 then decide (x < -384) else decide (384 ≤ x)

def clearLane (a : ByteArray) (dx dy : Int) : Nat → Int → Int → Bool
  | 0, _, _ => false
  | n+1, x, y =>
    escaped dx x || (!lookup a x y && clearLane a dx dy n (x+dx) (y+dy))

def laneOk (a : ByteArray) (x y : Int) (d : Nat) (r : Lane) : Bool :=
  let u := x+r.1.1
  let v := y+r.1.2
  let dx := vx d
  let dy := vy d
  (lookup a u v == r.2.1) &&
  (lookup a (u+dx) (v+dy) == r.2.2) &&
  clearLane a dx dy 800 (u+dx+dx) (v+dy+dy)

def ready (a : ByteArray) (x y : Int) (d : Nat) : Bool :=
  decide (d < 4) && (lanes d).all (laneOk a x y d)

/-- Only the implication from a successful return matters. The suffix
    test is a cheap way of deciding when to try a full tail certificate. -/
def search : Nat → Int → Int → Nat → Nat → ByteArray → Bool
  | 0, _, _, _, _, _ => false
  | n+1, x, y, d, hist, a =>
    (hist == 199862 && ready a x y d) ||
    (valid a x y &&
      let b := lookup a x y
      let q := rotate d b
      search n (mx x q) (my y q) q (storeBit hist b) (write a x y (!b)))

def fuel : Nat := 400000

def near (cells : Shape) : Bool :=
  fits cells && search fuel 0 0 0 1 (addBlack cells blankBytes)

def distinct {α : Type} [BEq α] [Hashable α] (xs : List α) : List α :=
  (Std.HashSet.ofList xs).toList

/-- Blank positions in reverse chronological order. Invalid addresses
    force an empty result. The proof checks that the list is complete. -/
def preludePath : Nat → Int → Int → Nat → ByteArray → List Site → List Site
  | 0, _, _, _, _, acc => acc
  | n+1, x, y, d, a, acc =>
    if valid a x y then
      let b := lookup a x y
      let q := rotate d b
      preludePath n (mx x q) (my y q) q (write a x y (!b)) ((x,y) :: acc)
    else []

def frontier : Int := 272
def horizon : Nat := 9977+104*72
def before : List Site := preludePath horizon 0 0 0 blankBytes []
def blankSites : List Site := distinct before
def anchors (s : Shape) : List Site :=
  blankSites.flatMap (fun q => s.map (minus q))

def translates (s : Shape) (p : Site) : Shape := s.map (plus p)
def direct (s : Shape) : List Site :=
  distinct ((anchors s).filter (fun p => decide (level p < frontier)))

def later (p : Site) (n : Nat) : Site :=
  (p.1 - 2*(n:Int), p.2 - 2*(n:Int))

def normalize (p : Site) : Site :=
  let j := (level p-frontier)/4
  (p.1 + 2*j, p.2 + 2*j)

def boundary (s : Shape) : List Site :=
  distinct (((anchors s).filter (fun p => decide (frontier ≤ level p))).map normalize)

def checkNear (s : Shape) : Bool := (direct s).all (fun p => near (translates s p))

/-- Grow one edge-connected cell. Normalizing after sorting is solely
    for efficiency. The coverage argument uses membership equivalence. -/
def sortedShift (s : Shape) : Shape :=
  let x := s.foldl (fun a p => min a p.1) 0
  let y := s.foldl (fun a p => min a p.2) 0
  (s.map (fun p => minus p (x,y))).mergeSort (fun a b =>
    decide (a.1 < b.1 ∨ (a.1 = b.1 ∧ a.2 ≤ b.2)))

def adjacent (p : Site) : Shape :=
  [(p.1+1,p.2),(p.1-1,p.2),(p.1,p.2+1),(p.1,p.2-1)]

def grow (s : Shape) : List Shape :=
  s.flatMap fun p => ((adjacent p).filter (fun q => !s.contains q)).map
    (fun q => sortedShift (q :: s))

def shapes : Nat → List Shape
  | 0 => [[(0,0)]]
  | n+1 => distinct ((shapes n).flatMap grow)

def connectedShapes (m : Nat) : List Shape := (List.range m).flatMap shapes

end Langton.Exclusion
