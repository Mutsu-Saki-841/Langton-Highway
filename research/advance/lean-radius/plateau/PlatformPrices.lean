import PlatformLift
import PlatformPricesKernel

/-! The endpoint tests use independent base counts at widths 6 to 10.
    All other comparisons use elementary bounds or exact growth. -/

namespace Langton.Exclusion.Radius.Joint.Platform
open Fast Motif

def Prices := ∀ j : Fin 17, readRoot j = true

theorem priced (data : Prices) (j : Fin 17) {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10) :
    defects (Short.seed j 0) r (Short.E j 0) = basis j r := by
  have h := data j
  simp only [readRoot,Bool.and_eq_true,List.all_eq_true,beq_iff_eq] at h
  have mem : r ∈ [6,7,8,9,10] := by simp; omega
  have fee := h.2 r mem
  let s := Law.shortShape j
  have start : Mark.run 0 (seed s) = image 1 (paint 1 s blankBytes) 295296 0 1 := by
    apply congrArg (State.mk origin)
    funext q
    rw [probe_paint virgin.size h.1,laminar (t:=1) virgin (by decide)]
    simp [s]
  have out := review_sound (k:=Law.shortTime j+20) (e:=Law.shortTime j+20)
    (z:=0) (by simp) (r:=r) (by omega) (by decide) start rfl fee
  rw [Nat.add_sub_cancel,(Law.short_numbers j).2] at out
  unfold s at out
  rw [Law.short_base] at out
  have zero : Short.seed j 0 = Short.base j := by
    rw [Short.seed,shiftSeed]
    simp [Short.base]
  simpa only [zero,Short.E,Nat.mul_zero,Nat.add_zero] using out

theorem priced_all (data : Prices) (j : Fin 17) (k : Nat) {r : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) :
    shortValue j k r = basis j r + k*rate r := by
  rw [shortValue,if_pos (by omega : r ≤ 104),priced data _ lo hi]

theorem small_table : ∀ i : Fin 5, let r := i.val+6
    peak r ≤ basis 6 r + 4372*rate r ∧ peak r < basis 6 r + 4373*rate r := by
  decide +kernel

theorem medium_table : ∀ i : Fin 11, let r := i.val+11
    peak r < 3538*rate r := by decide +kernel

theorem positive_medium {r : Nat} (lo : 11 ≤ r) (hi : r ≤ 21) :
    peak r < shortValue 4 3538 r := by
  rw [shortValue,if_pos (by omega : r ≤ 104)]
  have h := medium_table ⟨r-11,by omega⟩
  dsimp only at h
  rw [Nat.sub_add_cancel lo] at h
  omega

theorem large_medium {r : Nat} (lo : 22 ≤ r) (hi : r ≤ 104) :
    320904 < shortValue 4 3538 r := by
  rw [shortValue,if_pos hi]
  have bound : 111 ≤ rate r := by
    unfold rate
    split
    · omega
    · repeat' first | omega | split
  omega

theorem small_six (data : Prices) {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10) :
    peak r ≤ shortValue 6 4372 r ∧ peak r < shortValue 6 4373 r := by
  rw [priced_all data _ _ lo hi,priced_all data _ _ lo hi]
  have h := small_table ⟨r-6,by omega⟩
  dsimp only at h
  rwa [Nat.sub_add_cancel lo] at h

theorem narrow_long {r : Nat} (lo : 104 ≤ r) (hi : r ≤ 72588) :
    Law.top 75 r = 359452 + 4*r := by
  rw [Law.top_wide _ lo,Law.topTime]
  omega

theorem narrow_short {r : Nat} (lo : 105 ≤ r) (hi : r ≤ 72588) :
    shortValue 4 3538 r = 428979+r := by
  rw [shortValue,if_neg (by omega : ¬r ≤ 104),Short.E,
      show (Short.row 4).e = 25047 by decide,show shortLength 4 = 6372 by decide]
  omega

end Langton.Exclusion.Radius.Joint.Platform
