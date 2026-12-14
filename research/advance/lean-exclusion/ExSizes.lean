import ExDomain

/-! Sharp side length, area, and unrestricted mass within a four by four
    square. All geometry refers to actual sites, not an encoding bound. -/

namespace Langton.Exclusion

set_option maxHeartbeats 2000000 in
theorem catalogue_geometry : ∀ s ∈ named,
    s.Nodup ∧ 5 ≤ s.length ∧
    (s.length = 5 → s = decoded 0x9602 ∨ s = decoded 0x4238) ∧
    (∃ a ∈ s, a.1 = 0) ∧ (∃ b ∈ s, b.2 = 0) ∧
    (∃ c ∈ s, 2 ≤ c.1) ∧ (∃ d ∈ s, d.2 = 3) ∧
    (s = decoded 0x1176 ∨ s = decoded 0x1437 ∨ ∃ c ∈ s, c.1 = 3) := by
  decide

theorem geometry_lower {s : Shape} (known : Listed s) {b : Site} {w h : Int}
    (rect : InRectangle (seed s) b w h) :
    3 ≤ w ∧ 4 ≤ h ∧ 12 ≤ w*h ∧
      (w*h = 12 → Equivalent s (decoded 0x1176) ∨ Equivalent s (decoded 0x1437)) := by
  obtain ⟨t,mem,p,eq⟩ := known
  obtain ⟨_,_,_,⟨u,hu,x⟩,⟨v,hv,y⟩,⟨q,hq,x2⟩,⟨r,hr,y3⟩,last⟩ :=
    catalogue_geometry _ mem
  have inBox (a : Site) (ha : a ∈ t) :
      b.1 ≤ p.1+a.1 ∧ p.1+a.1 < b.1+w ∧ b.2 ≤ p.2+a.2 ∧ p.2+a.2 < b.2+h := by
    apply rect (plus p a)
    rw [eq]
    exact List.contains_iff_mem.mpr (List.mem_map.mpr ⟨a,ha,rfl⟩)
  have ax := inBox _ hu
  have ay := inBox _ hv
  have sx := inBox _ hq
  have sy := inBox _ hr
  have hw : 3 ≤ w := by omega
  have hh : 4 ≤ h := by omega
  have le := Int.mul_le_mul_of_nonneg_left hh (by omega : 0 ≤ w)
  refine ⟨hw,hh,by omega,?_⟩
  intro area
  rcases last with rfl | rfl | ⟨a,ha,hx⟩
  · exact Or.inl ⟨p,eq⟩
  · exact Or.inr ⟨p,eq⟩
  · have := inBox _ ha
    omega

theorem amount_lower {s : Shape} (known : Listed s) {m : Nat}
    (few : AtMost (seed s) m) :
    5 ≤ m ∧ (m = 5 → Equivalent s (decoded 0x9602) ∨ Equivalent s (decoded 0x4238)) := by
  obtain ⟨t,mem,p,eq⟩ := known
  obtain ⟨unique,min,rare,_⟩ := catalogue_geometry _ mem
  obtain ⟨a,_,hi,supp⟩ := few
  have nt : (translates t p).Nodup := by
    apply List.pairwise_map.mpr
    apply unique.imp
    exact fun ne same => ne ((Guide.plus_inj _ _ _).mp same)
  have sub : translates t p ⊆ a := by
    intro q hq
    apply (supp q).mp
    rw [eq]
    exact List.contains_iff_mem.mpr hq
  have len := length_subset nt sub
  rw [translates,List.length_map] at len
  refine ⟨by omega,?_⟩
  intro small
  rcases rare (by omega) with rfl | rfl
  · exact Or.inl ⟨_,eq⟩
  · exact Or.inr ⟨_,eq⟩

theorem enlarge {s : State} {b : Site} {w h w' h' : Int}
    (box : InRectangle s b w h) (x : w ≤ w') (y : h ≤ h') : InRectangle s b w' h' := by
  intro p hp
  have := box _ hp
  omega

def enclosed (s : Shape) (w h : Int) : Bool :=
  s.all (fun p => decide (0 ≤ p.1 ∧ p.1 < w ∧ 0 ≤ p.2 ∧ p.2 < h))

theorem rect_of_enclosed {s : Shape} {w h : Int} (ok : enclosed s w h) :
    InRectangle (seed s) (0,0) w h := by
  intro p hp
  have t := of_decide_eq_true (List.all_eq_true.mp ok _ (seed_support hp))
  simpa using t

theorem positive_shape {s : Shape} (h : s ∈ named) : Listed s := by
  refine ⟨s,h,(0,0),?_⟩
  have eq : plus (0,0) = id := by funext x; simp [plus]
  simp [translates,eq]

theorem area_witnesses (r : Nat) (hr : 5 ≤ r) :
    ∀ m ∈ [0x1176,0x1437], InRectangle (seed (decoded m)) (0,0) 3 4 ∧
      Unbounded (decoded m) r := by
  have small : ∀ m ∈ [0x1176,0x1437],
      enclosed (decoded m) 3 4 = true ∧ decoded m ∈ named := by decide
  intro m hm
  obtain ⟨a,b⟩ := small m hm
  exact ⟨rect_of_enclosed a,(named_large b hr).large⟩

theorem square_witnesses (r : Nat) (hr : 5 ≤ r) :
    ∀ m ∈ [0x9602,0x4238], InRectangle (seed (decoded m)) (0,0) 4 4 ∧
      AtMost (seed (decoded m)) 5 ∧ Unbounded (decoded m) r := by
  have small : ∀ m ∈ [0x9602,0x4238],
      enclosed (decoded m) 4 4 = true ∧ (decoded m).length = 5 ∧ decoded m ∈ named := by
    decide
  intro m hm
  obtain ⟨a,b,c⟩ := small m hm
  exact ⟨rect_of_enclosed a,⟨_,(catalogue_geometry _ c).1,Nat.le_of_eq b,
    fun _ => List.contains_iff_mem⟩,(named_large c hr).large⟩

theorem Coverage.sharp_side (h : Coverage) (d : Int) (r : Nat) :
    (∃ s b, InRectangle (seed s) b d d ∧ Unbounded s r) ↔ 4 ≤ d ∧ 5 ≤ r := by
  constructor
  · rintro ⟨s,b,box,large⟩
    refine ⟨?_,large.long⟩
    apply Classical.byContradiction
    intro no
    have dom : Domain (seed s) := Or.inl ⟨b,enlarge box (by omega) (by omega)⟩
    exact no (geometry_lower ((h.all_shapes dom r).mp large).2 box).2.1
  · rintro ⟨side,long⟩
    obtain ⟨box,big⟩ := area_witnesses _ long 0x1176 (by decide)
    exact ⟨_,_,enlarge box (by omega) side,big⟩

theorem Coverage.sharp_area (proof : Coverage) (A : Int) (r : Nat) :
    (∃ s b w h, 0 < w ∧ 0 < h ∧ w*h ≤ A ∧ InRectangle (seed s) b w h ∧
      Unbounded s r) ↔ 12 ≤ A ∧ 5 ≤ r := by
  constructor
  · rintro ⟨s,b,w,h,hw,hh,area,box,large⟩
    refine ⟨?_,large.long⟩
    apply Classical.byContradiction
    intro no
    have dom : Domain (seed s) := Or.inr (Or.inl ⟨b,w,h,hw,hh,by omega,box⟩)
    have := (geometry_lower ((proof.all_shapes dom _).mp large).2 box).2.2.1
    omega
  · rintro ⟨area,long⟩
    obtain ⟨box,big⟩ := area_witnesses _ long 0x1176 (by decide)
    exact ⟨_,_,3,4,by decide,by decide,area,box,big⟩

theorem Coverage.sharp_square_mass (h : Coverage) (m r : Nat) :
    (∃ s b, InRectangle (seed s) b 4 4 ∧ AtMost (seed s) m ∧ Unbounded s r) ↔
      5 ≤ m ∧ 5 ≤ r := by
  constructor
  · rintro ⟨s,b,box,small,large⟩
    have dom : Domain (seed s) := Or.inl ⟨b,box⟩
    exact ⟨(amount_lower ((h.all_shapes dom _).mp large).2 small).1,large.long⟩
  · rintro ⟨enough,long⟩
    obtain ⟨box,⟨l,nd,hl,supp⟩,big⟩ := square_witnesses _ long 0x4238 (by decide)
    exact ⟨_,_,box,⟨l,nd,by omega,supp⟩,big⟩

end Langton.Exclusion
