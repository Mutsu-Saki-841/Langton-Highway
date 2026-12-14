import MainJoint
import JointBandExact
import JointAllLists

/-! The radius intervals, unique minimizers for time, and exact
    locations of the two kinds of additional finite-window tie. -/

namespace Langton.Exclusion.Radius.Joint

theorem delay_interval {B R e : Nat} (win : TimeBest B R e) :
    ceiling B R = 1260*e + lowerError ↔
      ∃ K, 432 ≤ K ∧ B = 63*K+11 ∧ 20*K+4 ≤ R ∧
        R ≤ 141+2*((6912*K-332228)/624) :=
  detailed.delay_interval win

theorem delay_only {K R : Nat} (large : 432 ≤ K)
    (room : 20*K+4 ≤ R) (le : R ≤ Interval.lastTime K) :
    TimeBest (63*K+11) R (H K) ∧ ceiling (63*K+11) R = 1260*H K+lowerError ∧
      (∀ s p, timed (63*K+11) R s p (H K) ↔ DeepHit K s p) :=
  detailed.delay_only large room le

theorem lower_interval {B R r v : Nat} (lo : 5 ≤ r) (win : Optimum B R r v) :
    centre B R r = 1260*v + lowerError ↔
      ∃ K, 432 ≤ K ∧ B = 63*K+11 ∧ 20*K+4 ≤ R ∧ 1040*K+182 ≤ r ∧ R ≤ Interval.last K r :=
  detailed.interval lo win

theorem tie_rule (ordinary : Bool) {K R r : Nat} (large : 432 ≤ K) :
    Sharing ordinary K R r ↔ Interval.onGrid K R r ∧
      (if ordinary then Interval.six K R r else Interval.quick K R r) :=
  detailed.sharing ordinary large

theorem tie_start (ordinary : Bool) {K : Nat} (large : 432 ≤ K) :
    (∃ R r, Sharing ordinary K R r) ↔ (if ordinary then 442 else 460) ≤ K :=
  detailed.start ordinary large

theorem ordinary_series {K : Nat} (large : 442 ≤ K) :
    Sharing true K (Interval.sixRadius K) (Interval.sixWidth K) :=
  (tie_rule true (by omega)).mpr (Interval.six_family large)

theorem short_series {K : Nat} (large : 460 ≤ K) :
    Sharing false K (Interval.quickRadius K) (Interval.quickWidth K) :=
  (tie_rule false (by omega)).mpr (Interval.quick_family large)

theorem ordinary_minimum {K R r : Nat} (large : 432 ≤ K) (hit : Sharing true K R r) :
    442 ≤ K ∧ 8868 ≤ R ∧ 460012 ≤ r := by
  obtain ⟨mem,eq⟩ := (tie_rule true large).mp hit
  exact Interval.six_lower large mem.1 mem.2.1 eq

theorem short_minimum {K R r : Nat} (large : 432 ≤ K) (hit : Sharing false K R r) :
    460 ≤ K ∧ 43233 ≤ R ∧ 478603 ≤ r := by
  obtain ⟨mem,eq⟩ := (tie_rule false large).mp hit
  exact Interval.quick_lower large mem.2.2 mem.2.1 eq

theorem short_radius_example : Sharing false 460 43233 478719 :=
  (tie_rule false (by decide)).mpr Interval.first_examples.2.2.2.2

theorem paired {K R r : Nat} (large : 432 ≤ K)
    (hit : Sharing true K R r ∨ Sharing false K R r) (S : Nat) :
    (Sharing true K S r ∨ Sharing false K S r) ↔
      S = Interval.last K r ∨ S+1 = Interval.last K r :=
  detailed.last_pair large hit S

theorem never_triple {K R r : Nat} (large : 432 ≤ K)
    (hit : Sharing true K R r) : ¬ Sharing false K R r := by
  intro both
  have eq : Interval.six K R r := ((tie_rule true large).mp hit).2
  have ne : Interval.quick K R r := ((tie_rule false large).mp both).2
  exact Nat.ne_of_lt (Interval.six_case large eq).2 ne

theorem ordinary_windows {K : Nat} (large : 459 ≤ K) :
    (Interval.widths K).Nodup ∧ (Interval.widths K).length = Interval.count K ∧
      ∀ r, r ∈ Interval.widths K ↔ ∃ R, Sharing true K R r := by
  obtain ⟨clean,size,full⟩ := Interval.widths_complete large
  refine ⟨clean,size,?_⟩
  intro r
  simp only [full,tie_rule true (K:=K) (by omega)]
  rfl

theorem short_windows {K : Nat} (large : 460 ≤ K) :
    (Interval.quickWidths K).Nodup ∧ (Interval.quickWidths K).length = Interval.quickCount K ∧
      ∀ r, r ∈ Interval.quickWidths K ↔ ∃ R, Sharing false K R r := by
  obtain ⟨clean,size,full⟩ := Interval.quick_complete large
  refine ⟨clean,size,?_⟩
  intro r
  simp only [full,tie_rule false (K:=K) (by omega)]
  rfl

theorem all_windows {K : Nat} (large : 432 ≤ K) :
    (Interval.listed K).Nodup ∧ (Interval.listed K).length = Interval.totalCount K ∧
      ∀ r, r ∈ Interval.listed K ↔ ∃ ordinary R, Sharing ordinary K R r := by
  obtain ⟨clean,size,full⟩ := Interval.all_windows large
  refine ⟨clean,size,?_⟩
  intro r
  rw [full]
  constructor
  · rintro (⟨R,seen⟩|⟨R,seen⟩)
    · exact ⟨true,R,(tie_rule true large).mpr seen⟩
    · exact ⟨false,R,(tie_rule false large).mpr seen⟩
  · rintro ⟨ordinary,R,seen⟩
    cases ordinary with
    | true => exact Or.inl ⟨R,(tie_rule true large).mp seen⟩
    | false => exact Or.inr ⟨R,(tie_rule false large).mp seen⟩

end Langton.Exclusion.Radius.Joint
