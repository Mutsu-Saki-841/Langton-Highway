import CornerTable

namespace Langton.Exclusion.Radius.Joint.Corner

theorem cards_ok : deck.toList.all Card.valid = true := by native_decide

theorem limits_ok : deck.toList.all Card.limit = true := by native_decide

theorem white_ok : blank deck hints = true := by native_decide

theorem shadow_ok : shadow deck hints = true := by native_decide

theorem samples_ok :
    (deck.toList.any fun w => decide (w.code=0xB2F3 ∧ w.pos=(-92,-75) ∧
       w.fee=8605 ∧ w.a=34715)) = true ∧
    (deck.toList.any fun w => decide (w.code=0x0CA3 ∧ w.pos=(20,-5) ∧
       w.fee=8630)) = true := by native_decide

end Langton.Exclusion.Radius.Joint.Corner
