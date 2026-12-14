import MainJointBounds
import JointCurvesData
import JointClockData
import JointClockLower
import RadiusFive
import RadiusClock

/-! Full lower equality classification, including all ties, and
    the sharp delay law with both equality tests. -/

namespace Langton.Exclusion.Radius.Joint

theorem detailed : Detailed :=
  ⟨tests,RadiusFive_ok,Curves.tails_ok,Curves.fees_ok⟩

theorem verified : Clock.Verified := ⟨tests,RadiusClock_ok,Clock.disks_ok⟩

theorem lower_equality {B R r v} (lo : 5 ≤ r) (win : Optimum B R r v) :
    centre B R r = 1260*v + lowerError ↔ Bottom B R r :=
  detailed.equality lo win

theorem lower_winners {B R r K} (large : 432 ≤ K)
    (budget : B = 63*K+11) (room : 20*K+4 ≤ R) (late : 1040*K+182 ≤ r)
    (ordinary : Curves.Y (n R) r ≤ H K) (fast : U (m R) r ≤ H K) :
    Optimum B R r (H K) ∧ centre B R r = 1260*H K+lowerError ∧
      (∀ s p, Point B R r s p (H K) ↔ Catalogue K R r s p) :=
  detailed.on_grid large budget room late ordinary fast

theorem first_lower {B R r v} (lo : 5 ≤ r) (win : Optimum B R r v)
    (eq : centre B R r = 1260*v+lowerError) :
    27227 ≤ B ∧ 8644 ≤ R ∧ 449462 ≤ r :=
  detailed.first lo win eq

theorem lower_family {K r} (large : 432 ≤ K) (late : 1040*K+182 ≤ r) :
    Optimum (63*K+11) (20*K+4) r (H K) ∧
      centre (63*K+11) (20*K+4) r = 1260*H K+lowerError ∧
      (∀ s p, Point (63*K+11) (20*K+4) r s p (H K) ↔ DeepHit K s p) :=
  detailed.minimum large late

theorem sharp_lower :
    Optimum 27227 8644 449462 2827912 ∧
    centre 27227 8644 449462 = 1260*2827912+lowerError ∧
    (∀ s p, Point 27227 8644 449462 s p 2827912 ↔
        s = decoded 0x4238 ∧ p = (-7974,-7945)) :=
  detailed.sharp

theorem ordinary_tie :
    Optimum 27857 8868 460012 2897032 ∧
    centre 27857 8868 460012 = 1260*2897032+lowerError ∧
    (∀ s p, Point 27857 8868 460012 s p 2897032 ↔ DeepHit 442 s p ∨ SixHit 8868 s p) :=
  detailed.first_tie

theorem short_tie :
    Optimum 28991 43235 478603 3021448 ∧
    centre 28991 43235 478603 = 1260*3021448+lowerError ∧
    (∀ s p, Point 28991 43235 478603 s p 3021448 ↔ DeepHit 460 s p ∨ ShortHit 43235 s p) :=
  detailed.second_tie

theorem delay_law {B R e} (win : TimeBest B R e) :
    ceiling B R ≤ 1260*e + lowerError ∧ 1260*e ≤ Clock.error + ceiling B R ∧
    (ceiling B R = 1260*e + lowerError ↔ Clock.Bottom B R) ∧
    (1260*e = Clock.error + ceiling B R ↔ Clock.Top B R) :=
  ⟨tests.time_lower win,(verified.upper win).1,Clock.equality detailed win,(verified.upper win).2⟩

theorem delay_upper_winner {B R e s p} (high : Clock.Top B R)
    (win : TimeBest B R e) (pt : timed B R s p e) :
    s = decoded 0x0CA3 ∧ p = (20,-5) :=
  verified.unique high win pt

theorem delay_upper (B : Nat) (high : 8630 ≤ B) :
    TimeBest B 20 300655 ∧ 1260*300655 = Clock.error + ceiling B 20 := verified.sharp B high

theorem delay_lower_winners {K B R : Nat} (large : 432 ≤ K)
    (budget : B=63*K+11) (room : 20*K+4 ≤ R)
    (ordinary : Clock.Ytime R ≤ H K) (fast : Clock.Utime R ≤ H K) :
    TimeBest B R (H K) ∧ ceiling B R = 1260*H K+lowerError ∧
      (∀ s p, timed B R s p (H K) ↔ Clock.Catalogue K R s p) :=
  Clock.on_grid detailed large budget room ordinary fast

theorem delay_first {B R e} (win : TimeBest B R e)
    (eq : ceiling B R = 1260*e + lowerError) : 27227 ≤ B ∧ 8644 ≤ R :=
  Clock.first detailed win eq

theorem delay_lower :
    TimeBest 27227 8644 2827912 ∧ ceiling 27227 8644 = 1260*2827912+lowerError ∧
    (∀ s p, timed 27227 8644 s p 2827912 ↔
        s = decoded 0x4238 ∧ p = (-7974,-7945)) :=
  Clock.sharp detailed

theorem rate_time (B a d : Nat) : UniformTime B a d ↔ d*(52*slots B) ≤ a :=
  verified.optimal B a d

end Langton.Exclusion.Radius.Joint
