import ExCostKernel

/-! Small independent native checks: blank, the isolated list, eight
    shallow translations of the maximizer, and two obstructions. -/

namespace Langton.Exclusion.Cost

theorem blank_ok : single [] = some (199,4542) := by native_decide

theorem hot_ok : ∀ z ∈ hot, single z.1 = some z.2 := by native_decide

theorem candidates_ok : ∀ i : Fin 8,
    single (winner (280+i.val)) = some (280+i.val,47*(280+i.val)-5463) := by
  native_decide

theorem obstruction_ok : single obstruction = some (279,7701) := by native_decide

theorem critical_ok : primary lastOrdinary = some (8011,157973) := by native_decide

end Langton.Exclusion.Cost
