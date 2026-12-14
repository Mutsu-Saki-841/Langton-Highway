import ExBoxKernel

/-! The small connected-domain checks can be replayed separately from
    the larger catalogue of arbitrary disconnected shapes. -/

namespace Langton.Exclusion

theorem no_special_six : (connectedShapes 6).all checkRay = true := by native_decide

theorem classified_seven : (shapes 6).all classified = true := by native_decide

theorem only1176 : ((connectedShapes 7).filter named.contains) = [decoded 0x1176] := by
  native_decide

theorem size_data :
    (List.range 7).map (fun i => (shapes i).length) = [1,2,6,19,63,216,760] ∧
    (connectedShapes 6).length = 307 ∧ (connectedShapes 7).length = 1067 ∧
    catalogue.length = 67766 ∧ (inBox 4 4).length = 57856 ∧
    named.length = 18 ∧ named.Nodup ∧
    special.all (fun e => catalogue.contains e.1 && (boundary e.1).contains e.2) = true := by
  native_decide

end Langton.Exclusion
