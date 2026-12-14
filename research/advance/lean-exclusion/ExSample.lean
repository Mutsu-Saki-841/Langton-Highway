import ExFullKernel

/-! Fast- and slow-tape smoke tests. The two replays cover exactly the
    same placements. The sample covers an ordinary point, an ordinary
    dense mask, one short witness and the deep witness. -/

namespace Langton.Exclusion

def sampleShapes : List Shape :=
  [decoded 1,decoded 0xFFFF,decoded 0x1176,decoded 0x4238]

theorem sample_ok :
    sampleShapes.all (fun s => classified s && checkNear s && Fast.checked s &&
      decide (255 < (direct s).length)) = true := by
  native_decide

end Langton.Exclusion
