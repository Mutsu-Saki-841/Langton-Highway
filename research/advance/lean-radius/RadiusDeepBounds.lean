import RadiusMargins

/-! Comparison inside the long family. When the competitor occurs
    earlier on its ray, the possible extra saving in the champion's
    four runs is at most 4 × 104 per unit of index difference. -/

namespace Langton.Exclusion.Radius.Law
open Factor

theorem decompose (n : Nat) : ∃ j : Fin 10, ∃ k : Nat, n = j.val+k*10 :=
  ⟨⟨n%10,by omega⟩,n/10,by dsimp only; omega⟩

theorem time_gap {q n : Nat} (allowed : 146+2*n ≤ 183+20*q) (other : n ≠ win q) :
    time n + 416*(win q - n) < topTime q := by
  obtain ⟨j,k,rfl⟩ := decompose n
  rw [time_step,topTime,win]
  unfold win at other
  by_cases last : j.val = 9
  · rw [last,show time 9=180588 by decide]
    omega
  · have small : ∀ j : Fin 10, j.val ≠ 9 → time j.val ≤ 149312 := by decide
    have := small j last
    omega

theorem deep_narrow {q n r : Nat} (allowed : 146+2*n ≤ 183+20*q)
    (other : n ≠ win q) (lo : 5 ≤ r) (hi : r ≤ 104) :
    price n r < top q r := by
  obtain ⟨j,k,rfl⟩ := decompose n
  rw [price_narrow _ lo hi,value_step,top_narrow q lo hi]
  have entry : value j.val r = intercept j.val r := by
    unfold value
    rw [Nat.mod_eq_of_lt j.isLt,Nat.div_eq_of_lt j.isLt,Nat.mul_zero,Nat.add_zero]
  rw [entry]
  have gap := long_margin lo hi
  by_cases last : j.val = 9
  · unfold win at other
    have lt : k < q := by omega
    rw [last]
    exact Nat.add_lt_add_left (Nat.mul_lt_mul_of_pos_right lt gap.1) _
  · have cap := Nat.mul_le_mul_right (gain r) (show k ≤ q+1 by omega)
    rw [Nat.succ_mul] at cap
    have margin := gap.2 j.val (by omega)
    omega

theorem saving_gap (q n d : Nat) :
    retained (mass (win q)) d ≤ retained (mass n) d + 416*(win q-n) := by
  have one (a : Nat) (different : a ≠ 5) :
      mass (win q) a - d ≤ mass n a - d + 104*(win q-n) := by
    rw [mass,mass,if_neg different,if_neg different]
    omega
  have fifth : mass (win q) 5 = 0 := by
    rw [mass,if_pos rfl,if_neg (by unfold win; omega)]
  have combine (a b c e f x y z u v h : Nat) (ha : a ≤ x+104*h)
      (hb : b ≤ y+104*h) (hc : c ≤ z+104*h) (he : e ≤ u+104*h) (hf : f = 0) :
      a+b+c+e+f ≤ x+y+z+u+v+416*h := by omega
  apply combine
  · exact one 1 (by decide)
  · exact one 2 (by decide)
  · exact one 3 (by decide)
  · exact one 4 (by decide)
  · rw [fifth,Nat.zero_sub]

theorem top_positive (ok : LongChecked) (q : Nat) {r : Nat} (hi : 104 ≤ r) : 0 < top q r := by
  have monotone : top q 104 ≤ top q r := price_mono ok _ hi
  rw [top_narrow q (by decide) (by decide),show intercept 9 104 = 153468 by decide] at monotone
  omega

theorem deep_wide (ok : LongChecked) {q n r : Nat} (allowed : 146+2*n ≤ 183+20*q)
    (other : n ≠ win q) (hi : 104 ≤ r) : price n r < top q r := by
  have gap := time_gap allowed other
  have pay := saving_gap q n (r-104)
  have positive := top_positive ok q hi
  rw [top,price_wide _ hi,win_time] at positive
  rw [price_wide _ hi,top,price_wide _ hi,win_time]
  omega

theorem deep_less (ok : LongChecked) {q n : Nat} (allowed : 146+2*n ≤ 183+20*q)
    (other : n ≠ win q) (r : Nat) (lo : 5 ≤ r) : price n r < top q r := by
  by_cases narrow : r ≤ 104
  · exact deep_narrow allowed other lo narrow
  · exact deep_wide ok allowed other (by omega)

end Langton.Exclusion.Radius.Law
