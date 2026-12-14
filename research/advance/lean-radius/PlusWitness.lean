import RadiusWitness
import PlusBudget
import PlusRemainder
import PlusData

/-! Small-subcampaign outputs. In particular, every low-price key
    is a real placement. Proving that a list is exhaustive also needs
    the exclusion data used by MainRadiusPlus. -/

namespace Langton.Exclusion.Radius.Plus

theorem all_proposals {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10) (f : Nat) :
    (∃ a, a ∈ Menu.winners r f) ∧ ∀ a ∈ Menu.winners r f, Realized a r f :=
  proposals short_ok families_ok bins_ok lo hi f

theorem every_cost (f : Nat) :
    ∃ s ∈ shapes4, ∃ p, Count 5 (boardAt s p) f := by
  obtain ⟨⟨a,mem⟩,verify⟩ := all_proposals (r:=6) (by decide) (by decide) f
  obtain ⟨shape,achieves,_⟩ := verify a mem
  exact ⟨_,shape,_,achieves⟩

theorem crossings (exact : Bool) {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10) (B : Nat) :
    (∀ b ≥ B, quote exact r b = Menu.affine r b) ↔ changeover exact r ≤ B :=
  Crossings.sharp crossing_ok exact lo hi B

theorem rival_price {r u : Nat} (lo : 22 ≤ r) (price : Count r target u) :
    20*u ≤ 6003676 + centre 92 r ∧
      (20*u = 6003676 + centre 92 r ↔ IntervalOfEquality r) :=
  (measure rival_ok).bound (target_onset Cost.schedule_ok) lo price

theorem rival_formula {r u : Nat} (hi : 104 ≤ r) (price : Count r target u) :
    u + ((3921-r)+(242-r)+(2240-r)+(951-r)) = 320197 := by
  have time := target_onset Cost.schedule_ok
  rw [price.eq time.1]
  exact (measure rival_ok).full time hi

theorem zero_value :
    UniqueAt 0 (Count 5) 3012 (decoded 0xF44B) (0,0) ∧
      Count 6 (boardAt (decoded 0xF44B) (0,0)) 12230 :=
  zero_win origin_ok

end Langton.Exclusion.Radius.Plus
