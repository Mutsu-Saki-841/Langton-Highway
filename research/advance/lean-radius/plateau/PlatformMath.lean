import JointIntervals

/-! The natural cost blocks for the deep fourth residue.
    The arithmetic of the right endpoints remains valid down
    to K=121, well below the first lower-error equality. -/

namespace Langton.Exclusion.Radius.Joint.Platform

def Block (K B : Nat) := 121 ≤ K ∧ 63*K-51 ≤ B ∧ B ≤ 63*K+11
def group (B : Nat) := (B+51)/63
def firstRadius (K : Nat) := 20*K-666
def firstWidth (K : Nat) := 1040*K-35658

theorem normalize {K B : Nat} : Block K B ↔ 7572 ≤ B ∧ K = group B := by
  unfold Block group
  omega

theorem active {K B R r : Nat} (budget : Block K B)
    (room : firstRadius K ≤ R) (late : firstWidth K ≤ r) :
    1754 ≤ R ∧ 90182 ≤ min r (52*R) := by
  unfold firstRadius at room
  unfold firstWidth at late
  unfold Block at budget
  omega

theorem start {K B : Nat} (budget : Block K B) :
    firstRadius K + 1 ≤ Interval.lastTime K := by
  unfold Block at budget
  unfold Interval.lastTime firstRadius
  omega

theorem price_bound {K B t r : Nat} (budget : Block K B)
    (cap : Interval.U t r ≤ Interval.H K) : 976+t < B := by
  unfold Block at budget
  unfold Interval.U Interval.H at cap
  omega

theorem clock_left {K B R : Nat} (budget : Block K B)
    (before : R ≤ Interval.lastTime K) :
    174156+624*Interval.n R < Interval.H K := by
  unfold Block at budget
  unfold Interval.lastTime at before
  unfold Interval.H Interval.n
  omega

theorem clock_right {K B R : Nat} (budget : Block K B)
    (after : Interval.lastTime K < R) :
    Interval.H K < 174156+624*Interval.n R := by
  unfold Block at budget
  unfold Interval.lastTime at after
  unfold Interval.H Interval.n
  omega

open Interval in
theorem cutoff {K B R r : Nat} (budget : Block K B) :
    (Y (n R) r ≤ H K ∧ U (m R) r ≤ H K) ↔ R ≤ last K r := by
  unfold Block at budget
  rw [last]
  split
  · rename_i brief
    unfold shortIndex U Y m H; unfold H at brief; omega
  · rename_i long
    have wide : H K < 149078+6*r := by omega
    have cheap : Y (n R) r ≤ H K → U (m R) r ≤ H K := by
      intro upper
      have high : 104*n R+1888 < r := by unfold Y at upper; omega
      have bound := slope_floor high
      have := show m R ≤ n R by unfold n m; omega
      unfold U; omega
    rw [and_iff_left_of_imp cheap,cut_six,radius_cut]
    by_cases pos : 0 < n R
    · unfold ordinaryIndex
      simp only [in_max,divide pos (by decide : 0 < 104),
        divide pos (by decide : 0 < 208),divide pos (by decide : 0 < 312),
        divide pos (by decide : 0 < 416),divide pos (by decide : 0 < 520),
        divide pos (by decide : 0 < 624)]
      omega
    · have good : 174156 ≤ H K := by unfold H; omega
      omega

open Interval in
theorem extend {K B r : Nat} (budget : Block K B) : lastTime K ≤ last K r := by
  rw [←cutoff budget]
  have left := clock_left budget (Nat.le_refl _)
  have := show m (lastTime K) ≤ n (lastTime K) by unfold m n; omega
  unfold Y U; omega

end Langton.Exclusion.Radius.Joint.Platform
