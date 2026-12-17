import Groups
/-! Power saving for record counts. X,r and all scales are positive integers.
The conclusion is uniform in all initial boards, including infinite ones.
Only a record beyond all initial ink can be marked. -/
set_option autoImplicit false
namespace Langton.Records

def coeff (m : Nat) := (5 + 2*m)*2^m
def subtotal : Nat → Nat
  | 0 => 0
  | n+1 => subtotal n + coeff n

theorem coeff_sum (m : Nat) : coeff m = 1 + 4*2^m + subtotal m := by
  induction m with
  | zero => rfl
  | succ m ih =>
    have e : coeff (m+1) = 2 * coeff m + 4*2^m := by
      unfold coeff
      rw [Nat.pow_succ, show 5+2*(m+1) = (5+2*m)+2 by omega, Nat.add_mul]
      congr 1
      · ac_rfl
      · rw [show 4 = 2*2 by rfl]
        ac_rfl
    rw [e, subtotal, Nat.pow_succ]
    omega

namespace Path
variable (g : Path)
noncomputable section
open Classical

def Estimate (X r h m : Nat) : Prop :=
  ∀ a n b : Nat, n ≤ span X r m →
      X * hits a n (g.eligible b h m) ≤ coeff m * span X r m

theorem late_one {a b n j m X r h : Nat} (width : n ≤ span X r m)
    (hj : j < m) (ih : g.Estimate X r h j) :
    X * hits a n (g.late b X r h j) ≤ coeff j * span X r m := by
  obtain ⟨q,hq⟩ := span_div (X:=X) (r:=r) (Nat.le_of_lt hj)
  rw [Nat.mul_comm (span X r j)] at hq
  rw [hq, Nat.mul_left_comm]
  apply hits_blocks (span X r j) q _ _ (by omega)
  intro i _
  let p := a + i*span X r j
  let e := min b (p+span X r j)
  have bound : hits p (span X r j) (g.late b X r h j) ≤
        hits p (span X r j) (g.eligible e h j) := by
    apply hits_le
    rintro t l lt ⟨rt,tb,u,ut,lag,small⟩
    have de : e ≤ min b (t+span X r j) := by dsimp [e]; omega
    exact ⟨rt,by dsimp [e]; omega,u,ut,lag,Nat.le_trans (g.cost_mono de) small⟩
  exact Nat.le_trans (Nat.mul_le_mul_left X bound) (ih p _ e (Nat.le_refl _))

theorem late_all {a b n m X r h : Nat} (width : n ≤ span X r m)
    (ih : ∀ j, j < m → g.Estimate X r h j) (i : Nat) (im : i ≤ m) :
    X * hits a n (fun t => ∃ j, j < i ∧ g.late b X r h j t)
          ≤ subtotal i * span X r m := by
  induction i with
  | zero =>
    rw [hits_empty (by rintro t _ _ ⟨j,hj,_⟩; omega), Nat.mul_zero]
    omega
  | succ i prev =>
    have s := prev (by omega)
    have add := g.late_one (a:=a) (b:=b) (j:=i) width (by omega) (ih i (by omega))
    have cover : hits a n (fun t => ∃ j, j < i+1 ∧ g.late b X r h j t)
        ≤ hits a n (fun t => ∃ j, j < i ∧ g.late b X r h j t) +
          hits a n (g.late b X r h i) := by
      apply hits_union
      rintro t ht lt ⟨j,jl,q⟩
      by_cases c : j = i
      · subst j; exact Or.inr q
      · exact Or.inl ⟨j, by omega, q⟩
    have p := Nat.mul_le_mul_left X cover
    rw [Nat.mul_add] at p
    rw [subtotal, Nat.add_mul]
    exact Nat.le_trans p (Nat.add_le_add s add)

theorem estimate {X r h : Nat} (px : 0 < X) (pr : 0 < r) (rh : h+1 ≤ r*r)
    (nt : ¬g.tail) (m : Nat) : g.Estimate X r h m := by
  induction m using Nat.strongRecOn with
  | ind m ih =>
    intro a n b width
    obtain ⟨w,sw⟩ := span_width X r m
    have iden := g.count_identified (a:=a) (b:=b) (m:=m) (X:=X)
                      nt rh (W:=w) (n:=n) (by omega)
    rw [← sw] at iden
    have other := g.late_all (a:=a) (b:=b) width ih m (Nat.le_refl _)
    have cover := hits_union (a:=a) (n:=n) (P:=g.eligible b h m)
                 (Q:=g.identified b X r h m)
                 (U:=fun t => ∃ j, j < m ∧ g.late b X r h j t)
                 (fun _ _ _ ht => g.keyed_or_late px pr rh ht)
    have u := Nat.mul_le_mul_left X cover
    rw [Nat.mul_add] at u
    rw [coeff_sum, Nat.add_mul, Nat.add_mul, Nat.one_mul]
    exact Nat.le_trans u (Nat.add_le_add iden other)

/-- For L ≥ (X r)^(2^(m+1)), there are at most
2(5+2m) 2^m L / X eligible record times in any L-step interval. -/
theorem power {X r h : Nat} (px : 0 < X) (pr : 0 < r) (rh : h+1 ≤ r*r)
    (nt : ¬g.tail) (m a L b : Nat) (sz : (X*r)^(2^(m+1)) ≤ L) :
    X * hits a L (g.eligible b h m) ≤ 2 * coeff m * L := by
  let S := span X r m
  have small : S ≤ L := by dsimp [S]; rwa [span_pow]
  have sp : S > 0 := span_pos px pr m
  let q := L/S + 1
  have hi : q * S ≤ 2 * L := by
    have h := Nat.div_mul_le_self L S
    dsimp [q]
    rw [Nat.add_mul, Nat.one_mul]
    omega
  have lo : L ≤ q * S := by
    have h := Nat.mod_add_div L S
    have v := Nat.mod_lt L sp
    dsimp [q]
    rw [Nat.add_mul, Nat.one_mul, Nat.mul_comm (L/S) S]
    omega
  have bnd : X * hits a L (g.eligible b h m) ≤ q * (coeff m * S) := by
    apply hits_blocks S q _ _ lo
    intro i _
    exact g.estimate px pr rh nt m _ _ _ (Nat.le_refl _)
  apply Nat.le_trans bnd
  rw [Nat.mul_left_comm, Nat.mul_comm 2, Nat.mul_assoc]
  exact Nat.mul_le_mul_left (coeff m) hi

end
end Path
end Langton.Records
