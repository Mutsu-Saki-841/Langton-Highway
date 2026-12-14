import RadiusLawKernel

/-! Independent finite checks for the positive families, unused
    placements, and the two short-window witnesses. -/

namespace Langton.Exclusion.Radius

theorem blank_ok : single [] = true := by native_decide

theorem rival_ok : ∀ i : Fin 6, Law.checkRival (i.val+5) = true := by native_decide

theorem short_ok : ∀ j : Fin 17, Law.shortTest j = true := by native_decide

theorem seventh_ok : Law.longTest 7 = true := by native_decide

theorem long_ok : ∀ j : Fin 10, Law.longTest (Law.baseIndex j) = true := by native_decide

end Langton.Exclusion.Radius
