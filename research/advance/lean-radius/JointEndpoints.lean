import JointGrid

/-! Exact prices for the feasible endpoints used to detect the
    lower equality. No unknown maximizer is assumed to lie on them. -/

namespace Langton.Exclusion.Radius.Joint
open Curves Motif

theorem Detailed.five_hit (ok : Detailed) {B R r k}
    (cost : 1419 ≤ B) (room : 146+2*k ≤ R) (late : 104*k+6897 ≤ r) :
    Point B R r (decoded 0xD9CE) (later (-146,-117) k) (88399+520*k) := by
  have p : Placement R (decoded 0xD9CE) (later (-146,-117) k) := by
    refine ⟨decoded_ok (by decide),?_⟩
    rw [anchor_step (by decide) (by decide)]; exact room
  refine ⟨p,⟨1419,cost,(crowd_sound ok.basics.roots 4 k).1⟩,?_⟩
  have actual := count_at (tails ok.waves false k) r
  rw [five ok.waves k late actual] at actual
  exact actual

theorem Detailed.six_hit (ok : Detailed) {B R r k}
    (cost : 3823 ≤ B) (room : 140+2*k ≤ R) (late : 105 ≤ r) :
    Point B R r (decoded 0x597F) (later (-140,-123) k) (Y k r) := by
  have p : Placement R (decoded 0x597F) (later (-140,-123) k) := by
    refine ⟨decoded_ok (by decide),?_⟩
    rw [anchor_step (by decide) (by decide)]; exact room
  refine ⟨p,⟨3823,cost,(crowd_sound ok.basics.roots 5 k).1⟩,?_⟩
  have actual := count_at (tails ok.waves true k) r
  rw [six ok.waves k late actual] at actual
  exact actual

theorem quick_seed (k : Nat) :
    boardAt (decoded 0x6E3E) (later (-141,-122) k) = Short.seed 6 k := by
  rw [boardAt,shift_seed]
  have same : sameSet (translates (decoded 0x6E3E) (-141,-122)) (Law.shortShape 6) :=
    by decide +kernel
  rw [sameSet_seed same]
  exact Law.short_copy ..

theorem quick_value (ok : ShortProfiles) {r k v : Nat} (hi : 104 ≤ r)
    (obs : Count r (Short.seed 6 k) v) : v = U k r := by
  have h := (profile ok 6 k).long hi
  rw [←obs.eq (Short.exact_all _ _).1,Short.E,show (Short.row 6).e=49799 by decide,
    show shortLength 6=6302 by decide] at h
  unfold U; omega

theorem Detailed.quick_hit (ok : Detailed) {B R r k}
    (cost : 976+k ≤ B) (room : 141+2*k ≤ R) (late : 104 ≤ r) :
    Point B R r (decoded 0x6E3E) (later (-141,-122) k) (U k r) := by
  have p : Placement R (decoded 0x6E3E) (later (-141,-122) k) := by
    refine ⟨decoded_ok (by decide),?_⟩
    rw [anchor_step (by decide) (by decide)]; exact room
  have five : Count 5 (Short.seed 6 k) (976+k) :=
    ⟨Short.E 6 k,fun u h => (Motif.five_exact _ _).trans (Motif.short_count 6 k u h)⟩
  have actual := count_at (Short.exact_all 6 k).1 r
  rw [quick_value ok.basics.profiles late actual] at actual
  exact ⟨p,⟨976+k,cost,by rwa [quick_seed]⟩,by rwa [quick_seed]⟩

theorem deep_hit (ok : Law.LongChecked) {B R r v K} (grid : Grid B R r v K) :
    Point B R r champion (Deep.boxAnchor (lowerWord (K-41))) v := by
  unfold Grid at grid
  let a := lowerWord (K-41)
  have p : Placement R champion (Deep.boxAnchor a) :=
    ⟨decoded_ok (by decide),by rw [deep_radius]; unfold a lowerWord; omega⟩
  have paid (w : Nat) : Count w (boardAt champion (Deep.boxAnchor a)) (Law.price a w) := by
    rw [deep_at,←Law.price_exact ok]; exact count_at (Deep.exact_all _).1 _
  have actual := paid r
  rw [show Law.price a r=v by unfold a; rw [saturation4 _ (by omega)]; omega] at actual
  exact ⟨p,⟨_,by unfold a; rw [cost4]; omega,paid 5⟩,actual⟩

theorem Detailed.necessary (ok : Detailed) {B R r v K : Nat}
    (grid : Grid B R r v K) (win : Optimum B R r v) :
    432 ≤ K ∧ Y (n R) r ≤ v ∧ U (m R) r ≤ v ∧ 976+m R ≤ B := by
  have price := grid.start
  unfold Grid at grid
  have early : 61 ≤ K := by
    by_cases small : K < 61
    · have z := win.2 _ _ _ (ok.five_hit (k:=10*K-71) (by omega) (by omega) (by omega))
      omega
    omega
  have late := win.2 _ _ _ (ok.six_hit (k:=10*K-68) (by omega) (by omega) (by omega))
  have large : 432 ≤ K := by omega
  have six := win.2 _ _ _ (ok.six_hit (k:=n R) (by omega) (by unfold n; omega) (by omega))
  have cap : 976+m R ≤ B := by
    by_cases enough : 976+m R ≤ B
    · exact enough
    · have quick := win.2 _ _ _ (ok.quick_hit (k:=B-976) (by omega)
        (by unfold m at enough; omega) (by omega))
      unfold U at quick
      omega
  have fast := win.2 _ _ _ (ok.quick_hit (k:=m R) cap (by unfold m; omega) (by omega))
  exact ⟨large,six,fast,cap⟩

end Langton.Exclusion.Radius.Joint
