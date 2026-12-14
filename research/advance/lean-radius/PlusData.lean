import PlusExamples

/-! Finite checks for both endpoint constants and the five budgets. -/

namespace Langton.Exclusion.Radius.Plus

theorem blank_ok : single [] (0,0) = true := by native_decide

theorem bins_ok : ∀ i : Fin 5, finiteBins (i.val+6) = true := by native_decide

theorem families_ok : ∀ j : Fin 17, family j = true := by native_decide

theorem crossing_ok : ∀ i : Fin 5, crossing (i.val+6) = true := by native_decide

theorem origin_ok : shapes4.all originCase = true := by native_decide

theorem unit_ok : unitCase = true := by native_decide

theorem rival_ok : rivalTest = true := by native_decide

end Langton.Exclusion.Radius.Plus
