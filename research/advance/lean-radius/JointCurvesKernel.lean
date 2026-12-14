import JointExampleKernel

/-! Full ordinary price curves for two endpoints. One replay checks
    the first chosen phase-zero tail. Another measures the good runs
    through that point. These checks do not use the frontier sweep. -/

namespace Langton.Exclusion.Radius.Joint.Curves
open Driver Factor

def idx (i : Bool) : Fin 6 := if i then 5 else 4
def extra (i : Bool) := if i then 1 else 5
def stopTime (i : Bool) := clock (idx i) + extra i
def steps (i : Bool) := if i then 624 else 520
def terminalTag (i : Bool) := if i then 8 else 6
def ids (i : Bool) := (List.range (terminalTag i-1)).map (·+1)
def mass (i : Bool) (a : Nat) : Nat :=
  (((if i then [6312,4846,4848,1,3689,1784,2975] else [6373,5356,6793,6001,4757])[a-1]?).getD 0)
def increment (i : Bool) (a : Nat) := if i && a == 4 then 0 else 104
def lost (i : Bool) := if i then 149701 else 59119
def values (i : Bool) (k a : Nat) := mass i a + k * increment i a

def endTest (i : Bool) : Bool :=
  let c := cut (idx i)
  (execute longUpdate 1 c (stopTime i) (root (idx i))).any fun w =>
    joined w && (onLeft c w.job || onRight c w.job) &&
    w.copied.length == steps i && ready w.job.a w.job.x w.job.y w.job.dir

def billTest (i : Bool) : Bool :=
  let c := cut (idx i)
  let f := missFee (2^104) 1 (Std.HashSet.ofList (legal104.map (· / 1)))
  (execute longUpdate 1 c (stopTime i+103) (root (idx i))).any fun w =>
    joined w && (lowEnd c w || high 1 c w) && w.copied.length == steps i &&
    Factor.active (2^104) test104 w.job.hist && Factor.marked (2^104) w.job.hist == terminalTag i &&
    total f w.full == lost i && total f w.copied == 0 &&
    total (tagBill (terminalTag i)) w.full == extra i &&
    total (tagBill (terminalTag i)) w.copied == 0 &&
    (ids i).all (fun a =>
      total (tagBill a) w.full == mass i a && total (tagBill a) w.copied == increment i a)

end Langton.Exclusion.Radius.Joint.Curves
