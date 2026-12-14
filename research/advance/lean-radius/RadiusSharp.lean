import RadiusThresholds
import ExCostTiming

/-! Strictly earlier failures. The 863 example uses the independent
    onset certificate from the exact five-defect calculation. -/

namespace Langton.Exclusion.Radius
open Law

theorem at_863 (test : Cost.lastTest) :
    Placement 863 (decoded 0x8FB5) (-863,-840) ∧
    Onset (boardAt (decoded 0x8FB5) (-863,-840)) 415670 ∧
    Onset (boardAt champion (position (index 863))) 415596 := by
  exact ⟨⟨decoded_ok (by decide),by decide⟩,Cost.last_first test 360,champion_first 34⟩

theorem Evidence.time_threshold (ok : Evidence) (test : Cost.lastTest) (B : Nat) :
    (∀ R, B ≤ R → Maximum R Onset (topTime (index R))) ↔ 864 ≤ B := by
  constructor
  · intro all
    apply Nat.lt_of_not_ge
    intro below
    have w := at_863 test
    have order := (all 863 below).2 _ _ w.1 _ w.2.1
    exact (by decide : ¬415670 ≤ topTime (index 863)) order
  · intro high R le
    exact (ok.onset R (by omega)).maximum onset_unique

theorem switches :
    [5,6,7,8,9,10].map threshold = [1644,1664,1544,1584,1584,1564] := by decide

theorem Evidence.count_threshold (ok : Evidence) (test : Rivals) {r : Nat}
    (lo : 5 ≤ r) (hi : r ≤ 10) (B : Nat) :
    (∀ R, B ≤ R → Maximum R (Count r) (top (index R) r)) ↔ threshold r ≤ B := by
  have initial : 1544 ≤ threshold r := by
    have table : ∀ i : Fin 6, 1544 ≤ threshold (i.val+5) := by decide
    have t := table ⟨r-5,by omega⟩
    dsimp only at t
    rwa [Nat.sub_add_cancel lo] at t
  constructor
  · intro all
    apply Nat.le_of_not_gt
    intro before
    let u := threshold r - 1
    have high : 864 ≤ u := by unfold u; omega
    have w := all u (by unfold u; omega)
    have choice : Maximizer u (Count r) champion (position (index u)) :=
      ⟨winner_mem u (by omega),_,w,ok.long.champion_count _ _⟩
    have := (ok.short_iff test high lo hi).mp choice
    unfold u at *
    omega
  · intro after R le
    exact (ok.short_unique (R:=R) (by omega) lo hi (by omega)).maximum (count_unique _)

end Langton.Exclusion.Radius
