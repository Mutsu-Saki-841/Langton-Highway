import JointCentre

/-! Dynamic roots have two independent affine caps. A root whose
    delay already exceeds 300183 must satisfy stronger, tilted caps.
    The centre pays for it half from the ordinary and half from the
    long-family term. -/

namespace Langton.Exclusion.Radius.Joint
open Motif

theorem compressed {m n a z r k v R b : Nat}
    (pay : v ≤ n + z*(r-20) ∧ v ≤ n + k*a)
    (slope : m*z ≤ b) (speed : m*a ≤ 104*b) (width : 2*k ≤ R) :
    m*v ≤ m*n + b * min r (52*R) := by
  by_cases small : r ≤ 52*R
  · rw [Nat.min_eq_left small]
    have h := Nat.mul_le_mul_left m pay.1
    rw [Nat.mul_add,←Nat.mul_assoc] at h
    exact Nat.le_trans h (Nat.add_le_add_left (Nat.mul_le_mul slope (by omega)) _)
  · rw [Nat.min_eq_right (by omega)]
    have h := Nat.mul_le_mul_left m pay.2
    rw [Nat.mul_add,Nat.mul_left_comm m k] at h
    have z := Nat.mul_le_mul_left k speed
    rw [←Nat.mul_assoc k 104 b,Nat.mul_comm (k*104)] at z
    exact Nat.le_trans h (Nat.add_le_add_left (Nat.le_trans z (Nat.mul_le_mul_left _ (by omega))) _)

theorem tilted {e R B f r : Nat} {q : Site}
    (inside : radius q ≤ R) (small : f ≤ B) (lo : 22 ≤ r)
    (pad : 40*e < 12007352 + 2434*radius q)
    (cost : 63*(40*e) < 63*12007352 + 2434*(20*f)) :
    2*(1260*e) < 2*upperError + long B R r := by
  have h := Nat.mul_le_mul_right (y B R) (Plus.large_growth lo)
  unfold long upperError
  unfold y at h ⊢
  omega

theorem dynamic_strict {t p B R r v f} (dyn : Dynamic t p) (inside : radius p ≤ R)
    (small : f ≤ B) (paid : Count 5 t f) (lo : 22 ≤ r) (actual : Count r t v) :
    1260*v < upperError + centre B R r := by
  obtain ⟨q,n,k,a,z,g,shift,spec,_,_,fixed,caps⟩ := dyn
  have eq := count_unique 5 _ _ _ fixed paid
  subst g
  rw [shift] at inside
  simp only [support,decide_eq_true_eq] at spec
  obtain ⟨_,modes,speed,early|⟨half,slow,pad,cost⟩⟩ := spec
  · have h := compressed (m:=1) (R:=R) (b:=slots B) (caps r (by omega) _ actual)
      (by rw [Nat.one_mul]; exact Nat.le_trans modes (slots_mono small))
      (by rw [Nat.one_mul]; exact Nat.le_trans speed (Nat.mul_le_mul_left _ (slots_mono small)))
      (by omega)
    have margin := delay_le B R r
    unfold delay at margin
    unfold upperError
    omega
  · have h := compressed (m:=2) (R:=R) (b:=slots B) (caps r (by omega) _ actual)
      (Nat.le_trans half (slots_mono small))
      (Nat.le_trans slow (Nat.mul_le_mul_left _ (slots_mono small))) (by omega)
    have half1 := tilted (R:=R) (by omega : radius q ≤ R) small lo pad cost
    have half2 := delay_le B R r
    have total := long_le B R r
    unfold delay at half2
    omega

theorem ordinary_cheap {t p r v} (regular : Ordinary t p)
    (lo : 5 ≤ r) (hi : r ≤ 21) (actual : Count r t v) :
    v ≤ 300000 := by
  obtain ⟨e,std,_,small,_⟩ := regular
  rw [actual.eq std]
  exact Nat.le_trans (small _ lo hi) (Plus.small_constants lo hi).2.2

theorem short_strict (ok : ShortProfiles) (base : Plus.ShortChecks) (rates : Plus.Families)
    (j : Fin 17) (k : Nat) {B R r v f : Nat}
    (inside : radius (later (shortCase j).2 k) ≤ R)
    (small : f ≤ B) (paid : Count 5 (Short.seed j (offset j+k)) f)
    (lo : 5 ≤ r) (actual : Count r (Short.seed j (offset j+k)) v) :
    1260*v < upperError + centre B R r := by
  obtain ⟨u,w⟩ := rates.records j
  have eq := count_unique 5 _ _ _ (w.five base _) paid
  obtain ⟨x₁,x₂,base,_⟩ := short_anchor j
  rw [anchor_step x₁ x₂] at inside
  have bound := ((profile ok j _).bounds lo actual).2
  have room : 2*(offset j+k) ≤ x B R := by unfold x; omega
  have factor := Nat.mul_le_mul_left (rate r) room
  rw [Nat.mul_left_comm,Nat.mul_comm (rate r)] at factor
  have avail := short_le B R r
  unfold short at avail
  unfold upperError
  omega

theorem deep_value (ok : Law.LongChecked) (n r : Nat) {v}
    (obs : Count r (Deep.seed n) v) : v = Law.price n r :=
  (obs.eq (Deep.exact_all n).1).trans (Law.price_exact ok n r)

theorem deep_strict (ok : Law.LongChecked) (n : Nat) {B R r f v : Nat}
    (inside : radius (Deep.boxAnchor n) ≤ R)
    (small : f ≤ B) (paid : Count 5 (Deep.seed n) f)
    (lo : 5 ≤ r) (actual : Count r (Deep.seed n) v) :
    1260*v < upperError + centre B R r := by
  rw [deep_radius] at inside
  rw [deep_value ok _ _ paid,Law.price_narrow _ (by decide) (by decide),
    Law.value,show Law.gain 5=63 by decide] at small
  let q := n/10
  have size : 63*(20*q) ≤ y B R := by unfold y q; omega
  have le : v ≤ Law.top q r := by
    rw [deep_value ok _ _ actual]
    by_cases h : n = Law.win q
    · rw [h]; exact Nat.le_refl _
    · exact Nat.le_of_lt (Law.deep_less ok (by unfold q; omega) h r lo)
  have strict := Plus.top_upper (q:=q) (R:=20*q) (Nat.le_refl _) lo
  have room := covered size r
  have avail := long_le B R r
  unfold upperError
  omega

end Langton.Exclusion.Radius.Joint
