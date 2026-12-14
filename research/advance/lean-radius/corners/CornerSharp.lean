import CornerBoundary

/-! Necessary and sufficient lower rectangles for the prescribed rule.
    This distinguishes maximal values from the entire inverse image. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Platform

def Values6 (b a : Nat) :=
  (3823 ≤ b ∧ 8885 ≤ a) ∨ (8717 ≤ b ∧ 1664 ≤ a)

def All6 (b a : Nat) :=
  (3823 ≤ b ∧ 8887 ≤ a) ∨ (8717 ≤ b ∧ 1664 ≤ a)

def Values5 (b a : Nat) :=
  (3823 ≤ b ∧ 15449 ≤ a) ∨ (8631 ≤ b ∧ 8885 ≤ a) ∨ (8717 ≤ b ∧ 1664 ≤ a)

def All5 (b a : Nat) :=
  (8631 ≤ b ∧ 8887 ≤ a) ∨ (8717 ≤ b ∧ 1664 ≤ a)

theorem Complete.six_values {d h} (cert : Complete d h) (b a : Nat) :
    Uniform Captures 6 b a ↔ Values6 b a := by
  constructor
  · intro ok
    have cheap : 3823 ≤ b := by
      apply Nat.le_of_not_gt
      intro miss
      exact cert.cheap_loss (R:=a+4147) (by omega) (ok _ _ _ (by omega) (by omega) (by decide))
    have enough : 1664 ≤ a := by
      apply Nat.le_of_not_gt
      intro miss
      exact cert.radius_loss (B:=b+8605) (by omega) (ok _ _ _ (by omega) (by omega) (by decide))
    by_cases paid : 8717 ≤ b
    · exact Or.inr ⟨paid,enough⟩
    · exact Or.inl ⟨cheap,Nat.le_of_not_gt fun miss =>
        cert.six_loss (ok _ _ _ (by omega) (by omega) (by decide))⟩
  · intro zone B R r cost room lo
    apply cert.captures
    unfold Values6 at zone
    unfold Accurate ValueRegion Region Beyond
    omega

theorem Complete.six_all {d h} (cert : Complete d h) (b a : Nat) :
    Uniform Recovers 6 b a ↔ All6 b a := by
  constructor
  · intro ok
    have old := (cert.six_values b a).mp
      (fun B R r cost room lo => (ok B R r cost room lo).1)
    by_cases paid : 8717 ≤ b
    · unfold Values6 at old; exact Or.inr ⟨paid,by omega⟩
    refine Or.inl ⟨by unfold Values6 at old; omega,?_⟩
    apply Nat.le_of_not_gt
    intro miss
    have bad := cert.boundary (B:=8716) (R:=8886)
      (by decide) (by decide) (by decide) (by decide)
    exact bad.2.2 (ok _ _ _ (by omega) (by omega) (by decide))
  · intro zone B R r cost room lo
    unfold All6 at zone
    exact cert.recovers (by unfold Recovered Region Beyond; omega) (by omega)

theorem Complete.five_values {d h} (cert : Complete d h) (b a : Nat) :
    Uniform Captures 5 b a ↔ Values5 b a := by
  constructor
  · intro ok
    have old := (cert.six_values b a).mp
      (fun B R r cost room lo => ok B R r cost room (by omega))
    by_cases paid : 8631 ≤ b
    · unfold Values5; unfold Values6 at old; omega
    · refine Or.inl ⟨by unfold Values6 at old; omega,?_⟩
      exact Nat.le_of_not_gt fun miss =>
        cert.five_loss (ok _ _ _ (by omega) (by omega) (by decide))
  · intro zone B R r cost room lo
    apply cert.captures
    unfold Values5 at zone
    unfold Accurate ValueRegion Region Beyond
    omega

theorem Complete.five_all {d h} (cert : Complete d h) (b a : Nat) :
    Uniform Recovers 5 b a ↔ All5 b a := by
  constructor
  · intro ok
    have old := (cert.six_all b a).mp
      (fun B R r cost room lo => ok B R r cost room (by omega))
    have enough : 8631 ≤ b := by
      apply Nat.le_of_not_gt
      intro miss
      exact (cert.ca_loss (R:=a+20) (by omega)).2 (ok _ _ _ (by omega) (by omega) (by decide))
    unfold All5; unfold All6 at old; omega
  · intro zone B R r cost room lo
    unfold All5 at zone
    exact cert.recovers (by unfold Recovered Region Beyond; omega) (by omega)

end Langton.Exclusion.Radius.Joint.Corner
