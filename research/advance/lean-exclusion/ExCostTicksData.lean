import ExCostTicks

/-! Short timing checks distinct from the two exhaustive counters. -/

namespace Langton.Exclusion.Cost

theorem schedule_ok : ∀ z ∈ schedule, onsetTest z.1.1 z.2.1 z.2.2 = true := by
  native_decide

theorem shallow_ok : ∀ i : Fin 8,
    onsetTest (winner (280+i.val)) (220*(280+i.val)-37653) 99 = true := by
  native_decide

theorem failure_time_ok : onsetTest obstruction 16148 103 = true := by native_decide

theorem jump_ok : lastTest = true := by native_decide

theorem early_ok : ∀ i : Fin 8,
    onsetTest (early i.val) (300854+312*i.val) 0 = true ∧
    single (early i.val) = some (8011,157967) := by native_decide

end Langton.Exclusion.Cost
