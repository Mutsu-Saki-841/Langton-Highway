import CountTests

/-! The increasing families cannot tie a peak score at any of
    the radii at which a peak stationary score could win. -/

namespace Langton.Exclusion.Radius.Joint.Corner.Ties
open Platform

set_option maxHeartbeats 3000000 in
theorem apart_short : ∀ i : Fin 5, ∀ j : Fin 17, let r := i.val+6
    let k := ((peak r).score - basis j r)/rate r
    basis j r + k*rate r ≠ (peak r).score ∨
      (peak r).R₂ < radius (shortAnchor j) + 2*k := by
  decide +kernel

set_option maxHeartbeats 3000000 in
theorem apart_deep : ∀ i : Fin 5, ∀ j : Fin 10, let r := i.val+6
    let k := ((peak r).score - Law.value j.val r)/Law.gain r
    Law.value j.val r + k*Law.gain r ≠ (peak r).score ∨
      (peak r).R₂ < 146 + 2*(j.val + k*10) := by
  decide +kernel

theorem excludes_short {r B R} (lo : 6 ≤ r) (hi : r ≤ 10) (room : R ≤ (peak r).R₂)
    (j : Fin 17) (able : shortAllowed B R j) : (peak r).score ≠ quick B R r j := by
  intro eq
  rw [quick,if_neg (show r≠5 by omega)] at eq
  have t := apart_short ⟨r-6,by omega⟩ j
  dsimp only at t
  rw [Nat.sub_add_cancel lo,eq,Nat.add_sub_cancel_left,Nat.mul_div_cancel _ (signed (by omega))] at t
  have lt := t.resolve_left (by simp)
  unfold shortAllowed at able
  unfold shortLast at lt
  omega

theorem excludes_deep {r B R} (lo : 6 ≤ r) (hi : r ≤ 10) (room : R ≤ (peak r).R₂)
    (j : Fin 10) (able : deepAllowed B R j) : (peak r).score ≠ finalValue B R r j := by
  intro eq
  rw [finalValue,Law.value_step] at eq
  have t := apart_deep ⟨r-6,by omega⟩ j
  dsimp only at t
  rw [Nat.sub_add_cancel lo,eq,Nat.add_sub_cancel_left,
    Nat.mul_div_cancel _ (Law.long_margin (r:=r) (by omega) (by omega)).1] at t
  have lt := t.resolve_left (by simp)
  unfold deepAllowed at able
  unfold deepLast at lt
  omega

theorem dimensions {r} (lo : 6 ≤ r) (hi : r ≤ 10) :
    (peak r).B₁ ≤ (peak r).B₂ ∧ (peak r).R₁ ≤ (peak r).R₂ ∧ 27 < (peak r).count ∧
    (peak r).root.1 ≤ 0 ∧ (peak r).root.2 ≤ 0 ∧
    radius (peak r).root + 2*((peak r).count-1) = (peak r).R₁ ∧
    (peak r).R₂ < (peak r).R₁+2 := by
  rcases (show r=6 ∨ r=7 ∨ r=8 ∨ r=9 ∨ r=10 by omega)
    with rfl|rfl|rfl|rfl|rfl <;> decide +kernel

theorem locate_line {r} (lo : 6 ≤ r) (hi : r ≤ 10) (j : Nat) :
    radius (line r j).2 = radius (peak r).root + 2*j := by
  obtain ⟨_,_,_,x,y,_,_⟩ := dimensions lo hi
  exact anchor_step x y _

theorem include_line {r R} (lo : 6 ≤ r) (hi : r ≤ 10) (room : (peak r).R₁ ≤ R)
    {j : Nat} (small : j < (peak r).count) :
    radius (line r j).2 ≤ R := by
  obtain ⟨_,_,_,_,_,e,_⟩ := dimensions lo hi
  rw [locate_line lo hi]; omega

theorem line_end {r R} (lo : 6 ≤ r) (hi : r ≤ 10) (room : R ≤ (peak r).R₂)
    {j : Nat} (ok : radius (line r j).2 ≤ R) :
    j < (peak r).count ∧ ((peak r).R₁ > R → j < (peak r).count-1) := by
  obtain ⟨_,_,peak,_,_,e,f⟩ := dimensions lo hi
  rw [locate_line lo hi] at ok; omega

end Langton.Exclusion.Radius.Joint.Corner.Ties
