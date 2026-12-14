import RadiusBounds
import ExSpace

/-! Here radius is measured at the two coordinate minima of the
    support. The shape need not contain its lower-left corner. -/

namespace Langton.Exclusion.Radius

def Placement (R : Nat) (s : Shape) (p : Site) : Prop :=
  s ∈ shapes4 ∧ radius p ≤ R

def boardAt (s : Shape) (p : Site) := seed (translates s p)

def Allowed (R : Nat) (t : State) (p : Site) : Prop :=
  t.head = origin ∧ InRectangle t p 4 4 ∧ TightCorner t p ∧ radius p ≤ R

theorem subset_ink {t s : Shape} (hs : s ∈ subsets t) : ∀ q ∈ s, q ∈ t := by
  induction t generalizing s with
  | nil =>
    simp only [subsets,List.mem_singleton] at hs
    simp [hs]
  | cons p t ih =>
    rw [subsets,List.mem_append] at hs
    intro q ink
    rcases hs with h|h
    · exact List.mem_cons_of_mem _ (ih h _ ink)
    · obtain ⟨u,hu,rfl⟩ := List.mem_map.mp h
      rcases List.mem_cons.mp ink with rfl|later
      · exact List.mem_cons_self ..
      · exact List.mem_cons_of_mem _ (ih hu _ later)

theorem inside_grid {s : Shape} (shape : s ∈ shapes4) {q : Site} (hq : q ∈ s) :
    0 ≤ q.1 ∧ q.1 < 4 ∧ 0 ≤ q.2 ∧ q.2 < 4 :=
  (grid_iff 4 4 q).mp (subset_ink (List.mem_filter.mp shape).1 q hq)

theorem coordinates {s : Shape} (shape : s ∈ shapes4) : nonnegative s := by
  apply List.all_eq_true.mpr
  intro q hq
  have := inside_grid shape hq
  exact decide_eq_true (by omega)

theorem decoded_ok {m : Nat} (edges : anchored (decoded m)) : decoded m ∈ shapes4 :=
  List.mem_filter.mpr ⟨filtered_subset _ _,edges⟩

theorem Placement.allowed {R s p} (h : Placement R s p) : Allowed R (boardAt s p) p := by
  have box : InRectangle (boardAt s p) p 4 4 := by
    intro q hq
    obtain ⟨a,ha,rfl⟩ := List.mem_map.mp (seed_support hq)
    have := inside_grid h.1 ha
    unfold plus; omega
  have anchors := (List.mem_filter.mp h.1).2
  simp only [anchored,Bool.and_eq_true,List.any_eq_true,beq_iff_eq] at anchors
  obtain ⟨⟨a,ha,x⟩,⟨b,hb,y⟩⟩ := anchors
  have ink (u : Site) (hu : u ∈ s) : (boardAt s p).tape (plus p u) = true :=
    List.contains_iff_mem.mpr (List.mem_map.mpr ⟨u,hu,rfl⟩)
  exact ⟨rfl,box,⟨fun _ hu => ⟨(box _ hu).1,(box _ hu).2.2.1⟩,
    ⟨_,ink _ ha,by simp [plus,x]⟩,⟨_,ink _ hb,by simp [plus,y]⟩⟩,h.2⟩

theorem allowed_iff (R : Nat) (s : State) (p : Site) :
    Allowed R s p ↔ ∃ u, Placement R u p ∧ s = boardAt u p := by
  constructor
  · rintro ⟨head,box,⟨_,⟨a,ha,x⟩,⟨b,hb,y⟩⟩,size⟩
    refine ⟨boxCells s p 4 4,⟨List.mem_filter.mpr ⟨filtered_subset _ _,?_⟩,size⟩,
      state_eq head (box_support (w:=4) (h:=4) box)⟩
    simp only [anchored,Bool.and_eq_true,List.any_eq_true,beq_iff_eq]
    exact ⟨⟨_,box_at (w:=4) (h:=4) box ha,by simp [minus,x]⟩,
       ⟨_,box_at (w:=4) (h:=4) box hb,by simp [minus,y]⟩⟩
  · rintro ⟨u,placed,rfl⟩
    exact placed.allowed

def champion : Shape := decoded 0x4238

def position (q : Nat) : Site := (-164-20*(q:Int),-135-20*(q:Int))

def index (R : Nat) : Nat := (R-164)/20

theorem position_radius (q : Nat) : radius (position q) = 164 + 20*q := by
  unfold radius position; dsimp; omega

theorem winner_mem (R : Nat) (size : 164 ≤ R) : Placement R champion (position (index R)) := by
  refine ⟨decoded_ok (by decide),?_⟩
  rw [position_radius]; unfold index; omega

theorem deep_at (n : Nat) : boardAt champion (Deep.boxAnchor n) = Deep.seed n := by
  have eq : sameSet (translates champion (-146,-117)) Deep.initialCells := by decide +kernel
  have loc : Deep.boxAnchor n = later (-146,-117) n := rfl
  rw [boardAt,loc,shift_seed,sameSet_seed eq]
  rfl

theorem winner_state (q : Nat) : boardAt champion (position q) = Deep.seed (Law.win q) := by
  rw [show position q = Deep.boxAnchor (Law.win q) by
    apply Prod.ext <;> simp only [position,Deep.boxAnchor,Law.win] <;> omega,deep_at]

theorem deep_front (k : Nat) : later deepCase.2 k = Deep.boxAnchor (3+k) := by
  rw [show deepCase.2 = (-152,-123) by decide]
  apply Prod.ext <;> simp only [later,Deep.boxAnchor] <;> omega

theorem deep_radius (n : Nat) : radius (Deep.boxAnchor n) = 146 + 2*n := by
  unfold radius Deep.boxAnchor; dsimp; omega

end Langton.Exclusion.Radius
