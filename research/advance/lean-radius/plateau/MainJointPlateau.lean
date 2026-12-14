import PlatformBudget
import PlatformClock
import PlatformFits
import PlatformData
import JointData
import JointCurvesData
import MainRadiusPlus
import RadiusPlateau

/-! Closed results for the natural cost blocks, the eleven time
    endpoints, and the small set of sufficient rectangles for scores.
    The sharp rectangle theorem is a separate extension. -/

namespace Langton.Exclusion.Radius.Joint.Platform
open Curves

theorem checked : Checks :=
  ⟨evidence, RadiusPlateau_ok, witnesses_ok, shortProfiles_ok, Curves.tails_ok, Curves.fees_ok⟩

theorem prices : Prices := prices_ok

theorem clock_exact {K B R} (budget : Block K B) :
    TimeBest B R (H K) ↔ firstRadius K ≤ R ∧ R ≤ Interval.lastTime K := by
  constructor
  · intro best
    exact (checked.clock budget best).1.mp rfl
  · rintro ⟨room,before⟩
    exact (checked.time_left budget room before).1

theorem clock_winners {K B R} (budget : Block K B)
    (room : firstRadius K ≤ R) (before : R ≤ Interval.lastTime K) :
    TimeBest B R (H K) ∧ ∀ s p, timed B R s p (H K) ↔ DeepHit K s p :=
  checked.time_left budget room before

theorem clock_beyond {K B R} (budget : Block K B)
    (after : Interval.lastTime K < R) :
    TimeBest B R (Clock.Ytime R) ∧ ∀ s p, timed B R s p (Clock.Ytime R) ↔ SixHit R s p :=
  checked.time_right budget after

theorem previous :
    firstRadius 120 = 1734 ∧ H 120 = 671368 ∧
    ∀ B, 7509 ≤ B → timed B 1734 (decoded 0x597F) (-1734,-1717) 671484 :=
  checked.previous

theorem triple {K B R r} (budget : Block K B)
    (room : firstRadius K ≤ R) (late : firstWidth K ≤ r) (funds : 976+m R ≤ B) :
    Optimum B R r (max (H K) (max (Y (n R) r) (U (m R) r))) :=
  checked.three budget room late funds

theorem segment {K B R r} (budget : Block K B) (late : firstWidth K ≤ r) :
    Optimum B R r (H K) ↔ firstRadius K ≤ R ∧ R ≤ Interval.last K r :=
  checked.shelf budget late

theorem placements {K B R r} (budget : Block K B)
    (room : firstRadius K ≤ R) (late : firstWidth K ≤ r) (limit : R ≤ Interval.last K r) :
    Optimum B R r (H K) ∧ ∀ s p, Point B R r s p (H K) ↔ Catalogue K R r s p :=
  checked.on_shelf budget room late limit

theorem required_width {K B R r} (budget : Block K B)
    (room : firstRadius K ≤ R) (before : R ≤ Interval.lastTime K) :
    Optimum B R r (H K) ↔ firstWidth K ≤ r :=
  checked.width budget room before

theorem required_cost {K B R} (large : 121 ≤ K)
    (room : firstRadius K+20 ≤ R) (before : R ≤ Interval.lastTime K) :
    (TimeBest B R (H K) ↔ 63*K-51 ≤ B ∧ B ≤ 63*K+11) ∧
    ∀ r, firstWidth K ≤ r →
      (Optimum B R r (H K) ↔ 63*K-51 ≤ B ∧ B ≤ 63*K+11) :=
  checked.budget large room before

theorem time_values {B R e} (cost : 3823 ≤ B) (room : 1396 ≤ R) :
    TimeBest B R e ↔ Best (times B R) e :=
  checked.time_values cost room

theorem time_winners {B R e} (cost : 3823 ≤ B) (room : 1396 ≤ R)
    (best : TimeBest B R e) (s : Shape) (p : Site) :
    timed B R s p e ↔ TimeList B R s p e :=
  checked.time_list cost room best s p

theorem window_values {B R r v} (zone : Values B R r) :
    Optimum B R r v ↔ Best (scores B R r) v :=
  checked.full_values prices Plus.certified zone

theorem window_winners {B R r v} (zone : Whole B R r)
    (best : Optimum B R r v) (s : Shape) (p : Site) :
    Point B R r s p v ↔ Listed B R r s p v :=
  checked.full_winners prices Plus.certified zone best s p

end Langton.Exclusion.Radius.Joint.Platform
