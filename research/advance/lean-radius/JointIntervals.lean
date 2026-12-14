/-! Arithmetic of the lower equality surface. This file imports only
    Lean's default prelude. MainJoint transfers the result to the
    physical optimum by definitional equality. -/

namespace Langton.Exclusion.Radius.Joint.Interval

def H (K : Nat) := 6912*K - 158072
def n (R : Nat) := (R-140)/2
def m (R : Nat) := (R-141)/2

def Y (k r : Nat) := 149078 + min r (104*k+1888) + min r (104*k+3079)
  + min r (104*k+3793) + min r (104*k+4950) + min r (104*k+4952) + min r (104*k+6416)
def U (k r : Nat) := min (49799+220*k) (43393+116*k+r)

def lower (K : Nat) := 20*K+4
def firstWidth (K : Nat) := 1040*K+182
def lastTime (K : Nat) := 141 + 2*((6912*K-332228)/624)
def number (K : Nat) := lastTime K + 1 - lower K

theorem time_room {K : Nat} (large : 432 ≤ K) : lower K + 1 ≤ lastTime K := by
  unfold lower lastTime; omega

theorem time_shift {K : Nat} (large : 432 ≤ K) :
    lastTime (K+13) = lastTime K + 288 ∧ number (K+13) = number K + 28 := by
  unfold number lower lastTime; omega

theorem time_start : lastTime 432 = 8645 ∧ number 432 = 2 := by decide

theorem time_cut {K R : Nat} (large : 432 ≤ K) :
    (174156+624*n R ≤ H K ∧ 49799+220*m R ≤ H K) ↔ R ≤ lastTime K := by
  unfold n m H lastTime; omega

theorem time_strict {K R : Nat} (large : 432 ≤ K) (room : R ≤ lastTime K) :
    174156+624*n R < H K ∧ 49799+220*m R < H K := by
  unfold n m H; unfold lastTime at room; omega

def shortIndex (K r : Nat) := (H K-43393-r)/116

def ordinaryIndex (K r : Nat) :=
  max ((H K-(150966+5*r))/104)
  (max ((H K-(154045+4*r))/208)
  (max ((H K-(157838+3*r))/312)
  (max ((H K-(162788+2*r))/416)
  (max ((H K-(167740+r))/520)
       ((H K-174156)/624)))))

def last (K r : Nat) :=
  if 149078+6*r ≤ H K then 142+2*shortIndex K r else 141+2*ordinaryIndex K r

theorem cut_six (k r h : Nat) :
    Y k r ≤ h ↔ 149078+6*r ≤ h ∨
      150966+104*k+5*r ≤ h ∨ 154045+208*k+4*r ≤ h ∨ 157838+312*k+3*r ≤ h ∨
      162788+416*k+2*r ≤ h ∨ 167740+520*k+r ≤ h ∨ 174156+624*k ≤ h := by
  unfold Y; omega

theorem short_branch {K R r : Nat} (large : 432 ≤ K) (brief : 149078+6*r ≤ H K) :
    Y (n R) r < H K ∧ (U (m R) r ≤ H K ↔ R ≤ 142+2*shortIndex K r) := by
  unfold shortIndex U Y m H; unfold H at brief; omega

theorem divide {k x d h : Nat} (pos : 0 < k) (den : 0 < d) :
    k ≤ (h-x)/d ↔ x+d*k ≤ h := by
  rw [Nat.le_div_iff_mul_le den,Nat.mul_comm k]
  have on := Nat.mul_pos den pos
  omega

theorem radius_cut (R s : Nat) : R ≤ 141+2*s ↔ n R ≤ s := by
  unfold n; omega

theorem in_max (n a b : Nat) : n ≤ max a b ↔ n ≤ a ∨ n ≤ b := by omega

theorem slope_floor {k r : Nat} (high : 104*k+1888 < r) :
    149078+6*(104*k+1888) ≤ Y k r := by
  unfold Y; omega

theorem ordinary_branch {K R r : Nat} (large : 432 ≤ K) (wide : H K < 149078+6*r) :
    (Y (n R) r ≤ H K ↔ R ≤ 141+2*ordinaryIndex K r) ∧
    (Y (n R) r ≤ H K → U (m R) r < H K) := by
  constructor
  · rw [cut_six,radius_cut]
    by_cases pos : 0 < n R
    · unfold ordinaryIndex
      simp only [in_max,divide pos (by decide : 0 < 104),
        divide pos (by decide : 0 < 208),divide pos (by decide : 0 < 312),
        divide pos (by decide : 0 < 416),divide pos (by decide : 0 < 520),
        divide pos (by decide : 0 < 624)]
      omega
    · have good : 174156 ≤ H K := by unfold H; omega
      omega
  · intro prices
    have high : 104*n R+1888 < r := by unfold Y at prices; omega
    have bound := slope_floor high
    have := show m R ≤ n R by unfold n m; omega
    unfold U; omega

theorem test {K R r : Nat} (large : 432 ≤ K) :
    (Y (n R) r ≤ H K ∧ U (m R) r ≤ H K) ↔ R ≤ last K r := by
  rw [last]
  split
  · rename_i h
    obtain ⟨le,cut⟩ := short_branch (R:=R) large h
    omega
  · rename_i h
    obtain ⟨cut,cheap⟩ := ordinary_branch (R:=R) large (Nat.lt_of_not_ge h)
    omega

theorem included {K r : Nat} (large : 432 ≤ K) : lastTime K ≤ last K r := by
  rw [←test large]
  have bound := time_strict large (R:=lastTime K) (Nat.le_refl _)
  unfold Y U; omega

end Langton.Exclusion.Radius.Joint.Interval
