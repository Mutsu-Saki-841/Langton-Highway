import PlusFloor
import PlusUpper

/-! Sharp simultaneous bounds and equality cases. The constants
    are stated in twentieths. Nothing is rounded down. -/

namespace Langton.Exclusion.Radius.Plus

def Top (R r : Nat) : Prop := R = 92 ∧ IntervalOfEquality r

structure Bounds : Prop where
  scope : Extended
  short : Rivals
  unit : unitCase
  zero : ZeroChecks
  times : Cost.HotTimes
  obstacle : rivalTest

theorem Bounds.pointwise (ok : Bounds) {R r u : Nat} {s : Shape} {p : Site}
    (mem : Placement R s p) (lo : 5 ≤ r) (price : Count r (boardAt s p) u) :
    20*u ≤ 6003676 + centre R r ∧
      (20*u = 6003676 + centre R r ↔
        Top R r ∧ s = decoded 0xB2F3 ∧ p = (-92,-75)) := by
  by_cases key : s = decoded 0xB2F3 ∧ p = (-92,-75) ∧ 22 ≤ r
  · obtain ⟨rfl,rfl,positive⟩ := key
    have size : 92 ≤ R := mem.2
    have check := (measure ok.obstacle).bound (target_onset ok.times) positive price
    by_cases h : R=92
    · subst R
      simpa only [Top,true_and,and_true] using check
    · have strict := centre_strict positive (show 92 < R by omega)
      unfold Top
      omega
  · have strict := (ok.scope.strict_except mem lo price).resolve_right key
    refine ⟨Nat.le_of_lt strict,iff_of_false (Nat.ne_of_lt strict) ?_⟩
    rintro ⟨⟨_,a,_⟩,same,here⟩
    exact key ⟨same,here,by omega⟩

theorem Bounds.upper (ok : Bounds) {R r v : Nat}
    (lo : 5 ≤ r) (win : Maximum R (Count r) v) :
    20*v ≤ 6003676 + centre R r ∧
      (20*v = 6003676 + centre R r ↔ Top R r) := by
  obtain ⟨s,p,mem,actual⟩ := win.1
  obtain ⟨le,eq⟩ := ok.pointwise mem lo actual
  refine ⟨le,fun same => (eq.mp same).1,?_⟩
  intro high
  have placement : Placement R (decoded 0xB2F3) (-92,-75) :=
    ⟨decoded_ok (by decide),by rw [high.1]; decide⟩
  obtain ⟨u,h⟩ := (ok.scope.base.every placement.1 (-92,-75)).2 r
  have reaches := (ok.pointwise placement lo h).2.mpr ⟨high,rfl,rfl⟩
  have := win.2 _ _ placement _ h
  omega

theorem Bounds.top_unique (ok : Bounds) {R r v : Nat}
    (high : Top R r) (win : Maximum R (Count r) v) :
    UniqueAt R (Count r) v (decoded 0xB2F3) (-92,-75) := by
  have lo : 5 ≤ r := Nat.le_trans (by decide) high.2.1
  have eq := (ok.upper lo win).2.mpr high
  obtain ⟨s,p,mem,h⟩ := win.1
  obtain ⟨_,rfl,rfl⟩ := (ok.pointwise mem lo h).2.mp eq
  refine ⟨mem,h,?_⟩
  intro t b placed different u price
  have cap := win.2 _ _ placed _ price
  by_cases same : u=v
  · subst u
    exact False.elim (different ((ok.pointwise placed lo price).2.mp eq).2)
  · omega

theorem Bounds.positive (ok : Bounds) {R r v : Nat} (pos : 1 ≤ R)
    (lo : 5 ≤ r) (win : Maximum R (Count r) v) :
    67911 + centre R r ≤ 20*v ∧ 20*v ≤ 6003676 + centre R r ∧
    (67911 + centre R r = 20*v ↔ Bottom R r) ∧
    (20*v = 6003676 + centre R r ↔ Top R r) := by
  obtain ⟨lower,bottom⟩ := floor_pos ok.scope.base ok.short ok.unit pos lo win
  obtain ⟨upper,top⟩ := ok.upper lo win
  exact ⟨lower,upper,bottom,top⟩

theorem Bounds.all (ok : Bounds) {R r v : Nat} (lo : 5 ≤ r) (win : Maximum R (Count r) v) :
    60240 + centre R r ≤ 20*v ∧ 20*v ≤ 6003676 + centre R r ∧
    (60240 + centre R r = 20*v ↔ R=0 ∧ r=5) ∧
    (20*v = 6003676 + centre R r ↔ Top R r) := by
  obtain ⟨lower,bottom⟩ := floor_all ok.scope.base ok.short ok.unit ok.zero lo win
  obtain ⟨upper,top⟩ := ok.upper lo win
  exact ⟨lower,upper,bottom,top⟩

theorem Bounds.sharp (ok : Bounds) :
    (∃ v, Maximum 0 (Count 5) v ∧ 60240 + centre 0 5 = 20*v) ∧
    (∃ v, Maximum 1663 (Count 5) v ∧ 67911 + centre 1663 5 = 20*v) ∧
    (∃ v, Maximum 92 (Count 100) v ∧ 20*v = 6003676 + centre 92 100) := by
  obtain ⟨a,zero⟩ := maximum_exists ok.scope.base (R:=0) (r:=5) (by decide)
  obtain ⟨b,small⟩ := maximum_exists ok.scope.base (R:=1663) (r:=5) (by decide)
  obtain ⟨c,large⟩ := maximum_exists ok.scope.base (R:=92) (r:=100) (by decide)
  exact ⟨⟨a,zero,(ok.all (by decide) zero).2.2.1.mpr ⟨rfl,rfl⟩⟩,
    ⟨b,small,(ok.positive (by decide) (by decide) small).2.2.1.mpr ⟨rfl,by decide,rfl⟩⟩,
    ⟨c,large,(ok.upper (by decide) large).2.mpr ⟨rfl,by decide,by decide⟩⟩⟩

end Langton.Exclusion.Radius.Plus
