import ExCostKernel

/-! Timings for the six isolated boards, the eight shallow maximizers,
    and the translated obstruction at charge 8011. -/

namespace Langton.Exclusion.Cost

def clockBit (i : Nat) : Nat := (legal21[i%104]?.getD 0) / 1048576

def initialGap (c : Int) (j : Job) :=
  if decide (level (j.x,j.y) < c+4) && !(decide (level (j.x,j.y) < c)) then 1 else 0

def travel (c : Int) : Nat → Job → Nat → Option (Job × Nat)
  | 0, j, h => some (j,h)
  | k+1, j, h =>
    if permitted c j then
      let amount := h + initialGap c j
      travel c k (tick c j) amount
    else none

def trip (s : Shape) (c : Int) (n : Nat) : Option (Job × Nat) :=
  if fits s then travel c n (lay s start) 0 else none

def digit (j : Job) : Nat := if lookup j.a j.x j.y then 1 else 0

def suffix : Nat → Nat → Job → Bool
  | 0, p, j => p == 104 && ready j.a j.x j.y j.dir
  | i+1, p, j =>
    permitted 2048 j && digit j == clockBit p && suffix i (p+1) (tick 2048 j)

def onsetTest (s : Shape) (e p : Nat) : Bool :=
  match trip s 2048 (e-1) with
  | none => false
  | some (j,_) =>
    decide (0 < e) && permitted 2048 j && !(digit j == clockBit (p+103)) &&
      suffix (104-p) p (tick 2048 j)

def schedule : List ((Shape × Nat × Nat) × Nat × Nat) :=
  hot.zip [(300655,24),(304348,103),(287142,24),(320197,99),(296191,103),(292744,98)]

def early (i : Nat) := translates (decoded 0x8FB5) (later (-127,-104) i)

def jumpTest (s : Shape) (n : Nat) : Bool :=
  match trip s 22 n with
  | none => false
  | some (j,d) =>
    d == 312 && j.hist % 2 == 1 && j.lowLog == j.highLog &&
      onRight 22 j && ready j.a j.x j.y j.dir

def lastTest := jumpTest lastOrdinary 303350

end Langton.Exclusion.Cost
