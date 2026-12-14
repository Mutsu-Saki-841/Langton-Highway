import MainKernel
import MainConnected

namespace Langton.Exclusion

theorem verifiedSix : SixChecks := ⟨ExNearSix_ok,no_special_six⟩

theorem simultaneous_connected (m : Nat) : UniformGrowth m ↔ 7 ≤ m :=
  verifiedSix.sharp m

end Langton.Exclusion
