import Radius
/-! Exact natural-power inequalities. No asymptotic assumptions. -/
set_option autoImplicit false
namespace Langton.Records

/-- Eliminate the auxiliary scale X without square roots or logarithms. -/
theorem eliminate_scale {L d C k r : Nat} (lp : 0 < L) (dp : 0 < d)
    (small : k ≤ C*L)
    (key : ∀ X : Nat, 0 < X → (X*r)^d ≤ L → X*k ≤ C*L) :
    k^d ≤ (2*C*r)^d * L^(d-1) := by
  by_cases h : k = 0
  · subst k
    rw [Nat.zero_pow (by omega)]
    omega
  have kp : 0 < k := by omega
  let X := C*L / k + 1
  have xm : X*k = C*L/k*k + k := by dsimp [X]; rw [Nat.succ_mul]
  have lo : C*L < X*k := by
    have p := Nat.mod_add_div (C*L) k
    have t := Nat.mod_lt (C*L) kp
    rw [Nat.mul_comm k] at p
    omega
  have high : X*k ≤ 2*C*L := by
    have h' := Nat.div_mul_le_self (C*L) k
    rw [Nat.mul_assoc]
    omega
  have exp : L ≤ (X*r)^d := by
    by_cases h' : (X*r)^d ≤ L
    · have e := key X (Nat.succ_pos _) h'
      omega
    · omega
  apply Nat.le_of_mul_le_mul_left _ lp
  apply Nat.le_trans (Nat.mul_le_mul_right _ exp)
  rw [← Nat.mul_pow]
  have mul : X*r*k ≤ (2*C*r)*L := by
    rw [Nat.mul_right_comm X r k,Nat.mul_right_comm (2*C) r L]
    exact Nat.mul_le_mul_right r high
  apply Nat.le_trans (Nat.pow_le_pow_left mul d)
  rw [Nat.mul_pow, Nat.mul_left_comm L]
  have pw : L^d = L * L^(d-1) := by
    conv => lhs; arg 2; rw [show d = (d-1)+1 by omega]
    rw [Nat.pow_succ, Nat.mul_comm]
  rw [pw]
  exact Nat.le_refl _

theorem coeff_pos (m : Nat) : 0 < coeff m :=
  Nat.mul_pos (by omega) (Nat.pow_pos (by decide))

namespace Path
variable (g : Path)
noncomputable section
open Classical

theorem record_polynomial {r h : Nat} (pr : 0 < r) (rh : h+1 ≤ r*r)
    (nt : ¬g.tail) (m a L b : Nat) (lp : 0 < L) :
    (hits a L (g.eligible b h m))^(2^(m+1)) ≤
        (4*coeff m*r)^(2^(m+1)) * L^(2^(m+1)-1) := by
  have small : hits a L (g.eligible b h m) ≤ L := by
    unfold hits
    apply Nat.le_trans List.filter_sublist.length_le
    rw [List.length_range']; exact Nat.le_refl _
  have e : L ≤ 2 * coeff m * L := by
    have h' := coeff_pos m
    have q := Nat.mul_le_mul_right L (show 1 ≤ 2*coeff m by omega)
    rwa [Nat.one_mul] at q
  have big := eliminate_scale (r:=r) (d:=2^(m+1)) lp (Nat.pow_pos (by decide))
     (Nat.le_trans small e) (fun X x sz => g.power x pr rh nt m a L b sz)
  rwa [← Nat.mul_assoc 2 2, show 2*2 = 4 by rfl] at big

theorem radius_polynomial {R m L : Nat} (lp : 0 < L) (nt : ¬g.tail)
    (c : g.boxed R) (bud : g.tracks R L 0 m) :
    ∀ j, j < L → (g.radius j - R)^(2^(m+1)) ≤
      (4*coeff m)^(2^(m+1))*L^(2^(m+1)-1) := by
  intro j hj
  have key : ∀ X : Nat, 0 < X → (X*1)^(2^(m+1)) ≤ L →
                X*(g.radius j - R) ≤ 2 * coeff m * L :=
    fun _ px sz => g.radius_bound px (by decide) (by decide) nt sz c bud j hj
  have small := key 1 (by decide) (by simpa using lp)
  rw [Nat.one_mul] at small
  have big := eliminate_scale lp (by exact Nat.pow_pos (by decide)) small key
  rwa [← Nat.mul_assoc 2 2, show 2*2 = 4 by rfl, Nat.mul_one] at big

/-- Uniform finite form for the actual Langton transition. -/
theorem bounded_polynomial (s : State) {R m L : Nat} (lp : 0 < L)
    (c : (orbit s).boxed R) (nt : ¬(orbit s).tail)
    (bud : ∀ i, i < L → (orbit s).cost i L ≤ m) :
    ∀ j, j < L → ((orbit s).radius j - R)^(2^(m+1)) ≤
      (4*coeff m)^(2^(m+1))*L^(2^(m+1)-1) :=
   (orbit s).radius_polynomial lp nt c ((orbit s).tracks_of_all bud)

end
end Path
end Langton.Records
