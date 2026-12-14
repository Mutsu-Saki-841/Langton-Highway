import ExRayKernel

/-! Shape lists for the exclusion test. Every computation here is pure
    Lean. A flagged pair specifies both a shape and one particular ray. -/

namespace Langton.Exclusion

def grid (w h : Nat) : Shape :=
  (List.range w).flatMap fun (x : Nat) => (List.range h).map fun (y : Nat) => ((x:Int),(y:Int))

def subsets : Shape → List Shape
  | [] => [[]]
  | p :: ps =>
    let q := subsets ps
    q ++ q.map (p :: ·)

def anchored (s : Shape) : Bool :=
  s.any (fun p => p.1 == 0) && s.any (fun p => p.2 == 0)

def inBox (w h : Nat) : List Shape := (subsets (grid w h)).filter anchored

def boxes : List (Nat × Nat) := [(4,4),(1,12),(12,1),(2,6),(6,2)]

def catalogue : List Shape :=
  distinct (boxes.flatMap (fun b => inBox b.1 b.2) ++ connectedShapes 7)

def decoded (m : Nat) : Shape :=
  (grid 4 4).filter fun p => m.testBit (p.1.toNat + 4*p.2.toNat)

def cases18 : List (Nat × Site) :=
  [(0x1176,(-144,-117)), (0x1437,(-143,-117)), (0x1CE8,(-147,-116)),
   (0x1CFB,(-147,-116)), (0x453A,(-145,-116)), (0x639C,(-145,-118)),
   (0x6E3E,(-141,-122)), (0x738C,(-145,-118)), (0x7DEF,(-141,-120)),
   (0x9602,(-141,-124)), (0x9603,(-141,-124)), (0x9606,(-141,-124)),
   (0x96CE,(-141,-124)), (0xA3C8,(-143,-122)), (0xE8C1,(-144,-121)),
   (0xEFFC,(-142,-122)), (0xF273,(-147,-118)), (0x4238,(-146,-117))]

def special : List (Shape × Site) :=
  cases18.map fun e => (decoded e.1,normalize e.2)

def named : List Shape := special.map Prod.fst

def classified (s : Shape) : Bool :=
  nonnegative s && (boundary s).all fun p => special.contains (s,p) || oneRay s tries p

end Langton.Exclusion
