import JointOffers

/-! Sharp lower bound. The rounding uses y=min(20B,63R) rather
    than a floored budget. The strict test y>20·2531 matters when
    the radius term lies between two multiples of 20. -/

namespace Langton.Exclusion.Radius.Joint
open Law Factor Motif

def Grid (B R r v K : Nat) :=
  41 ≤ K ∧ B = 63*K+11 ∧ 20*K+4 ≤ R ∧ 1040*K+182 ≤ r ∧ v+158072 = 6912*K

def lowerWord (q : Nat) := 4+q*10

theorem cost4 (q : Nat) : price (lowerWord q) 5 = 2532+q*63 := by
  rw [lowerWord,price_narrow _ (by decide) (by decide),value_step]
  rfl

theorem late4 (q : Nat) {r : Nat} (hi : 104 ≤ r) :
    price (lowerWord q) r + 4*(1040*q+6982-r) ≥ 125320+6912*q := by
  rw [lowerWord,price_wide _ hi,time_step,show time 4=125320 by decide,retained]
  simp only [mass_step,show mass 4 1 = 6878 by decide,show mass 4 2 = 6318 by decide,
    show mass 4 3 = 5542 by decide,show mass 4 4 = 6302 by decide,
    show mass 4 5 = 0 by decide,show increment 1 = 1040 by decide,
    show increment 2 = 1040 by decide,show increment 3 = 1040 by decide,
    show increment 4 = 1040 by decide,show increment 5 = 0 by decide]
  omega

theorem saturation4 (q : Nat) {r : Nat} (hi : 1040*q+6982 ≤ r) :
    price (lowerWord q) r = 125320 + 6912*q := by
  have low := late4 q (r:=r) (by omega)
  have high : price (lowerWord q) r ≤ time (lowerWord q) :=
    by rw [price_wide _ (by omega)]; exact Nat.sub_le ..
  rw [show time (lowerWord q) = 125320 + 6912*q by
    rw [lowerWord,time_step,show time 4=125320 by decide]; omega] at high
  omega

theorem lower_offer (ok : Law.LongChecked) {B R r v q}
    (win : Optimum B R r v) (room : 50620 + 1260*q < y B R) :
    price (lowerWord q) r ≤ v := by
  unfold y at room
  have hit : Placement R champion (Deep.boxAnchor (lowerWord q)) :=
    ⟨decoded_ok (by decide),by rw [deep_radius,lowerWord]; omega⟩
  have bill (a : Nat) : Count a (boardAt champion (Deep.boxAnchor (lowerWord q)))
      (price (lowerWord q) a) := by
    rw [deep_at,←price_exact ok]
    exact count_at (Deep.exact_all _).1 _
  exact win.2 _ _ _ ⟨hit,⟨_,by rw [cost4]; omega,bill 5⟩,bill r⟩

theorem short_width {B R r v q : Nat} (lo : 5 ≤ r) (hi : r < 104)
    (room : y B R ≤ 51880+1260*q) (bound : price (lowerWord q) r ≤ v) :
    long B R r < 1260*v + lowerError := by
  rw [lowerWord,price_narrow _ lo (by omega),value_step] at bound
  have h := Nat.mul_le_mul_left (gain r) room
  rw [Nat.mul_add,Nat.mul_left_comm,Nat.mul_comm (gain r) q] at h
  have upper := (Plus.core_bounds lo (by omega)).1
  rw [long,Plus.growth_short (by omega)]
  unfold lowerError
  omega

theorem long_width {B R r v q : Nat} (hi : 104 ≤ r)
    (enough : 50620+1260*q < y B R) (room : y B R ≤ 51880+1260*q)
    (bound : price (lowerWord q) r ≤ v) :
    long B R r < 1260*v + lowerError ∨
      (long B R r = 1260*v + lowerError ∧ Grid B R r v (q+41)) := by
  have low := late4 q hi
  rw [long,Plus.growth_wide hi]
  unfold lowerError
  by_cases saturated : 1040*y B R ≤ 1260*r
  · have clear : 1040*q+6982 ≤ r := by omega
    rw [saturation4 _ clear] at bound
    by_cases a : y B R = 51880+1260*q
    · by_cases b : v = 125320+6912*q
      · right
        refine ⟨by omega,?_⟩
        unfold y at a saturated
        unfold Grid
        omega
      · left; omega
    · left; omega
  · left; omega

theorem Tests.lower_cases (ok : Tests) {B R r v} (lo : 5 ≤ r) (win : Optimum B R r v) :
    centre B R r < 1260*v + lowerError ∨
      (centre B R r = 1260*v + lowerError ∧ ∃ K, Grid B R r v K) := by
  have lowShort := ok.short_lower lo win
  have lowDelay := ok.delay_lower win
  unfold centre
  by_cases small : y B R ≤ 50620
  · have h := ok.medium win lo small
    left; omega
  let q := (y B R-50621)/1260
  have enough : 50620+1260*q < y B R := by unfold q; omega
  have room : y B R ≤ 51880+1260*q := by unfold q; omega
  have paid := lower_offer ok.scope.area.base.long win enough
  by_cases narrow : r < 104
  · have h := short_width lo narrow room paid
    left; omega
  rcases long_width (by omega) enough room paid with small|⟨eq,h⟩
  · left; omega
  exact Or.inr ⟨by omega,_,h⟩

theorem Tests.lower (ok : Tests) {B R r v} (lo : 5 ≤ r) (win : Optimum B R r v) :
    centre B R r ≤ 1260*v + lowerError := by
  rcases ok.lower_cases lo win with h|⟨h,_⟩ <;> omega

end Langton.Exclusion.Radius.Joint
