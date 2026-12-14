import JointCurvesKernel

/-! Only the two endpoint witnesses, never an exhaustive assertion. -/

namespace Langton.Exclusion.Radius.Joint.Curves

theorem tails_ok : ∀ i, endTest i = true := by native_decide

theorem fees_ok : ∀ i, billTest i = true := by native_decide

end Langton.Exclusion.Radius.Joint.Curves
