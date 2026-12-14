import RadiusFees
import ExValues

/-! The seventeen short families. The price increment is exact for
    every r = 5,…,21. Only simple upper bounds on the intercepts are
    needed for competition with the longer family. -/

namespace Langton.Exclusion.Radius.Law

open Driver Motif

theorem short_numbers (j : Fin 17) :
    shortCode j = ((Short.row j).mask,(Short.row j).anchor) ∧
    shortTime j = (Short.row j).e := by
  revert j
  decide +kernel

theorem short_base (j : Fin 17) : seed (shortShape j) = Short.base j := by
  rw [shortShape,(short_numbers j).1]
  rfl

theorem short_copy (j : Fin 17) (k : Nat) :
    Sensor.shiftSeed k (seed (shortShape j)) = Short.seed j k := by
  rw [short_base]; rfl

theorem short_law (j : Fin 17) (ok : shortTest j) (k : Nat) {r : Nat}
    (lo : 5 ≤ r) (hi : r ≤ 21) :
    defects (Short.seed j k) r (Short.E j k) =
        defects (Short.seed j 0) r (Short.E j 0) + k * shortGain r ∧
    defects (Short.seed j 0) r (Short.E j 0) ≤ shortBound r := by
  letI := Factor.codec 21 (fun _ => false)
  simp only [shortTest,Bool.and_eq_true,Option.any_eq_true,beq_iff_eq] at ok
  obtain ⟨empty,w,test,⟨⟨join,low⟩,len⟩,coverage⟩ := ok
  have book := execute_sound (d:=1) (c:=22) (n:=shortTime j+20) (s:=shortShape j)
    (z:=w) test
  have fee : total (Factor.shortBill r) w.full ≤ shortBound r ∧
      total (Factor.shortBill r) w.copied = shortGain r := by
    have x := List.all_eq_true.mp coverage (r-5) (List.mem_range.mpr (by omega))
    rw [Nat.sub_add_cancel lo,Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq] at x
    exact x
  have family (t : Nat) : defects (Short.seed j t) r (Short.E j t) =
      total (Factor.shortBill r) w.full + t * shortGain r := by
    have eq := book.left (by decide) empty join low (Factor.shortBill r) t
    rw [short_copy,len,fee.2,show shortTime j+20+t*220 = Short.E j t+20 by
      rw [(short_numbers j).2,Short.E]; omega] at eq
    exact (Factor.bill_exact (w:=21) (by decide) (fun _ => false)
      dictionary21 (s:=Short.seed j t) rfl hi (Short.E j t)).symm.trans eq
  have zero := family 0
  rw [Nat.zero_mul,Nat.add_zero] at zero
  rw [family,zero]
  exact ⟨rfl,fee.1⟩

theorem short_limit (j : Fin 17) (ok : shortTest j) (k : Nat) {r : Nat}
    (lo : 5 ≤ r) (hi : r ≤ 21) :
    defects (Short.seed j k) r (Short.E j k) ≤ shortBound r + k * shortGain r := by
  obtain ⟨eq,limit⟩ := short_law j ok k lo hi
  rw [eq]
  exact Nat.add_le_add_right limit _

end Langton.Exclusion.Radius.Law
