import ExFullKernel

/-! Counts only. None is used to infer the coverage theorem.
    The second coordinate includes the special half-lines. -/

namespace Langton.Exclusion

theorem sizes_connected :
    (connectedShapes 6).length = 307 ∧ (shapes 6).length = 760 ∧
    connectedStats (connectedShapes 6) = (1054012,8742) ∧
    connectedStats (shapes 6) = (2716587,22844) := by
  native_decide

theorem sizes_square :
    (inBox 4 4).length = 57856 ∧
    connectedStats (inBox 4 4) = (215079866,1832960) := by
  native_decide

theorem sizes_catalogue :
    catalogue.length = 67766 ∧
    connectedStats catalogue = (255403993,2192508) := by
  native_decide

end Langton.Exclusion
