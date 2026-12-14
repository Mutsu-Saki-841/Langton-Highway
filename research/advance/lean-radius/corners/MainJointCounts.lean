import MainJointCorners
import CountCrown
import CountData

/-! The number of distinct maximizing shape-anchor pairs in the square
    model. Every listed rectangle attains the exact global maximum. -/

namespace Langton.Exclusion.Radius.Joint.Corner.Ties

theorem limits : Limits deck hints := ⟨complete.toFacts,mass_ok,lines_ok,exits_ok⟩

theorem ceiling {B R r n} (lo : 6 ≤ r) (hi : r ≤ 10)
    (pack : Crowd B R r n) : n ≤ (peak r).count :=
  limits.ceiling lo hi pack

theorem attain {r} (lo : 6 ≤ r) (hi : r ≤ 10) :
    Crowd (peak r).B₁ (peak r).R₁ r (peak r).count :=
  limits.attain lo hi

theorem record_cases {B R r} (lo : 6 ≤ r) (hi : r ≤ 10) :
    Crowd B R r (peak r).count ↔ inRange B R r :=
  limits.record_cases lo hi

theorem winners {B R r} (lo : 6 ≤ r) (hi : r ≤ 10) (zone : inRange B R r) :
    Optimum B R r (peak r).score ∧
    ∀ x : Entry, x ∈ recordList r ↔ Point B R r x.1 x.2 (peak r).score :=
  ⟨limits.hits lo hi zone,limits.recorded lo hi zone⟩

end Langton.Exclusion.Radius.Joint.Corner.Ties
