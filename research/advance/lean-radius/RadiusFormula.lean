import RadiusPartition
import RadiusDeep

/-! Exact all-length law on all ten residue classes of the long
    family. No claim is inferred from a finite fit in the parameter. -/

namespace Langton.Exclusion.Radius.Law

open Motif Factor

theorem whole (n : Nat) : value n 104 + retained (mass n) 0 = time n := by
  have first : ∀ j : Fin 10, value j.val 104 + retained (mass j.val) 0 = time j.val := by
    decide +kernel
  have aux (j : Fin 10) (k : Nat) :
      value (j.val+k*10) 104 + retained (mass (j.val+k*10)) 0 = time (j.val+k*10) := by
    have z := first j
    rw [time_step,value_step,show gain 104 = 2752 by decide]
    simp only [retained,mass_step,Nat.sub_zero] at z ⊢
    simp only [increment,show ¬(1:Nat)=5 by decide,show ¬(2:Nat)=5 by decide,
      show ¬(3:Nat)=5 by decide,show ¬(4:Nat)=5 by decide,if_false,if_pos]
    omega
  have result := aux ⟨n%10,by omega⟩ (n/10)
  dsimp only at result
  rwa [show n%10 + n/10*10=n by omega] at result

def price (n r : Nat) := if r < 5 then 0 else
  if r < 104 then value n r else time n - retained (mass n) (r-104)

theorem price_narrow (n : Nat) {r : Nat} (lo : 5 ≤ r) (hi : r ≤ 104) :
    price n r = value n r := by
  rw [price,if_neg (by omega : ¬r < 5)]
  by_cases lt : r < 104
  · rw [if_pos lt]
  · obtain rfl : r = 104 := by omega
    rw [if_neg lt,show (104:Nat)-104 = 0 by decide]
    have := whole n
    omega

theorem price_wide (n : Nat) {r : Nat} (hi : 104 ≤ r) :
    price n r = time n - retained (mass n) (r-104) := by
  rw [price,if_neg (by omega : ¬r < 5),if_neg (by omega : ¬r < 104)]

theorem price_exact (ok : LongChecked) (n r : Nat) :
    defects (Deep.seed n) r (time n) = price n r := by
  by_cases short : r < 5
  · rw [no_short_defects _ _ _ short,price,if_pos short]
  have paid := Measured.all ok n
  by_cases low : r ≤ 104
  · rw [price_narrow n (by omega) low]
    exact paid.prices r (by omega) low
  have base := Deep.exact_all n
  have completeAt : defects (Deep.seed n) 104 (time n) + retained (mass n) 0 = time n := by
    rw [paid.prices _ (by decide) (by decide),whole]
  have saved := complete (s:=Deep.seed n) (e:=time n) rfl base.1 base.2.1
    paid.labels completeAt (r-104)
  rw [show 104+(r-104)=r by omega] at saved
  rw [price_wide n (by omega)]
  omega

theorem price_mono (ok : LongChecked) (n : Nat) {r q : Nat} (le : r ≤ q) :
    price n r ≤ price n q := by
  rw [←price_exact ok,←price_exact ok]
  exact nested _ le _

def win (q : Nat) := 9 + q*10

def topTime (q : Nat) := 180588 + 6912*q

def top (q r : Nat) := price (win q) r

theorem win_time (q : Nat) : time (win q) = topTime q := by
  rw [win,time_step,show time 9 = 180588 by decide,topTime]; omega

theorem top_narrow (q : Nat) {r : Nat} (lo : 5 ≤ r) (hi : r ≤ 104) :
    top q r = intercept 9 r + q * gain r := by
  rw [top,price_narrow _ lo hi,win,value_step,value]
  simp

theorem top_wide (q : Nat) {r : Nat} (hi : 104 ≤ r) :
    top q r = topTime q -
      ((1040*q+6166-r)+(1040*q+6926-r)+(1040*q+6942-r)+(1040*q+7502-r)) := by
  rw [top,price_wide _ hi,win_time,win,retained]
  simp only [mass_step,show mass 9 1 = 7398 by decide,show mass 9 2 = 6838 by decide,
    show mass 9 3 = 6062 by decide,show mass 9 4 = 6822 by decide,
    show mass 9 5 = 0 by decide,show increment 1 = 1040 by decide,
    show increment 2 = 1040 by decide,show increment 3 = 1040 by decide,
    show increment 4 = 1040 by decide,show increment 5 = 0 by decide]
  omega

theorem saturation (ok : LongChecked) (q r : Nat) :
    top q r = topTime q ↔ 1040*q+7502 ≤ r := by
  by_cases h : 104 ≤ r
  · rw [top_wide _ h]
    unfold topTime
    omega
  · have le : top q r ≤ top q 104 := price_mono ok _ (by omega)
    rw [top_wide q (by decide : 104 ≤ 104)] at le
    unfold topTime at *
    omega

end Langton.Exclusion.Radius.Law
