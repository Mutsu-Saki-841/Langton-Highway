import JointExampleKernel

/-! Three small independent suites of witness checks. None of these
    certificates uses either of the two exhaustive coverage sweeps. -/

namespace Langton.Exclusion.Radius.Joint

theorem cheap_ok : cheap = true := by native_decide

theorem witnesses_ok : ∀ i : Fin 6, rootTest i = true := by native_decide

theorem shortProfiles_ok : ∀ j : Fin 17, verifyShort j = true := by native_decide

end Langton.Exclusion.Radius.Joint
