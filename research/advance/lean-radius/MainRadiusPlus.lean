import MainRadius
import PlusWitness
import RadiusFast
import RadiusLimits

/-! Closed uniform estimates and closed budget theorems. The radius
    parameter appears only in the estimates. Budgets range over all
    integer anchors in the plane. -/

namespace Langton.Exclusion.Radius.Plus

theorem extended : Extended := ⟨evidence,blank_ok,RadiusFast_ok,RadiusLimits_ok⟩

theorem certified : Certified := ⟨extended,families_ok,bins_ok,crossing_ok⟩

theorem limits : Bounds :=
  ⟨extended,rivals,unit_ok,origin_ok,Cost.schedule_ok,rival_ok⟩

theorem maximum (R r : Nat) (lo : 5 ≤ r) : ∃ v, Maximum R (Count r) v :=
  maximum_exists evidence lo

theorem remainder {R r v : Nat} (lo : 5 ≤ r) (win : Maximum R (Count r) v) :
    60240 + centre R r ≤ 20*v ∧ 20*v ≤ 6003676 + centre R r ∧
    (60240 + centre R r = 20*v ↔ R=0 ∧ r=5) ∧
    (20*v = 6003676 + centre R r ↔ Top R r) :=
  limits.all lo win

theorem remainder_positive {R r v : Nat} (pos : 1 ≤ R)
    (lo : 5 ≤ r) (win : Maximum R (Count r) v) :
    67911 + centre R r ≤ 20*v ∧ 20*v ≤ 6003676 + centre R r ∧
    (67911 + centre R r = 20*v ↔ Bottom R r) ∧
    (20*v = 6003676 + centre R r ↔ Top R r) :=
  limits.positive pos lo win

theorem remainder_sharp :
    (∃ v, Maximum 0 (Count 5) v ∧ 60240 + centre 0 5 = 20*v) ∧
    (∃ v, Maximum 1663 (Count 5) v ∧ 67911 + centre 1663 5 = 20*v) ∧
    (∃ v, Maximum 92 (Count 100) v ∧ 20*v = 6003676 + centre 92 100) :=
  limits.sharp

theorem upper_unique {R r v : Nat} (high : Top R r) (win : Maximum R (Count r) v) :
    UniqueAt R (Count r) v (decoded 0xB2F3) (-92,-75) :=
  limits.top_unique high win

theorem budget (exact : Bool) {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10) (b : Nat) :
    Optimum exact r b (quote exact r b) :=
  certified.best exact lo hi b

theorem budget_winners (exact : Bool) {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10)
    (b : Nat) (s : Shape) (p : Site) :
    Chosen exact r b s p ↔
      ∃ f, Funds exact b f ∧ Menu.best r f = quote exact r b ∧ Matches s p r f :=
  certified.all_winners exact lo hi b s p

theorem budget_tail (exact : Bool) {r b : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) (late : changeover exact r ≤ b) :
    Optimum exact r b (Menu.affine r b) ∧
    ∀ s p, Chosen exact r b s p ↔
      s = decoded 0x453A ∧ p = (425-2*(b:Int),454-2*(b:Int)) :=
  certified.affine_law exact lo hi late

theorem budget_threshold (exact : Bool) {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10) (B : Nat) :
    (∀ b ≥ B, Optimum exact r b (Menu.affine r b)) ↔ changeover exact r ≤ B :=
  certified.threshold exact lo hi B

theorem transitions :
    [6,7,8,9,10].map (changeover true) = [285,280,299,280,280] ∧
    [6,7,8,9,10].map (changeover false) = [285,282,300,284,281] := by
  decide

end Langton.Exclusion.Radius.Plus
