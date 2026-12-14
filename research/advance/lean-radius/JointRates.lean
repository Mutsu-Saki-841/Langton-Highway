import JointClockResults

/-! For fixed budget, the coefficient in the ordinary term is
    optimal even against arbitrary rational slopes and an arbitrary
    budget-dependent additive constant. -/

namespace Langton.Exclusion.Radius.Joint

theorem limited (B R : Nat) {r : Nat} (lo : 5 ≤ r) :
    centre B R r ≤ 1260*(220*B + slots B*min r (52*R)) := by
  have a := short_cap B R r
  have b := long_cap B R lo
  have c : x B R ≤ 2*B := Nat.min_le_left _ _
  have d : y B R ≤ 20*B := Nat.min_le_left _ _
  unfold centre delay; omega

theorem Tests.coord (ok : Tests) {B R r v} (lo : 5 ≤ r) (win : Optimum B R r v) :
    slots B*min r (52*R) ≤ v+159278 ∧
      v ≤ slots B*min r (52*R) + (220*B+300183) := by
  have high := (ok.upper lo win).1
  have low := ok.lower lo win
  have left := delay_le B R r
  have right := limited B R lo
  unfold delay at left
  unfold upperError at high
  unfold lowerError at low
  omega

theorem Clock.Verified.coord (ok : Clock.Verified) {B R e} (win : TimeBest B R e) :
    52*slots B*R ≤ e+159278 ∧ e ≤ 52*slots B*R + (220*B+293743) := by
  have high := (ok.upper win).1
  have low := ok.base.time_lower win
  have a := ceiling_delay B R
  have b : x B R ≤ 2*B := Nat.min_le_left _ _
  have c : y B R ≤ 20*B := Nat.min_le_left _ _
  unfold ceiling Clock.error at high
  unfold lowerError at low
  rw [Nat.mul_assoc]
  omega

def Uniform (B numerator denominator : Nat) :=
  ∃ C, ∀ R r, 5 ≤ r → ∀ v, Optimum B R r v →
    denominator*v ≤ numerator*min r (52*R) + C

def UniformTime (B numerator denominator : Nat) :=
  ∃ C, ∀ R e, TimeBest B R e → denominator*e ≤ numerator*R + C

theorem rate_sufficient {v t n d b k : Nat} (lim : d*b ≤ n)
    (price : v ≤ b*t + k) : d*v ≤ n*t + d*k := by
  have z := Nat.mul_le_mul_left d price
  rw [Nat.mul_add,←Nat.mul_assoc] at z
  exact Nat.le_trans z (Nat.add_le_add_right (Nat.mul_le_mul_right t lim) _)

theorem rate_needed {v t n d b C : Nat} (room : C+d*159278 < t)
    (cheap : d*v ≤ n*t + C) (price : b*t ≤ v+159278) : d*b ≤ n := by
  have z := Nat.mul_le_mul_left d price
  rw [Nat.mul_add,←Nat.mul_assoc] at z
  apply Nat.le_of_not_gt
  intro high
  have h := Nat.mul_le_mul_right t (show n+1 ≤ d*b by omega)
  rw [Nat.add_mul,Nat.one_mul] at h
  omega

theorem Tests.optimal (ok : Tests) (B a d : Nat) : Uniform B a d ↔ d*slots B ≤ a := by
  constructor
  · rintro ⟨C,h⟩
    let R := C+d*159278+1
    have large : 5 ≤ 52*R := by unfold R; omega
    obtain ⟨v,win⟩ := opt_exists ok.scope.area.base ok.base B R large
    exact rate_needed (by unfold R; omega) (h _ _ large v win) (ok.coord large win).1
  · intro bound
    exact ⟨d*(220*B+300183),fun R r lo v win =>
      rate_sufficient bound (ok.coord lo win).2⟩

theorem Clock.Verified.optimal (ok : Clock.Verified) (B a d : Nat) :
    UniformTime B a d ↔ d*(52*slots B) ≤ a := by
  constructor
  · rintro ⟨C,h⟩
    obtain ⟨e,win⟩ := ok.base.times B (C+d*159278+1)
    exact rate_needed (by omega) (h _ _ win) (ok.coord win).1
  · intro bound
    exact ⟨d*(220*B+293743),fun R e win => rate_sufficient bound (ok.coord win).2⟩

theorem Tests.physical (ok : Tests) (i : Fin 6) (k : Nat) :
    Placement (147+2*k) (decoded (mask i)) (later (anchor i) k) ∧
    Count 5 (crowd i k) (cost i) ∧
    (∃ e, Onset (crowd i k) e ∧ (i.val+1)*(104*k) ≤ e) := by
  have placed := places i k
  obtain ⟨paid,lower⟩ := crowd_sound ok.roots i k
  obtain ⟨e,entry⟩ := (ok.scope.area.base.every placed.1 (later (anchor i) k)).1
  have actual := full_count entry (r:=e+104+104*k) (by omega)
  have cap := lower _ _ actual
  rw [Nat.min_eq_right (by omega)] at cap
  exact ⟨placed,paid,e,entry,cap⟩

def Unbounded (B : Nat) :=
  ∀ C, ∃ s ∈ shapes4, ∃ p f e, f ≤ B ∧ Count 5 (boardAt s p) f ∧
    Onset (boardAt s p) e ∧ C < e

theorem Tests.unbounded (ok : Tests) (B : Nat) : Unbounded B ↔ 199 ≤ B := by
  constructor
  · intro grows
    apply Nat.le_of_not_gt
    intro low
    obtain ⟨s,mem,p,f,e,h,cost,time,late⟩ := grows (220*B+300183)
    have hit : timed B (radius p) s p e := ⟨⟨mem,Nat.le_refl _⟩,⟨_,h,cost⟩,time⟩
    have cap := ok.delay_cap hit
    rw [ceiling,(slots_zero B).mpr low,Nat.zero_mul] at cap
    unfold x y upperError at cap
    omega
  · intro budget C
    obtain ⟨placed,charge,e,time,large⟩ := ok.physical 0 (C+1)
    refine ⟨_,placed.1,_,199,e,budget,charge,time,?_⟩
    change 1 * (104 * (C+1)) ≤ e at large
    omega

end Langton.Exclusion.Radius.Joint
