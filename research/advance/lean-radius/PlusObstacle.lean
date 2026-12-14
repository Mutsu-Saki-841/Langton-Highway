import PlusCentre
import ExCostTiming

/-! At the sole exceptional placement, four finite 104-factor
    runs have lengths 3817, 138, 2136 and 847. All other starts
    through entry fail. The smallest run disappears at length 242. -/

namespace Langton.Exclusion.Radius.Plus
open Driver Factor Motif

def target := seed Law.rival6

theorem target_onset (test : Cost.HotTimes) : Onset target 320197 := by
  have mem : ((Law.rival6,8605,173750),320197,99) ∈ Cost.schedule := by decide
  have check := test ((Law.rival6,8605,173750),320197,99) mem
  dsimp only at check
  exact Cost.onset_sound check

structure Measured : Prop where
  short : ∀ r, 22 ≤ r → r ≤ 104 → priceTest r (defects target r 320197)
  tags : ∀ a, 1 ≤ a → a ≤ 5 → amount (classAt target a) 320197 = lengths a

theorem measure (test : rivalTest) : Measured := by
  letI := Factor.full
  simp only [rivalTest,Option.any_eq_true,Bool.and_eq_true] at test
  obtain ⟨w,run,bills,tags⟩ := test
  have book := execute_sound (s:=Law.rival6) (n:=320197+103) (d:=10) (c:=68)
    (z:=w) run
  constructor
  · intro r low high
    have check : priceTest r (total (longBill r) w.full) := by
      have u := List.all_eq_true.mp bills (r-22) (List.mem_range.mpr (by omega))
      rw [Nat.sub_add_cancel low] at u
      exact u
    have eq : defects target r 320197 = total (longBill r) w.full :=
      (bill_exact (w:=104) (by decide) test104 dictionary104
        (s:=target) rfl high 320197).symm.trans (book.charges _)
    exact (congrArg (priceTest r) eq).trans check
  · intro a lo hi
    have u := List.all_eq_true.mp tags (a-1) (List.mem_range.mpr (by omega))
    rw [Nat.sub_add_cancel lo,beq_iff_eq] at u
    exact (tag_exact (s:=target) rfl a 320197).symm.trans ((book.charges _).trans u)

theorem price_spec {r n : Nat} (test : priceTest r n) :
    20*n ≤ 6003676 + Law.gain r * 92 + 80*r ∧
    (20*n = 6003676 + Law.gain r * 92 + 80*r ↔ 100 ≤ r) ∧ (r = 104 → n = 313259) :=
  of_decide_eq_true test

theorem Measured.full (h : Measured) (time : Onset target 320197) {r : Nat} (hr : 104 ≤ r) :
    defects target r 320197 + ((3921-r)+(242-r)+(2240-r)+(951-r)) = 320197 := by
  have bill := price_spec (n:=defects target 104 320197) (h.short 104 (by decide) (by decide))
  have covers : defects target 104 320197 + retained lengths 0 = 320197 := by
    rw [bill.2.2 rfl]
    decide
  have eq := complete (s:=target) (e:=320197) rfl time.1 time.2 h.tags covers (r-104)
  rw [show 104+(r-104)=r by omega,retained,show lengths 1=3817 by decide,
    show lengths 2=138 by decide,show lengths 3=2136 by decide,show lengths 4=847 by decide,
    show lengths 5=0 by decide] at eq
  omega

def IntervalOfEquality (r : Nat) := 100 ≤ r ∧ r ≤ 242

theorem Measured.bound (h : Measured) (time : Onset target 320197)
    {r u : Nat} (lo : 22 ≤ r) (value : Count r target u) :
    20*u ≤ 6003676 + centre 92 r ∧
      (20*u = 6003676 + centre 92 r ↔ IntervalOfEquality r) := by
  rw [value.eq time.1,centre]
  unfold IntervalOfEquality
  by_cases hi : r ≤ 104
  · have check := price_spec (n:=defects target r 320197) (h.short r lo hi)
    rw [growth_short hi]
    omega
  · have eq := h.full time (show 104 ≤ r by omega)
    rw [growth_wide (by omega)]
    omega

end Langton.Exclusion.Radius.Plus
