import RadiusShort
import RadiusRuns

/-! The translated 0x4238 family, including the additional unrepeated
    n = 7 seed. Head synchronization is checked at heights 68 and 108
    with the full 104-bit register and run counter. -/

namespace Langton.Exclusion.Radius.Law

open Driver Motif

theorem long_base (n : Nat) : seed (deepShape n) = Deep.seed n := by
  apply congrArg (State.mk origin)
  funext p
  rw [Bool.eq_iff_iff,List.contains_iff_mem]
  exact (Deep.seed_mask n p).symm

theorem long_copy (n k : Nat) :
    Sensor.shiftSeed (k*10) (seed (deepShape n)) = Deep.seed (n+k*10) := by
  rw [long_base]; exact Deep.seed_shift ..

theorem time_step (n k : Nat) : time (n+k*10) = time n + k*6912 := by
  unfold time
  rw [show (n+k*10)%10=n%10 by omega,show (n+k*10)/10=n/10+k by omega]
  omega

theorem value_step (n k r : Nat) : value (n+k*10) r = value n r + k*gain r := by
  unfold value
  rw [show (n+k*10)%10=n%10 by omega,show (n+k*10)/10=n/10+k by omega,
    Nat.mul_add,Nat.mul_comm (gain r) k,Nat.add_assoc]

theorem mass_step (n k a : Nat) : mass (n+k*10) a = mass n a + k*increment a := by
  unfold mass increment
  rw [show (n+k*10)%10=n%10 by omega]
  split <;> omega

structure Measured (n : Nat) : Prop where
  prices : ∀ r, 5 ≤ r → r ≤ 104 → defects (Deep.seed n) r (time n) = value n r
  labels : ∀ a, 1 ≤ a → a ≤ 5 →
    amount (Factor.classAt (Deep.seed n) a) (time n) = mass n a

theorem measured (n : Nat) (ok : longTest n) (k : Nat) (early : n = 7 → k = 0) :
    Measured (n+k*10) := by
  letI := Factor.full
  simp only [longTest,Option.any_eq_true,Bool.and_eq_true] at ok
  obtain ⟨empty,w,result,⟨terminal,bills⟩,tags⟩ := ok
  have book := execute_sound (s:=deepShape n) (n:=time n+103) (d:=10) (c:=68)
    (z:=w) result
  have applyFee {f x y} (pair : matchPair (n == 7) w f x y) :
      Sensor.cost f (time (n+k*10)+103) (Deep.seed (n+k*10)) = x+k*y := by
    simp only [matchPair,Bool.and_eq_true,Bool.or_eq_true,beq_iff_eq] at pair
    by_cases short : n = 7
    · simp only [early short,Nat.zero_mul,Nat.add_zero]
      rw [←long_base]
      exact (book.charges f).trans pair.1
    · simp only [Bool.or_eq_true,beq_iff_eq,short,false_or,Bool.and_eq_true] at terminal
      obtain ⟨⟨join,last⟩,len⟩ := terminal
      have got := book.right (by decide) (by decide) empty join last f k
      rw [long_copy,len,pair.1,pair.2.resolve_left short] at got
      rwa [time_step,show time n+k*6912+103=time n+103+k*6912 by omega]
  constructor
  · intro r lo hi
    have test : matchPair (n == 7) w (Factor.longBill r) (value n r) (gain r) := by
      have z := List.all_eq_true.mp bills (r-5) (List.mem_range.mpr (by omega))
      rw [Nat.sub_add_cancel lo] at z
      exact z
    rw [value_step]
    exact (Factor.bill_exact (w:=104) (by decide) Factor.test104 Factor.dictionary104
      (s:=Deep.seed _) rfl hi (time (n+k*10))).symm.trans (applyFee test)
  · intro a lo hi
    have test : matchPair (n == 7) w (Factor.tagBill a) (mass n a) (increment a) := by
      have z := List.all_eq_true.mp tags (a-1) (List.mem_range.mpr (by omega))
      rw [Nat.sub_add_cancel lo] at z
      exact z
    rw [mass_step]
    exact (Factor.tag_exact (s:=Deep.seed _) rfl a (time (n+k*10))).symm.trans (applyFee test)

def LongChecked : Prop :=
  longTest 7 ∧ ∀ j : Fin 10, longTest (baseIndex j) = true

theorem Measured.all (ok : LongChecked) (n : Nat) : Measured n := by
  rcases Deep.cover n with rfl | ⟨j,k,rfl⟩
  · exact measured _ ok.1 0 (fun _ => rfl)
  · have different : baseIndex j ≠ 7 := by unfold baseIndex; split <;> omega
    exact measured _ (ok.2 j) k (fun h => False.elim (different h))

end Langton.Exclusion.Radius.Law
