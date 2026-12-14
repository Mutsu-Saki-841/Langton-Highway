import JointCurves

/-! Exact accounting on both ordinary witnesses. For 597F, the
    singleton run (label 4) disappears precisely at width 105. -/

namespace Langton.Exclusion.Radius.Joint.Curves
open Motif

def Y (k r : Nat) := 149078 + min r (104*k+1888) + min r (104*k+3079)
  + min r (104*k+3793) + min r (104*k+4950) + min r (104*k+4952) + min r (104*k+6416)

theorem finite_table (i : Bool) (k d : Nat) :
    leftOver (ids i) (values i k) d =
      if i then (104*k+6312-d)+(104*k+4846-d)+(104*k+4848-d)+(1-d)
        +(104*k+3689-d)+(104*k+1784-d)+(104*k+2975-d)
      else (104*k+6373-d)+(104*k+5356-d)+(104*k+6793-d)+(104*k+6001-d)+(104*k+4757-d) := by
  cases i
  · rw [show ids false = [1,2,3,4,5] by decide +kernel]
    simp [leftOver,values,mass,increment,Nat.mul_comm,Nat.add_comm,Nat.add_left_comm,Nat.add_assoc]
  · rw [show ids true = [1,2,3,4,5,6,7] by decide +kernel]
    simp [leftOver,values,mass,increment,Nat.mul_comm,Nat.add_comm,Nat.add_left_comm,Nat.add_assoc]

theorem formula (ok : Certified) (i : Bool) (k : Nat) {r v : Nat} (lo : 104 ≤ r)
    (actual : Count r (crowd (idx i) k) v) :
    v + leftOver (ids i) (values i k) (r-104) = clock (idx i) + k*steps i := by
  have profile := measure ok i k
  have standard := tails ok i k
  have few : (ids i).Nodup := by cases i <;> decide +kernel
  have last : terminalTag i ∉ ids i := by cases i <;> decide +kernel
  have whole : lost i + extra i + leftOver (ids i) (values i k) 0 = time i k := by
    rw [finite_table,time,stopTime]
    cases i
    · rw [show clock (idx false) = 88399 by decide]
      simp only [lost,steps,extra,Bool.false_eq_true,if_false]; omega
    · rw [show clock (idx true) = 174156 by decide]
      simp only [lost,steps,extra,if_true]; omega
  rw [←profile.bad,←profile.final] at whole
  have z := exact_runs (s:=crowd (idx i) k) rfl standard profile.last few last
    profile.classes whole (r-104)
  rw [show 104+(r-104)=r by omega,←actual.eq standard,profile.final,time,stopTime] at z
  omega

theorem five (ok : Certified) (k : Nat) {r v : Nat} (room : 104*k + 6897 ≤ r)
    (actual : Count r (crowd 4 k) v) :
    v = 88399+520*k := by
  have z := formula ok false k (r:=r) (v:=v) (by omega) actual
  rw [finite_table,if_neg (by decide : ¬false = true),show clock (idx false) = 88399 by decide,
    show steps false=520 by decide] at z
  omega

set_option maxHeartbeats 2500000 in
theorem six (ok : Certified) (k : Nat) {r v : Nat} (room : 105 ≤ r)
    (actual : Count r (crowd 5 k) v) : v = Y k r := by
  have z := formula ok true k (r:=r) (v:=v) (by omega) actual
  rw [finite_table,if_pos rfl,show clock (idx true)=174156 by decide,
    show steps true=624 by decide] at z
  have cut (b : Nat) (hi : 104 ≤ b) :
      (104*k+(b-104)-(r-104)) + min r (104*k+b) = 104*k+b := by omega
  have a := cut 1888 (by decide)
  have b := cut 3079 (by decide)
  have c := cut 3793 (by decide)
  have d := cut 4950 (by decide)
  have e := cut 4952 (by decide)
  have f := cut 6416 (by decide)
  unfold Y; omega

end Langton.Exclusion.Radius.Joint.Curves
