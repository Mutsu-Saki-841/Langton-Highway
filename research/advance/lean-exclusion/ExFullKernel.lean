import ExBoxKernel
import ExFastKernel

/-! Root for the native plugin used in the all-mask finite checks. -/

namespace Langton.Exclusion

def connectedStats (s : List Shape) : Nat × Nat :=
  s.foldl (fun (near,far) t => (near+(direct t).length,far+(boundary t).length)) (0,0)

end Langton.Exclusion
