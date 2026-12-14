import MainRadiusPlus
import ExtraRow
import ExtraData
import RadiusExtraDirect
import RadiusExtraFront

/-! The five sharp switches hold on the union of the three domains.
    The price menu below those switches is intentionally left open. -/

namespace Langton.Exclusion.Radius.Extension

theorem row_count :
    Onset (seed row) 1647 ∧ Count 5 (seed row) 8 ∧
    ∀ r, 6 ≤ r → r ≤ 10 → Count r (seed row) (bill r) ∧
      Menu.best r 8 = old r ∧ Plus.ceiling r 8 = old r ∧ old r < bill r :=
  row_prices data_ok

theorem beats_square (exact : Bool) {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10) :
    Point exact r 8 (seed row) (bill r) ∧
    Plus.Optimum exact r 8 (old r) ∧ old r < bill r :=
  row_improves Plus.certified data_ok exact lo hi

theorem checked : Coverage :=
  ⟨Plus.certified,RadiusExtraDirect_ok,RadiusExtraFront_ok⟩

theorem every {t : State} (head : t.head = origin) (good : Domain t) :
    (∃ e, Onset t e) ∧ ∀ r, ∃ v, Count r t v :=
  checked.every head good

theorem budget_tail (exact : Bool) {r b : Nat} (lo : 6 ≤ r) (hi : r ≤ 10)
    (late : Plus.changeover exact r ≤ b) :
    Optimum exact r b (Menu.affine r b) ∧
    ∀ t, Chosen exact r b t ↔
      t = boardAt (decoded 0x453A) (425-2*(b:Int),454-2*(b:Int)) :=
  checked.tail exact lo hi late

theorem predecessor (exact : Bool) {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10) :
    let b := Plus.changeover exact r - 1
    ∃ t u, Point exact r b t u ∧ Menu.affine r b < u :=
  checked.predecessor exact lo hi

theorem budget_threshold (exact : Bool) {r : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) (B : Nat) :
    (∀ b ≥ B, Optimum exact r b (Menu.affine r b)) ↔ Plus.changeover exact r ≤ B :=
  checked.threshold exact lo hi B

end Langton.Exclusion.Radius.Extension
