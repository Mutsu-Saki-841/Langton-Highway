import RadiusWitness
import RadiusNear
import RadiusRays

/-! Closed radius results. The anchor is the pair of coordinate
    minima, independently of whether that point is black. -/

namespace Langton.Exclusion.Radius
open Law

theorem evidence : Evidence := ⟨blank_ok,RadiusNear_ok,RadiusRays_ok,short_ok,logged⟩

theorem every {s : Shape} (shape : s ∈ shapes4) (p : Site) :
    (∃ e, Onset (boardAt s p) e) ∧ ∀ r, ∃ v, Count r (boardAt s p) v :=
  evidence.every shape p

theorem onset (R : Nat) (large : 864 ≤ R) :
    UniqueAt R Onset (topTime (index R)) champion (position (index R)) :=
  evidence.onset R large

theorem joint (R : Nat) (large : 1664 ≤ R) :
    UniqueAt R Onset (topTime (index R)) champion (position (index R)) ∧
    ∀ r, 5 ≤ r → UniqueAt R (Count r) (top (index R) r) champion (position (index R)) :=
  evidence.joint R large

theorem time_threshold (B : Nat) :
    (∀ R, B ≤ R → Maximum R Onset (topTime (index R))) ↔ 864 ≤ B :=
  evidence.time_threshold Cost.jump_ok B

theorem short_max {R r : Nat} (wide : 864 ≤ R) (lo : 5 ≤ r) (hi : r ≤ 10) :
    Maximum R (Count r) (max (peak r) (top (index R) r)) :=
  evidence.short_max rivals wide lo hi

theorem short_iff {R r : Nat} (wide : 864 ≤ R) (lo : 5 ≤ r) (hi : r ≤ 10) :
    Maximizer R (Count r) champion (position (index R)) ↔ threshold r ≤ R :=
  evidence.short_iff rivals wide lo hi

theorem count_threshold {r : Nat} (lo : 5 ≤ r) (hi : r ≤ 10) (B : Nat) :
    (∀ R, B ≤ R → Maximum R (Count r) (top (index R) r)) ↔ threshold r ≤ B :=
  evidence.count_threshold rivals lo hi B

theorem joint_iff {R : Nat} (wide : 864 ≤ R) :
    Simultaneous R ↔ 1664 ≤ R :=
  evidence.joint_iff rivals wide

theorem joint_threshold (B : Nat) :
    (∀ R, B ≤ R → Simultaneous R) ↔ 1664 ≤ B :=
  evidence.joint_threshold rivals B

theorem one_gap {R : Nat} (lo : 1644 ≤ R) (hi : R ≤ 1663) :
    UniqueAt R Onset 692076 champion (-1644,-1615) ∧
    Count 6 (boardAt champion (-1644,-1615)) 34714 ∧
    Placement R (decoded 0xB2F3) (-92,-75) ∧
    Count 6 (boardAt (decoded 0xB2F3) (-92,-75)) 34715 ∧
    Maximum R (Count 6) 34715 :=
  evidence.one_gap rivals lo hi

end Langton.Exclusion.Radius
