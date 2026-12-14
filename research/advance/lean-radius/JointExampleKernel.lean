import JointRayKernel
import RadiusLawKernel

/-! Supplementary first-principles predictions. Only 6 ordinary rays
    are requested as lower witnesses. Each selected serial number names
    a distinct, nonterminal run of good length-104 windows. -/

namespace Langton.Exclusion.Radius.Joint
open Driver Factor

def rate (r : Nat) : Nat :=
  if r ≤ 21 then Law.shortGain r else if r = 22 then 111 else
  if r = 23 then 113 else if r = 24 then 115 else 116

def shortLength (j : Fin 17) :=
  ([6372,6298,6464,6464,6372,6374,6302,6374,6286,6406,6406,6406,6406,
    6303,6297,6302,6478][j.val]?).getD 0

def shortMass (j : Fin 17) (n a : Nat) :=
  if a = 1 then shortLength j + 104*n else 0

def verifyShort (j : Fin 17) : Bool :=
  let cells := Law.shortShape j
  deep 26 cells &&
  (execute longUpdate 1 22 (Law.shortTime j+103) cells).any fun z =>
    joined z && lowEnd 22 z && z.copied.length == 220 &&
    (List.range 100).all (fun i =>
      let r := i+5
      let div := 2^(104-r)
      let f := missFee (2^104) div (Std.HashSet.ofList (legal104.map (· / div)))
      total f z.copied == rate r) &&
    (total (missFee (2^104) 1 (Std.HashSet.ofList (legal104.map (· / 1)))) z.full + shortLength j
      == Law.shortTime j) &&
    (List.range 5).all (fun i =>
      let a := i+1
      total (tagBill a) z.full == shortMass j 0 a &&
      total (tagBill a) z.copied == (if a=1 then 104 else 0))

def roots : List (Nat × Site × Nat × Nat × Int) :=
  [(0x0001,(-137,-119),199,16446,22),
   (0xEF6C,(-147,-117),227,24099,22),
   (0xB14E,(-140,-122),333,36726,22),
   (0xAD17,(-142,-123),522,47118,50),
   (0xD9CE,(-146,-117),1419,88399,34),
   (0x597F,(-140,-123),3823,174156,80)]

def row (i : Fin 6) := (roots[i.val]?).getD (0,(0,0),0,0,0)
def mask (i : Fin 6) := (row i).1
def anchor (i : Fin 6) := (row i).2.1
def cost (i : Fin 6) := (row i).2.2.1
def clock (i : Fin 6) := (row i).2.2.2.1
def cut (i : Fin 6) := (row i).2.2.2.2
def root (i : Fin 6) := translates (decoded (mask i)) (anchor i)
def labels (i : Fin 6) : List Nat :=
  if i.val = 5 then [1,2,3,5,6,7] else (List.range (i.val+1)).map (·+1)

def rootTest (i : Fin 6) : Bool :=
  let s := root i
  let c := cut i
  deep (c+4) s &&
  (tryBoard s 1 blankBytes).any (fun z => z.2.1.toNat == cost i) &&
  bridge (anchor i) (cost i) s &&
  (execute longUpdate 1 c (clock i+104) s).any fun z =>
    joined z && (lowEnd c z || high 1 c z) &&
    (labels i).all (fun a =>
      marked (2^104) z.job.hist != a && decide (104 ≤ total (tagBill a) z.copied))

def cheap := (tryBoard (translates (decoded 0x21EF) (0,0)) 1 blankBytes).any
    (fun z => z.2.1.toNat == 0)

end Langton.Exclusion.Radius.Joint
