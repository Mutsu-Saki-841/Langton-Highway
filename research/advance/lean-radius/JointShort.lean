import JointExampleKernel
import RadiusResults

/-! A sharper description of the 17 shorter families. There is just
    one finite run of 104-factors before entry. Every added period
    extends this run by 104 and contributes 116 additional failures. -/

namespace Langton.Exclusion.Radius.Joint
open Driver Motif

def ShortProfiles := ∀ j : Fin 17, verifyShort j = true

structure Profile (j : Fin 17) (k : Nat) : Prop where
  bills : ∀ r, 5 ≤ r → r ≤ 104 → defects (Short.seed j k) r (Short.E j k) =
            defects (Short.seed j 0) r (Short.E j 0) + k*rate r
  saved : defects (Short.seed j k) 104 (Short.E j k) +
            (shortLength j + 104*k) = Short.E j k
  tags : ∀ a, 1 ≤ a → a ≤ 5 →
    amount (Factor.classAt (Short.seed j k) a) (Short.E j k) = shortMass j k a

theorem profile (ok : ShortProfiles) (j : Fin 17) (k : Nat) : Profile j k := by
  letI := Factor.full
  have checked := ok j
  simp only [verifyShort,Option.any_eq_true,Bool.and_eq_true,beq_iff_eq] at checked
  obtain ⟨empty,w,run,⟨⟨⟨⟨join,stop⟩,len⟩,bills⟩,part⟩,tags⟩ := checked
  have book := execute_sound (s:=Law.shortShape j) (n:=Law.shortTime j+103)
    (d:=1) (c:=22) (z:=w) run
  have cost (f : Nat → Nat) (t : Nat) :
      Sensor.cost f (Short.E j t+103) (Short.seed j t) =
        total f w.full + t*total f w.copied := by
    have h := book.left (by decide) empty join stop f t
    rwa [Law.short_copy,len,show Law.shortTime j+103+t*220=Short.E j t+103 by
      rw [(Law.short_numbers j).2,Short.E]; omega] at h
  have exactFee (r t : Nat) (lo : 5 ≤ r) (hi : r ≤ 104) :
      defects (Short.seed j t) r (Short.E j t) = total (Factor.longBill r) w.full + t*rate r := by
    have bill : total (Factor.longBill r) w.copied = rate r := by
      have pick := List.all_eq_true.mp bills (r-5) (List.mem_range.mpr (by omega))
      rw [Nat.sub_add_cancel lo,beq_iff_eq] at pick
      exact pick
    have h := cost (Factor.longBill r) t
    rw [bill] at h
    exact (Factor.bill_exact (w:=104) (by decide) Factor.test104 Factor.dictionary104
      (s:=Short.seed j t) rfl hi (Short.E j t)).symm.trans h
  constructor
  · intro r lo hi
    rw [exactFee _ k lo hi,exactFee _ 0 lo hi,Nat.zero_mul,Nat.add_zero]
  · change total (Factor.longBill 104) w.full + shortLength j = Law.shortTime j at part
    rw [exactFee _ _ (by decide) (by decide),show rate 104 = 116 by decide,
      Short.E,← (Law.short_numbers j).2]
    omega
  · intro a lo hi
    have h := cost (Factor.tagBill a) k
    have pick := List.all_eq_true.mp tags (a-1) (List.mem_range.mpr (by omega))
    rw [Nat.sub_add_cancel lo,Bool.and_eq_true,beq_iff_eq,beq_iff_eq] at pick
    rw [pick.1,pick.2] at h
    have z := (Factor.tag_exact (s:=Short.seed j k) rfl a (Short.E j k)).symm.trans h
    rw [z,shortMass,shortMass]
    split <;> simp [Nat.mul_comm]

theorem retained_short (j : Fin 17) (k d : Nat) :
    Factor.retained (shortMass j k) d = shortLength j + 104*k - d := by
  simp [Factor.retained,shortMass]

theorem Profile.long {j k} (ok : Profile j k) {r : Nat} (hi : 104 ≤ r) :
    defects (Short.seed j k) r (Short.E j k) +
      (shortLength j + 104*k - (r-104)) = Short.E j k := by
  have base := Short.exact_all j k
  have part := ok.saved
  rw [← Nat.sub_zero (shortLength j+104*k),← retained_short] at part
  have whole := Factor.complete (s:=Short.seed j k) rfl base.1 base.2.1 ok.tags part (r-104)
  rwa [retained_short,show 104+(r-104)=r by omega] at whole

theorem large_rate {r : Nat} (h : 25 ≤ r) : rate r = 116 := by
  rw [rate,if_neg (by omega : ¬ r ≤ 21),if_neg (by omega : r ≠ 22),
    if_neg (by omega : r ≠ 23),if_neg (by omega : r ≠ 24)]

theorem rate_le (r : Nat) : rate r ≤ 116 := by
  by_cases large : 25 ≤ r
  · rw [large_rate large]; decide
  have ok : ∀ i : Fin 25, rate i.val ≤ 116 := by decide +kernel
  exact ok ⟨r,by omega⟩

theorem Profile.bounds {j k} (ok : Profile j k) {r : Nat} (lo : 5 ≤ r)
    {v : Nat} (obs : Count r (Short.seed j k) v) :
    k*rate r + min r (104*k) ≤ v + 104 ∧ v ≤ 49799 + k*rate r + min r (104*k) := by
  have table : ∀ i : Fin 17, shortLength i ≤ Law.shortTime i ∧ Law.shortTime i ≤ 49799 :=
    by decide +kernel
  have size := table j
  rw [(Law.short_numbers j).2] at size
  rw [obs.eq (Short.exact_all _ _).1]
  by_cases slim : r ≤ 104
  · rw [ok.bills _ lo slim]
    have b := length_le (Short.seed j 0) r (Short.E j 0)
    rw [Short.E] at b ⊢
    omega
  · have h := ok.long (r:=r) (by omega)
    rw [Short.E] at h
    rw [Short.E,large_rate (by omega)]
    omega

end Langton.Exclusion.Radius.Joint
