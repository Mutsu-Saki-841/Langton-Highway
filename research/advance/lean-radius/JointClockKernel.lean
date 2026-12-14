import RadiusRayKernel

/-! A separate small-radius pass for the eventual time estimate.
    The two blank-prefix tests also certify when a low budget can
    no longer be relevant. -/

namespace Langton.Exclusion.Radius.Joint.Clock

def central (r : Nat) (j : Job) := decide
  (- (r:Int)+3 < j.x ∧ j.x < (r:Int) ∧ - (r:Int)+3 < j.y ∧ j.y < (r:Int))

def probe (r limit : Nat) : Nat → Nat → Nat → Job → Bool
  | 0, _, f, _ => decide (limit ≤ f)
  | k+1, n, f, j =>
    let w := Exclusion.tick 512 j
    central r j && Exclusion.permitted 512 j &&
      probe r limit k (n+1) (f + if 9 ≤ n then Cost.f5 w.hist else 0) w

def disks := probe 29 182 8913 0 0 start && probe 33 199 9986 0 0 start

def principal (s : Shape) (p : Site) :=
  s == decoded 0x0CA3 && p == ((20,-5) : Site)

def guard (p : Site) (e f : Nat) :=
  decide (1260*e < 1260*293743 + 6912*min (20*f) (63*radius p))

def batch (s : Shape) : List Site → Nat → ByteArray → Bool
  | [], _, _ => true
  | p::rest, j, a =>
    match tryBoard (translates s p) j.toUInt8 a with
    | none => false
    | some z =>
      (principal s p || guard p z.1 z.2.1.toNat) &&
       (if j = 255 then batch s rest 1 blankBytes else batch s rest (j+1) z.2.2.2)

def inner (s : Shape) := (direct s).filter (fun p => decide (radius p < 29))
def near (s : Shape) : Bool := batch s (inner s) 1 blankBytes

end Langton.Exclusion.Radius.Joint.Clock
