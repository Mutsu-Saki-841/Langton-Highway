import MainRadiusPlus
import JointData
import JointRates
import ExCostExamples
import RadiusCeiling
import RadiusMultiplicity

/-! Closed joint law, including the upper equality and the uniform
    rational slopes. The last two campaigns for the detailed lower
    equalities and the sharpened time estimate are separate. -/

namespace Langton.Exclusion.Radius.Joint

theorem scope : Scope := ⟨Plus.extended,RadiusCeiling_ok,RadiusMultiplicity_ok⟩

theorem tests : Tests :=
  ⟨scope,Plus.limits,Plus.families_ok,Cost.hot_ok,cheap_ok,witnesses_ok,shortProfiles_ok⟩

theorem optima (B R : Nat) {r : Nat} (lo : 5 ≤ r) : ∃ v, Optimum B R r v :=
  opt_exists evidence cheap_ok B R lo

theorem bounds {B R r v} (lo : 5 ≤ r) (win : Optimum B R r v) :
    centre B R r ≤ 1260*v + lowerError ∧ 1260*v ≤ upperError + centre B R r ∧
      (1260*v = upperError + centre B R r ↔ Top B R r) :=
  ⟨tests.lower lo win,tests.upper lo win⟩

theorem upper_winner {B R r v s p} (high : Top B R r)
    (win : Optimum B R r v) (pt : Point B R r s p v) :
    s = decoded 0xB2F3 ∧ p = (-92,-75) :=
  tests.unique high win pt

theorem sharp_upper {B : Nat} (high : 8605 ≤ B) :
    ∃ v, Optimum B 92 100 v ∧ 1260*v = upperError + centre B 92 100 := by
  obtain ⟨v,win⟩ := optima B 92 (r:=100) (by decide)
  exact ⟨v,win,(tests.upper (by decide) win).2.mpr ⟨high,rfl,by decide,by decide⟩⟩

theorem time_optima (B R : Nat) : ∃ e, TimeBest B R e := tests.times B R

theorem settled {B R r s p v} (large : settle R ≤ r) :
    Point B R r s p v ↔ timed B R s p v :=
  tests.stabilizes large

theorem settled_max {B R r v} (large : settle R ≤ r) :
    Optimum B R r v ↔ TimeBest B R v :=
  tests.stable_opt large

theorem rate_optimal (B a d : Nat) : Uniform B a d ↔ d*slots B ≤ a :=
  tests.optimal B a d

theorem growing (B : Nat) : Unbounded B ↔ 199 ≤ B := tests.unbounded B

theorem realized (i : Fin 6) (k : Nat) :
    Placement (147+2*k) (decoded (mask i)) (later (anchor i) k) ∧
    Count 5 (crowd i k) (cost i) ∧
    (∃ e, Onset (crowd i k) e ∧ (i.val+1)*(104*k) ≤ e) :=
  tests.physical i k

end Langton.Exclusion.Radius.Joint
