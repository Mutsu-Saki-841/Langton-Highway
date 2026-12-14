import RadiusSharp
import RadiusData
import ExCostTicksData

/-! Positive results available before either exhaustive radius batch. -/

namespace Langton.Exclusion.Radius
open Law

theorem rivals : Rivals := rival_ok

theorem logged : LongChecked := ⟨seventh_ok,long_ok⟩

theorem deep_formula (n r : Nat) : Count r (Deep.seed n) (price n r) := by
  rw [←price_exact logged]
  exact count_at (Deep.exact_all _).1 _

theorem top_formula (q r : Nat) :
    Count r (boardAt champion (position q)) (top q r) :=
  logged.champion_count q r

theorem top_saturates (q r : Nat) :
    top q r = topTime q ↔ 1040*q+7502 ≤ r :=
  saturation logged q r

theorem beats_at_863 :
    Placement 863 (decoded 0x8FB5) (-863,-840) ∧
    Onset (boardAt (decoded 0x8FB5) (-863,-840)) 415670 ∧
    Onset (boardAt champion (position (index 863))) 415596 :=
  at_863 Cost.jump_ok

theorem beats_at_1644 :
    Placement 1644 (decoded 0xB2F3) (-92,-75) ∧
    Count 6 (boardAt (decoded 0xB2F3) (-92,-75)) 34715 ∧
    Placement 1644 champion (-1644,-1615) ∧
    Count 6 (boardAt champion (-1644,-1615)) 34714 :=
  ⟨rival_member (by decide) 6,rivals.reaches (r:=6) (by decide) (by decide),
    winner_mem 1644 (by decide),top_formula 74 6⟩

end Langton.Exclusion.Radius
