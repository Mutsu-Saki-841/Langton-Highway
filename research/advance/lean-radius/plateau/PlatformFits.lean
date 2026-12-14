import PlatformRule
import PlusBudget

/-! On the remaining low-budget region, the unrestricted affine
    maximizer fits as soon as R ≥ 2B−425. This optional extension
    uses the two extra Plus campaigns. -/

namespace Langton.Exclusion.Radius.Joint.Platform

def Fits (B R r : Nat) := 3823 ≤ B ∧ 6 ≤ r ∧ r ≤ 10 ∧ 2*B ≤ R+425
def Whole (B R r : Nat) := Region B R r ∨ Fits B R r
def Values (B R r : Nat) := ValueRegion B R r ∨ Fits B R r

theorem Fits.minimum {B R r} (h : Fits B R r) :
    3823 ≤ B ∧ 1664 ≤ R ∧ 5 ≤ r := by unfold Fits at h; omega

theorem Fits.coordinates {B R r} (h : Fits B R r) :
    shortAt 4 (B-285) = (425-2*(B:Int),454-2*(B:Int)) ∧
    radius (shortAt 4 (B-285)) ≤ R := by
  unfold Fits at h
  constructor
  · rw [shortAt,show shortAnchor 4=(-145,-116) by decide]
    apply Prod.ext <;> simp only [later] <;> omega
  · rw [short_distance,show radius (shortAnchor 4)=145 by decide]
    omega

theorem Fits.reach (book : Plus.Certified) (checked : ShortProfiles) {B R r s p v}
    (h : Fits B R r) (pt : Point B R r s p v) : Reached B R r s p v := by
  have info := h
  obtain ⟨cost,lo,hi,space⟩ := info
  have late : Plus.changeover false r ≤ B := by
    change Menu.atMostStart r ≤ B
    unfold Menu.atMostStart
    repeat' first | omega | split
  have query := book.affine_law false lo hi late
  let a := (425-2*(B:Int),454-2*(B:Int))
  have form : ShortPlace (decoded 0x453A) a :=
    ⟨4,B-285,rfl,h.coordinates.1.symm⟩
  have paid : Plus.Point false r B s p v := by
    obtain ⟨⟨shape,_⟩,⟨f,cheap,bill⟩,score⟩ := pt
    exact ⟨shape,⟨f,cheap,bill⟩,score⟩
  have limit := query.1.2 s p v paid
  by_cases hit : v=Menu.affine r B
  · subst v
    obtain ⟨rfl,whereAt⟩ := (query.2 s p).mp ⟨_,query.1,paid⟩
    exact lift_short checked (by omega) pt (whereAt.symm ▸ form)
  · obtain ⟨u,win,shape,⟨f,cheap,bill⟩,score⟩ := (query.2 (decoded 0x453A) a).mpr ⟨rfl,rfl⟩
    have inside : radius a ≤ R := by
      change radius (425-2*(B:Int),454-2*(B:Int)) ≤ R
      rw [←h.coordinates.1]; exact h.coordinates.2
    have active : Point B R r (decoded 0x453A) a u :=
      ⟨⟨shape,inside⟩,⟨f,cheap,bill⟩,score⟩
    have good := lift_short checked (by omega) active form
    have eq := win.unique query.1
    exact lower_offer good (by omega) s p

theorem Checks.full_values (ok : Checks) (data : Prices) (book : Plus.Certified)
    {B R r v} (zone : Values B R r) : Optimum B R r v ↔ Best (scores B R r) v := by
  rcases zone with small|range
  · exact ok.values data small
  obtain ⟨paid,space,lo⟩ := range.minimum
  constructor
  · rintro ⟨⟨s,p,pt⟩,best⟩
    have far (u : Nat) (h : u ∈ scores B R r) : u ≤ v := by
      obtain ⟨t,q,actual⟩ := ok.indexed paid space lo h
      exact best _ _ _ actual
    obtain ⟨u,mem,high⟩ := (Fits.reach book ok.profiles range pt).under
    have eq := Nat.le_antisymm (far _ mem) high
    exact ⟨eq ▸ mem,far⟩
  · rintro ⟨hit,le⟩
    refine ⟨ok.indexed paid space lo hit,?_⟩
    intro s p u pt
    obtain ⟨z,h,low⟩ := (Fits.reach book ok.profiles range pt).under
    exact Nat.le_trans low (le _ h)

theorem Checks.full_winners (ok : Checks) (data : Prices) (book : Plus.Certified)
    {B R r v} (zone : Whole B R r) (best : Optimum B R r v) (s : Shape) (p : Site) :
    Point B R r s p v ↔ Listed B R r s p v := by
  rcases zone with small|range
  · exact ok.winners data small best s p
  obtain ⟨paid,space,lo⟩ := range.minimum
  constructor
  · intro pt
    rcases Fits.reach book ok.profiles range pt with done|⟨u,member,lt⟩
    · exact done
    · have top := ((ok.full_values data book (Or.inr range)).mp best).2 _ member
      omega
  · exact ok.realized paid space lo

theorem all_corners {B R r : Nat} (lo : 5 ≤ r) :
    ((8717 ≤ B ∧ 1664 ≤ R) ∨ (8631 ≤ B ∧ 8887 ≤ R)) → Whole B R r := by
  unfold Whole Region Fits; omega

theorem value_corners {B R r : Nat} (lo : 5 ≤ r) :
    ((8717 ≤ B ∧ 1664 ≤ R) ∨ (8631 ≤ B ∧ 8885 ≤ R) ∨ (3823 ≤ B ∧ 15449 ≤ R)) →
      Values B R r := by
  unfold Values ValueRegion Region Fits; omega

end Langton.Exclusion.Radius.Joint.Platform
