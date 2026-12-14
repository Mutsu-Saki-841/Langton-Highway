import NineScoreSym
import NineScoreDataA
import NineScoreDataB
import NineScoreDataC
import NineScoreDataD

namespace Langton.Nine
open Elim
set_option maxRecDepth 50000
set_option maxHeartbeats 100000000

theorem localCertificate : LocalCertificate := by
  intro x y z B good fit
  cases x <;> cases y <;> cases z <;> simp only [ok,Bool.false_eq_true] at good
  · exact edgeAAB B fit
  · exact edgeABA B fit
  · exact edgeABB B fit
  · exact edgeABC B fit
  · exact edgeBAA B fit
  · exact edgeBAB B fit
  · exact edgeBBA B fit
  · exact edgeBBB B fit
  · exact edgeBBC B fit
  · exact edgeBBD B fit
  · exact edgeBCA B fit
  · exact edgeBCB B fit
  · exact edgeBCC B fit
  · exact edgeBCD B fit
  · exact edgeBDB B fit
  · exact edgeCAA B fit
  · exact edgeCAB B fit
  · exact edgeCBA B fit
  · exact edgeCBB B fit
  · exact edgeCBC B fit
  · exact edgeCBD B fit
  · exact edgeCCA B fit
  · exact edgeCCB B fit
  · exact edgeCCC B fit
  · exact edgeCCD B fit
  · exact edgeCDB B fit
  · exact edgeCDC B fit
  · exact edgeDBA B fit
  · exact edgeDBB B fit
  · exact edgeDBC B fit
  · exact edgeDCA B fit
  · exact edgeDCB B fit
  · exact edgeDCC B fit

#print axioms localCertificate
end Langton.Nine
