import CornerSharp
import CornerMinimum
import CornerChecks
import MainJointPlateau
import RadiusCards
import RadiusPort

/-! The exact masks in the 4×4 normalization, all budgets and radii.
    The equalities for the rectangle rule concern all larger queries
    simultaneously, including unbounded widths. -/

namespace Langton.Exclusion.Radius.Joint.Corner

theorem complete : Complete deck hints :=
  ⟨⟨⟨cards_ok,limits_ok,white_ok,RadiusCards_ok,RadiusPort_ok⟩,
    shortProfiles_ok,Platform.prices,Platform.checked.base.long⟩,
    Platform.checked,samples_ok⟩

theorem optima (B R : Nat) {r} (lo : 5 ≤ r) :
    ∃ v, Optimum B R r v :=
  opt_exists evidence cheap_ok B R lo

theorem values {B R r v} (lo : 5 ≤ r) (hi : r ≤ 10) :
    Optimum B R r v ↔ Platform.Best (menu deck B R r) v :=
  complete.values lo hi

theorem winners {B R r v} (lo : 6 ≤ r) (hi : r ≤ 10)
    (best : Optimum B R r v) (s : Shape) (p : Site) :
    Point B R r s p v ↔ Named deck B R r s p v :=
  complete.winners lo hi best s p

theorem saved : Saved deck hints := ⟨complete.toFacts,shadow_ok⟩

theorem compressed {r L} (lo : 5 ≤ r) (hi : r ≤ 10) (large : shadowRadius r ≤ L) :
    Simple r L (extraScore deck r) :=
  saved.simple lo hi large

theorem minimal {r L} (lo : 5 ≤ r) (hi : r ≤ 10) :
    (∃ score, Simple r L score) ↔ shadowRadius r ≤ L :=
  saved.threshold lo hi

theorem boundary_prices {r} (lo : 5 ≤ r) (hi : r ≤ 10) :
    Optimum (testBudget r) (shadowRadius r) r (testValue r) ∧
    ¬Optimum (testBudget r) (shadowRadius r-1) r (testValue r) :=
  saved.jump lo hi

theorem endpoint_values {B R r v} (zone : Accurate B R r) :
    Optimum B R r v ↔ Platform.Best (Platform.scores B R r) v :=
  complete.accurate zone

theorem endpoint_winners {B R r v} (zone : Recovered B R r)
    (best : Optimum B R r v) (s : Shape) (p : Site) :
    Point B R r s p v ↔ Platform.Listed B R r s p v ∨ Extra B R r s p v :=
  complete.recovered zone best s p

theorem tie {B R} (cheap : 8605 ≤ B) (last : B ≤ 8716)
    (low : 8885 ≤ R) (high : R ≤ 8886) :
    Optimum B R 6 34715 ∧ Point B R 6 (decoded 0xB2F3) (-92,-75) 34715 ∧
    ¬Recovers B R 6 :=
  complete.boundary cheap last low high

theorem value_rectangles (b a : Nat) :
    (Uniform Captures 6 b a ↔ Values6 b a) ∧
    (Uniform Captures 5 b a ↔ Values5 b a) :=
  ⟨complete.six_values b a,complete.five_values b a⟩

theorem all_rectangles (b a : Nat) :
    (Uniform Recovers 6 b a ↔ All6 b a) ∧
    (Uniform Recovers 5 b a ↔ All5 b a) :=
  ⟨complete.six_all b a,complete.five_all b a⟩

end Langton.Exclusion.Radius.Joint.Corner
