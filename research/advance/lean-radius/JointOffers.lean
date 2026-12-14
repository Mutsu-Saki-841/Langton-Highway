import JointUpper

/-! The short and delay terms have strict slack below the optimal
    lower correction. The estimates here use a common radius 147
    for the six ordinary witnesses, independent of the budget. -/

namespace Langton.Exclusion.Radius.Joint

theorem Tests.short_offer (ok : Tests) {B R r v k} (lo : 5 ≤ r) (win : Optimum B R r v)
    (budget : 285+k ≤ B) (room : 145+2*k ≤ R) :
    k*rate r + min r (104*k) ≤ v + 104 := by
  obtain ⟨z,basis⟩ := ok.families.records 4
  have step := basis.trend 6 (by decide) (by decide)
  rw [if_pos (by decide : (4:Fin 17).val = 4)] at step
  have five := basis.five ok.scope.area.base.short k
  rw [step.1] at five
  have hit : Placement R (decoded 0x453A) (Menu.favoured (285+k)).2 := by
    refine ⟨decoded_ok (by decide),?_⟩
    rw [←Plus.favoured_anchor,show (Law.shortCode 4).2 = (-145,-116) by decide,
      anchor_step (by decide) (by decide)]
    exact room
  obtain ⟨u,price⟩ := (ok.scope.area.base.every hit.1 _).2 r
  have same := Plus.favoured_seed k
  have bill := price
  rw [same] at bill
  have bound := win.2 _ _ u ⟨hit,⟨285+k,budget,by rwa [same]⟩,price⟩
  have profile := ((profile ok.profiles 4 k).bounds lo bill).1
  omega

theorem Tests.short_lower (ok : Tests) {B R r v} (lo : 5 ≤ r) (win : Optimum B R r v) :
    short B R r < 1260*v + lowerError := by
  by_cases low : x B R < 570
  · have := short_cap B R r
    unfold lowerError
    omega
  let k := x B R/2-285
  have price := ok.short_offer (k:=k) lo win
    (by unfold k x; unfold x at low; omega) (by unfold k x; unfold x at low; omega)
  have room : x B R ≤ 2*k+571 := by unfold k; omega
  have cap := Nat.mul_le_mul_left (rate r) room
  rw [Nat.mul_add,Nat.mul_left_comm,Nat.mul_comm (rate r) k] at cap
  have limit := rate_le r
  unfold short lowerError
  omega

theorem Tests.ordinary_offer (ok : Tests) {B R r v} (win : Optimum B R r v)
    (i : Fin 6) (budget : cost i ≤ B) (room : 147 ≤ R) :
    (i.val+1) * min (r-104) (104*((R-147)/2)) ≤ v := by
  let k := (R-147)/2
  have placed := places i k
  have hit : Placement R (decoded (mask i)) (later (anchor i) k) :=
    ⟨placed.1,Nat.le_trans placed.2 (by unfold k; omega)⟩
  have h := crowd_sound ok.roots i k
  obtain ⟨u,actual⟩ := (ok.scope.area.base.every hit.1 (later (anchor i) k)).2 r
  exact Nat.le_trans (h.2 r u actual) (win.2 _ _ u ⟨hit,⟨_,budget,h.1⟩,actual⟩)

theorem choose_slot (B : Nat) (h : 0 < slots B) :
    ∃ i : Fin 6, cost i ≤ B ∧ slots B = i.val + 1 := by
  have low : ¬ B < 199 := fun t => Nat.ne_of_gt h ((slots_zero B).mpr t)
  unfold slots
  split
  · contradiction
  · split
    · exact ⟨0,show 199 ≤ B by omega,rfl⟩
    · split
      · exact ⟨1,show 227 ≤ B by omega,rfl⟩
      · split
        · exact ⟨2,show 333 ≤ B by omega,rfl⟩
        · split
          · exact ⟨3,show 522 ≤ B by omega,rfl⟩
          · split
            · exact ⟨4,show 1419 ≤ B by omega,rfl⟩
            · exact ⟨5,show 3823 ≤ B by omega,rfl⟩

theorem Tests.delay_lower (ok : Tests) {B R r v} (win : Optimum B R r v) :
    delay B R r < 1260*v + lowerError := by
  have upper := slots_le B
  unfold delay lowerError
  by_cases tiny : R < 147
  · have small := Nat.mul_le_mul upper (show min r (52*R) ≤ 52*146 by omega)
    omega
  by_cases zero : slots B = 0
  · rw [zero,Nat.zero_mul]; omega
  obtain ⟨i,cost,eq⟩ := choose_slot B (by omega)
  have score := ok.ordinary_offer win i cost (by omega)
  rw [←eq] at score
  have loss := Nat.mul_le_mul_left (slots B) (show min r (52*R) ≤
      min (r-104) (104*((R-147)/2)) + 7800 by omega)
  rw [Nat.mul_add] at loss
  omega

theorem Tests.medium (ok : Tests) {B R r v} (win : Optimum B R r v) (lo : 5 ≤ r)
    (cost : y B R ≤ 50620) :
    long B R r < 1260*v + lowerError := by
  by_cases tiny : y B R ≤ 10420
  · have small := long_cap B R lo
    unfold lowerError; omega
  have budget : 522 ≤ B := by unfold y at tiny; omega
  have room : 147 ≤ R := by unfold y at tiny; omega
  have pay := ok.ordinary_offer win 3 budget room
  change 4 * _ ≤ v at pay
  have width : y B R ≤ 63*R := Nat.min_le_right _ _
  have fee := Nat.mul_le_mul_right (y B R) (growth_le lo)
  unfold long lowerError
  omega

end Langton.Exclusion.Radius.Joint
