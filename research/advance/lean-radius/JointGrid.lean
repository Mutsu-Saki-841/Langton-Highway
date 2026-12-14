import JointLower
import JointSix
import JointThin

/-! The lower-equality grid. The two extra endpoint tests will be
    applied only after the sharp bound has placed a point on it. -/

namespace Langton.Exclusion.Radius.Joint
open Curves

structure Detailed : Prop where
  basics : Tests
  layer : Thin.Checked
  waves : Curves.Certified

def n (R : Nat) := (R-140)/2
def m (R : Nat) := (R-141)/2
def U (k r : Nat) := min (49799+220*k) (43393+116*k+r)
def H (K : Nat) := 6912*K - 158072

def Bottom (B R r : Nat) :=
  ∃ K, 432 ≤ K ∧ B = 63*K+11 ∧ 20*K+4 ≤ R ∧ 1040*K+182 ≤ r ∧
    Y (n R) r ≤ H K ∧ U (m R) r ≤ H K

def DeepHit (K : Nat) (s : Shape) (p : Site) :=
  s = champion ∧ p = Deep.boxAnchor (lowerWord (K-41))

def SixHit (R : Nat) (s : Shape) (p : Site) :=
  s = decoded 0x597F ∧ p = later (-140,-123) (n R)

def ShortHit (R : Nat) (s : Shape) (p : Site) :=
  s = decoded 0x6E3E ∧ p = later (-141,-122) (m R)

def Catalogue (K R r : Nat) (s : Shape) (p : Site) :=
  DeepHit K s p ∨ (SixHit R s p ∧ Y (n R) r = H K) ∨
    (ShortHit R s p ∧ U (m R) r = H K)

theorem Grid.long_value {B R r v K} (t : Grid B R r v K) :
    long B R r = 1260*v + lowerError := by
  unfold Grid at t
  rw [long,Plus.growth_wide (by omega)]
  unfold y lowerError; omega

theorem Grid.value {B R r v K} (t : Grid B R r v K) : H K = v := by
  unfold Grid at t; unfold H; omega

theorem Grid.minimum {B R r v K} (t : Grid B R r v K) :
    n (20*K+4) = 10*K-68 ∧ 10*K-68 ≤ n R ∧ 10*K-69 ≤ m R := by
  unfold Grid at t; unfold n m; omega

theorem Grid.start {B R r v K} (t : Grid B R r v K) :
    Y (10*K-68) r = 6240*K+131724 := by
  unfold Grid at t
  have sat : 104*(10*K-68)+6416 ≤ r := by omega
  unfold Y; omega

theorem Y_mono {k j : Nat} (le : k ≤ j) (r : Nat) : Y k r ≤ Y j r := by
  unfold Y
  repeat' first | apply Nat.add_le_add | exact Nat.le_refl _ | omega

theorem U_mono {k j : Nat} (le : k ≤ j) (r : Nat) : U k r ≤ U j r := by
  unfold U; omega

theorem plateau {K r k : Nat} (large : 41 ≤ K) (eq : Y k r = H K) :
    104*k+1888 < r := by
  apply Nat.lt_of_not_ge
  intro low
  have h : Y k r = 149078 + 6*r := by unfold Y; omega
  unfold H at eq; omega

theorem Y_unique {K r k j : Nat} (large : 41 ≤ K)
    (le : j ≤ k) (eq : Y j r = H K) (up : Y k r ≤ H K) : j = k := by
  have start := plateau large eq
  by_cases same : j=k
  · exact same
  have lt : j < k := by omega
  have gap : Y j r < Y k r := by
    unfold Y
    apply Nat.add_lt_add_of_lt_of_le
    apply Nat.add_lt_add_of_lt_of_le
    apply Nat.add_lt_add_of_lt_of_le
    apply Nat.add_lt_add_of_lt_of_le
    apply Nat.add_lt_add_of_lt_of_le
    all_goals omega
  omega

theorem Y_base {R : Nat} (room : 140 ≤ R) (r : Nat) :
    130164 + 6 * min r (52*R) ≤ Y (n R) r := by
  have shift : 52*R ≤ 104*n R+7332 := by unfold n; omega
  have part (b : Nat) (low : b ≤ 7332) :
      min r (52*R) + b ≤ min r (104*n R+b) + 7332 := by omega
  have a := part 1888 (by decide)
  have b := part 3079 (by decide)
  have c := part 3793 (by decide)
  have d := part 4950 (by decide)
  have e := part 4952 (by decide)
  have f := part 6416 (by decide)
  unfold Y
  omega

theorem Y_high {k r : Nat} (wide : 104*k+1888 < r) : 149078+6*(104*k+1888) ≤ Y k r := by
  unfold Y; omega

theorem disjoint_hits {K R r : Nat} (large : 432 ≤ K)
    (eq : Y (n R) r = H K) : U (m R) r < H K := by
  have wide := plateau (by omega) eq
  have a := Y_high wide
  have b : m R ≤ n R := by unfold m n; omega
  unfold U; omega

end Langton.Exclusion.Radius.Joint
