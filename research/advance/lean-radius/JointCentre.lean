import JointWitness
import JointShort
import PlusRemainder
import PlusBases

/-! At most B failures of width 5 and a square of anchor radius R.
    The centre is multiplied by lcm(2,20,63)=1260. All minima and
    maxima in these formulas are exact, with no integer rounding. -/

namespace Langton.Exclusion.Radius.Joint

def x (B R : Nat) := min (2*B) R
def y (B R : Nat) := min (20*B) (63*R)

def short (B R r : Nat) := 630 * (rate r * x B R + min (2*r) (104*x B R))
def long (B R r : Nat) := Plus.growth r * y B R + 4*min (1260*r) (1040*y B R)
def delay (B R r : Nat) := 1260 * (slots B * min r (52*R))
def centre (B R r : Nat) := max (short B R r) (max (long B R r) (delay B R r))
abbrev upperError : Nat := 63*6003676
abbrev lowerError : Nat := 180*1114952

def Point (B R r : Nat) (s : Shape) (p : Site) (v : Nat) : Prop :=
  Placement R s p ∧ (∃ f ≤ B, Count 5 (boardAt s p) f) ∧ Count r (boardAt s p) v

def Optimum (B R r v : Nat) : Prop :=
  (∃ s p, Point B R r s p v) ∧ ∀ s p u, Point B R r s p u → u ≤ v

theorem Optimum.unique {B R r u v} (h : Optimum B R r u) (g : Optimum B R r v) : u=v := by
  obtain ⟨s,p,e⟩ := h.1
  obtain ⟨t,q,f⟩ := g.1
  exact Nat.le_antisymm (g.2 s p _ e) (h.2 t q _ f)

structure Tests : Prop where
  scope : Scope
  bounds : Plus.Bounds
  families : Plus.Families
  hot : Cost.HotRuns
  base : cheap
  roots : Witnesses
  profiles : ShortProfiles

theorem opt_exists (ok : Evidence) (base : cheap) (B R : Nat) {r : Nat} (lo : 5 ≤ r) :
    ∃ v, Optimum B R r v := by
  have bounded (b : Nat) (upper : ∀ s p u, Point B R r s p u → u ≤ b) :
      ∃ v, Optimum B R r v := by
    induction b with
    | zero =>
      have z := free base
      obtain ⟨v,h⟩ := (ok.every z.1.1 (0,0)).2 r
      have pt : Point B R r (decoded 0x21EF) (0,0) v :=
        ⟨⟨z.1.1,Nat.zero_le _⟩,⟨0,Nat.zero_le _,z.2⟩,h⟩
      exact ⟨v,⟨_,_,pt⟩,fun s p u value => Nat.le_trans (upper s p u value) (Nat.zero_le _)⟩
    | succ b ih =>
      by_cases found : ∃ s p, Point B R r s p (b+1)
      · exact ⟨b+1,found,upper⟩
      apply ih
      intro s p u h
      have := upper s p u h
      by_cases last : u=b+1
      · exact False.elim (found ⟨s,p,last ▸ h⟩)
      · omega
  obtain ⟨w,m⟩ := Plus.maximum_exists (R:=R) ok lo
  exact bounded w (fun s p u h => m.2 s p h.1 u h.2.2)

theorem short_le (B R r : Nat) : short B R r ≤ centre B R r := Nat.le_max_left _ _
theorem long_le (B R r : Nat) : long B R r ≤ centre B R r :=
  Nat.le_trans (Nat.le_max_left _ _) (Nat.le_max_right _ _)
theorem delay_le (B R r : Nat) : delay B R r ≤ centre B R r :=
  Nat.le_trans (Nat.le_max_right _ _) (Nat.le_max_right _ _)

theorem slots_le (B : Nat) : slots B ≤ 6 := by
  unfold slots
  repeat' first | omega | split

theorem slots_mono {a b : Nat} (h : a ≤ b) : slots a ≤ slots b := by
  unfold slots
  repeat' first | omega | split

theorem slots_zero (B : Nat) : slots B = 0 ↔ B < 199 := by
  unfold slots
  repeat' first | omega | split

theorem growth_le {r : Nat} (lo : 5 ≤ r) : Plus.growth r ≤ 2752 := by
  by_cases hi : r ≤ 104
  · rw [Plus.growth_short hi]; exact (Plus.core_bounds lo hi).1
  · rw [Plus.growth_wide (by omega)]; decide

theorem long_cap (B R : Nat) {r : Nat} (lo : 5 ≤ r) : long B R r ≤ 6912*y B R := by
  have := Nat.mul_le_mul_right (y B R) (growth_le lo)
  unfold long
  omega

theorem short_cap (B R r : Nat) : short B R r ≤ 630*220*x B R := by
  have := Nat.mul_le_mul_right (x B R) (rate_le r)
  unfold short
  omega

theorem covered {B R u : Nat} (le : 63*u ≤ y B R) (r : Nat) :
    63*Plus.centre u r ≤ long B R r := by
  have a := Nat.mul_le_mul_left (Plus.growth r) le
  rw [Nat.mul_left_comm] at a
  unfold long Plus.centre
  omega

theorem obstacle_cost (runs : Cost.HotRuns) :
    Count 5 (boardAt (decoded 0xB2F3) (-92,-75)) 8605 := by
  have mem : (Law.rival6,8605,173750) ∈ Cost.hot := by decide
  obtain ⟨_,_,_,_,t,_,vals⟩ := Cost.hot_values runs mem
  exact ⟨t,fun n h => (vals.2.2 n h).1⟩

end Langton.Exclusion.Radius.Joint
