import RadiusResults

/-! Exact maxima for the six short lengths, and the simultaneous
    threshold. The E-champion is unique throughout R ≥ 864. -/

namespace Langton.Exclusion.Radius
open Law

def Rivals := ∀ i : Fin 6, checkRival (i.val+5) = true

theorem rival_member {R : Nat} (large : 92 ≤ R) (r : Nat) :
    Placement R (decoded (rivalMask r)) (rivalAnchor r) := by
  unfold rivalMask rivalAnchor
  by_cases five : r = 5
  · rw [if_pos five,if_pos five]
    exact ⟨decoded_ok (by decide),Nat.le_trans (by decide) large⟩
  · rw [if_neg five,if_neg five]
    exact ⟨decoded_ok (by decide),Nat.le_trans (by decide) large⟩

theorem Rivals.reaches (ok : Rivals) {r : Nat} (lo : 5 ≤ r) (hi : r ≤ 10) :
    Count r (boardAt (decoded (rivalMask r)) (rivalAnchor r)) (peak r) := by
  have tested := ok ⟨r-5,by omega⟩
  dsimp only at tested
  rw [Nat.sub_add_cancel lo] at tested
  simp only [checkRival,Option.any_eq_true,Bool.and_eq_true,
    decide_eq_true_eq,beq_iff_eq] at tested
  obtain ⟨z,found,late,read⟩ := tested
  obtain ⟨_,fit,_,stop,ending⟩ :=
    tryBoard_sound (j:=1) Fast.virgin (by decide) (by decide) found
  rw [←recount_exact fit stop late (by omega) read]
  exact count_at ending.standard r

def turnIndex (r : Nat) := ([74,75,69,71,71,70][r-5]?).getD 0
def threshold (r : Nat) := 164+20*turnIndex r

theorem threshold_data : ∀ i : Fin 6,
    let r := i.val+5
    Law.intercept 9 r + (turnIndex r - 1)*gain r < peak r ∧
      peak r < Law.intercept 9 r + turnIndex r * gain r := by
  decide +kernel

theorem compare_peak {R r : Nat} (wide : 864 ≤ R) (lo : 5 ≤ r) (hi : r ≤ 10) :
    (R < threshold r → top (index R) r < peak r) ∧
    (threshold r ≤ R → peak r < top (index R) r) := by
  have z := threshold_data ⟨r-5,by omega⟩
  dsimp only at z
  rw [Nat.sub_add_cancel lo] at z
  rw [top_narrow _ lo (by omega)]
  constructor
  · intro low
    have cut : index R ≤ turnIndex r - 1 := by unfold threshold at low; unfold index; omega
    exact Nat.lt_of_le_of_lt (Nat.add_le_add_left (Nat.mul_le_mul_right _ cut) _) z.1
  · intro high
    have cut : turnIndex r ≤ index R := by unfold threshold at high; unfold index; omega
    exact Nat.lt_of_lt_of_le z.2 (Nat.add_le_add_left (Nat.mul_le_mul_right _ cut) _)

theorem Evidence.short_max (ok : Evidence) (test : Rivals) {R r : Nat}
    (wide : 864 ≤ R) (lo : 5 ≤ r) (hi : r ≤ 10) :
    Maximum R (Count r) (max (peak r) (top (index R) r)) := by
  constructor
  · by_cases dominant : peak r ≤ top (index R) r
    · rw [Nat.max_eq_right dominant]
      exact ⟨_,_,winner_mem R (by omega),ok.long.champion_count _ _⟩
    · rw [Nat.max_eq_left (by omega : top (index R) r ≤ peak r)]
      exact ⟨_,_,rival_member (by omega) _,test.reaches lo hi⟩
  · intro t b placed v actual
    by_cases chosen : t = champion ∧ b = position (index R)
    · obtain ⟨rfl,rfl⟩ := chosen
      rw [count_unique r _ _ _ actual (ok.long.champion_count _ _)]
      exact Nat.le_max_right _ _
    obtain ⟨e,std,_,limit,_⟩ := ok.loses placed wide chosen
    rw [actual.eq std]
    rcases limit r lo hi with atMost|less <;> omega

theorem Evidence.short_unique (ok : Evidence) {R r : Nat} (wide : 864 ≤ R)
    (lo : 5 ≤ r) (hi : r ≤ 10) (after : threshold r ≤ R) :
    UniqueAt R (Count r) (top (index R) r) champion (position (index R)) := by
  refine ⟨winner_mem _ (by omega),ok.long.champion_count _ _,?_⟩
  intro t b mem other v actual
  obtain ⟨e,std,_,limit,_⟩ := ok.loses mem wide other
  rw [actual.eq std]
  rcases limit _ lo hi with small|less
  · exact Nat.lt_of_le_of_lt small ((compare_peak wide lo hi).2 after)
  · exact less

theorem Evidence.short_iff (ok : Evidence) (test : Rivals) {R r : Nat}
    (wide : 864 ≤ R) (lo : 5 ≤ r) (hi : r ≤ 10) :
    Maximizer R (Count r) champion (position (index R)) ↔ threshold r ≤ R := by
  constructor
  · rintro ⟨_,v,h,actual⟩
    obtain rfl : v = top (index R) r :=
      count_unique _ _ _ _ actual (ok.long.champion_count _ _)
    have lower := h.2 _ _ (rival_member (by omega) r) _ (test.reaches lo hi)
    exact Nat.le_of_not_gt (fun early => Nat.not_lt_of_ge lower ((compare_peak wide lo hi).1 early))
  · intro late
    have winner := ok.short_unique wide lo hi late
    exact ⟨winner.member,_,winner.maximum (count_unique _),winner.value⟩

def Simultaneous (R : Nat) :=
  ∃ s p, Maximizer R Onset s p ∧ ∀ r, 5 ≤ r → Maximizer R (Count r) s p

theorem Evidence.joint_iff (ok : Evidence) (test : Rivals) {R : Nat} (wide : 864 ≤ R) :
    Simultaneous R ↔ 1664 ≤ R := by
  constructor
  · rintro ⟨s,p,time,all⟩
    obtain ⟨rfl,rfl⟩ := (ok.onset _ wide).unique time
    exact (ok.short_iff test wide (r:=6) (by decide) (by decide)).mp (all 6 (by decide))
  · intro late
    obtain ⟨first,best⟩ := ok.joint R late
    refine ⟨_,_,⟨first.member,_,first.maximum onset_unique,first.value⟩,?_⟩
    intro r lo
    have win := best _ lo
    exact ⟨win.member,_,win.maximum (count_unique _),win.value⟩

theorem Evidence.joint_threshold (ok : Evidence) (test : Rivals) (B : Nat) :
    (∀ R, B ≤ R → Simultaneous R) ↔ 1664 ≤ B := by
  constructor
  · intro h
    have no := ok.joint_iff test (R:=1663) (by decide)
    exact Nat.lt_of_not_ge (fun lo => Nat.not_succ_le_self 1663 (no.mp (h _ lo)))
  · intro high R le
    exact (ok.joint_iff test (by omega)).mpr (by omega)

theorem Evidence.one_gap (ok : Evidence) (test : Rivals) {R : Nat}
    (lo : 1644 ≤ R) (hi : R ≤ 1663) :
    UniqueAt R Onset 692076 champion (-1644,-1615) ∧
    Count 6 (boardAt champion (-1644,-1615)) 34714 ∧
    Placement R (decoded 0xB2F3) (-92,-75) ∧
    Count 6 (boardAt (decoded 0xB2F3) (-92,-75)) 34715 ∧
    Maximum R (Count 6) 34715 := by
  have a := ok.onset R (by omega)
  have b := ok.short_max test (R:=R) (r:=6) (by omega) (by decide) (by decide)
  rw [show index R = 74 by unfold index; omega] at a b
  exact ⟨a,ok.long.champion_count 74 6,rival_member (by omega) 6,
    test.reaches (r:=6) (by decide) (by decide),b⟩

end Langton.Exclusion.Radius
