import PlatformMath
import PlatformRegular
import JointClockLower

/-! The witnesses used here require the two original radius campaigns
    and a separate regular-ray campaign. No joint optimization table is
    an assumption. -/

namespace Langton.Exclusion.Radius.Joint.Platform
open Motif Curves

structure Checks : Prop where
  base : Evidence
  early : Early.Checked
  roots : Witnesses
  profiles : ShortProfiles
  curves : Curves.Certified

def shortShape (j : Fin 17) := decoded (Law.shortCode j).1
def shortAnchor (j : Fin 17) := (Law.shortCode j).2
def shortAt (j : Fin 17) := later (shortAnchor j)
def shortRoot (j : Fin 17) := shortTotal j 0

def shortValue (j : Fin 17) (k r : Nat) :=
  if r ≤ 104 then defects (Short.seed j 0) r (Short.E j 0) + k*rate r
  else Short.E j k - (shortLength j+104*k-(r-104))

def deepValue (j : Fin 10) (k r : Nat) := Law.price (j.val+k*10) r

def candidate (K : Nat) := Deep.boxAnchor (lowerWord (K-41))

theorem short_data (j : Fin 17) :
    shortShape j ∈ shapes4 ∧ 141 ≤ radius (shortAnchor j) ∧
    radius (shortAnchor j) ≤ 147 ∧ (shortAnchor j).1 ≤ 0 ∧ (shortAnchor j).2 ≤ 0 ∧
    shortRoot j ≤ 976 ∧
    sameSet (translates (shortShape j) (shortAnchor j)) (Law.shortShape j) = true := by
  refine ⟨decoded_ok ?_,?_⟩
  · revert j; decide +kernel
  · revert j; decide +kernel

theorem short_board (j : Fin 17) (k : Nat) :
    boardAt (shortShape j) (shortAt j k) = Short.seed j k := by
  rw [boardAt,shortAt,shift_seed,sameSet_seed (short_data j).2.2.2.2.2.2]
  exact Law.short_copy ..

theorem short_distance (j : Fin 17) (k : Nat) :
    radius (shortAt j k) = radius (shortAnchor j) + 2*k :=
  anchor_step (short_data j).2.2.2.1 (short_data j).2.2.2.2.1 k

theorem short_cost (j : Fin 17) (k : Nat) :
    Count 5 (Short.seed j k) (shortRoot j+k) := by
  have fee : Count 5 (Short.seed j k) (shortTotal j k) :=
    ⟨Short.E j k,fun u h => (five_exact _ _).trans (short_count j k u h)⟩
  rwa [show shortTotal j k = shortRoot j+k by unfold shortRoot shortTotal; omega] at fee

theorem short_bill (ok : ShortProfiles) (j : Fin 17) (k : Nat) {r : Nat} (lo : 5 ≤ r) :
    Count r (Short.seed j k) (shortValue j k r) := by
  have actual := count_at (Short.exact_all j k).1 r
  unfold shortValue
  split
  · rename_i hi
    rwa [←(profile ok j k).bills r lo hi]
  · have h := (profile ok j k).long (r:=r) (by omega)
    rwa [←h,Nat.add_sub_cancel]

theorem short_hit (ok : ShortProfiles) (j : Fin 17) (k : Nat) {B R r : Nat}
    (cost : shortRoot j+k ≤ B) (room : radius (shortAnchor j)+2*k ≤ R) (lo : 5 ≤ r) :
    Point B R r (shortShape j) (shortAt j k) (shortValue j k r) := by
  refine ⟨⟨(short_data j).1,by rwa [short_distance]⟩,⟨_,cost,?_⟩,?_⟩
  · rw [short_board]; exact short_cost j k
  · rw [short_board]; exact short_bill ok j k lo

theorem deep_cost (ok : Law.LongChecked) (a : Nat) :
    Count 5 (boardAt champion (Deep.boxAnchor a)) (Law.price a 5) := by
  rw [deep_at,←Law.price_exact ok]
  exact count_at (Deep.exact_all _).1 _

theorem placed (ok : Law.LongChecked) (a r : Nat) {B R : Nat}
    (cost : Law.price a 5 ≤ B) (room : 146+2*a ≤ R) :
    Point B R r champion (Deep.boxAnchor a) (Law.price a r) := by
  refine ⟨⟨decoded_ok (by decide),by rwa [deep_radius]⟩,⟨_,cost,deep_cost ok a⟩,?_⟩
  rw [deep_at,←Law.price_exact ok]
  exact count_at (Deep.exact_all _).1 _

theorem Checks.sixth (ok : Checks) {B R r k}
    (cost : 3823 ≤ B) (room : 140+2*k ≤ R) (late : 105 ≤ r) :
    Point B R r (decoded 0x597F) (later (-140,-123) k) (Y k r) := by
  have p : Placement R (decoded 0x597F) (later (-140,-123) k) := by
    refine ⟨decoded_ok (by decide),?_⟩
    rw [anchor_step (by decide) (by decide)]; exact room
  refine ⟨p,⟨3823,cost,(crowd_sound ok.roots 5 k).1⟩,?_⟩
  have actual := count_at (tails ok.curves true k) r
  rw [six ok.curves k late actual] at actual
  exact actual

theorem Checks.rapid (ok : Checks) {B R r k}
    (cost : 976+k ≤ B) (room : 141+2*k ≤ R) (late : 104 ≤ r) :
    Point B R r (decoded 0x6E3E) (later (-141,-122) k) (U k r) := by
  have pt := short_hit ok.profiles 6 k (r:=r) (B:=B) (R:=R) cost room (by omega)
  have fee := short_bill ok.profiles 6 k (r:=r) (by omega)
  rw [quick_value ok.profiles late fee] at pt
  exact pt

theorem Checks.window (ok : Checks) {B R r s p u}
    (pt : Point B R r s p u) : ∃ e, timed B R s p e ∧ u ≤ e := by
  obtain ⟨shape,paid,actual⟩ := pt
  obtain ⟨e,h⟩ := (ok.base.every shape.1 p).1
  exact ⟨e,⟨shape,paid,h⟩,by rw [actual.eq h.1]; exact length_le ..⟩

theorem time_window {B R r s p e} (pt : timed B R s p e) (wide : e+104 ≤ r) :
    Point B R r s p e := ⟨pt.1,pt.2.1,full_count pt.2.2 wide⟩

end Langton.Exclusion.Radius.Joint.Platform
