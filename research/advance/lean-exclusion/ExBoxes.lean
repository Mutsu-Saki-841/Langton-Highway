import ExShapes

/-! Canonical coverage of the three domains in the classification. -/

namespace Langton.Exclusion

def Domain (s : State) : Prop :=
  (∃ b, InRectangle s b 4 4) ∨
  (∃ b w h, 0 < w ∧ 0 < h ∧ w*h ≤ 12 ∧ InRectangle s b w h) ∨
  (FourConnected s ∧ AtMost s 7)

def Equivalent (l m : Shape) : Prop :=
  ∃ p, seed l = seed (translates m p)

theorem grid_iff (w h : Nat) (p : Site) :
    p ∈ grid w h ↔ 0 ≤ p.1 ∧ p.1 < (w:Int) ∧ 0 ≤ p.2 ∧ p.2 < (h:Int) := by
  simp only [grid,List.mem_flatMap,List.mem_range,List.mem_map]
  constructor
  · rintro ⟨x,hx,y,hy,rfl⟩
    simp; omega
  · intro hi
    exact ⟨p.1.toNat,by omega,p.2.toNat,by omega,by apply Prod.ext <;> simp <;> omega⟩

theorem filtered_subset (f : Site → Bool) (s : Shape) : s.filter f ∈ subsets s := by
  induction s with
  | nil => simp [subsets]
  | cons p s ih =>
    rw [subsets]
    by_cases present : f p
    · rw [List.filter_cons_of_pos present]
      exact List.mem_append_right _ (List.mem_map.mpr ⟨_,ih,rfl⟩)
    · rw [List.filter_cons_of_neg present]
      exact List.mem_append_left _ ih

def boxCells (s : State) (b : Site) (w h : Nat) : Shape :=
  (grid w h).filter (fun p => s.tape (plus b p))

theorem box_at {s : State} {b : Site} {w h : Nat}
    (inside : InRectangle s b (w:Int) (h:Int)) {p : Site} (black : s.tape p) :
    minus p b ∈ boxCells s b w h := by
  have hp := inside p black
  apply List.mem_filter.mpr
  refine ⟨(grid_iff ..).mpr ?_,?_⟩
  · simp only [minus]
    omega
  · rw [show plus b (minus p b) = p by apply Prod.ext <;> simp only [plus,minus] <;> omega]
    exact black

theorem box_support {s : State} {b : Site} {w h : Nat}
    (inside : InRectangle s b (w:Int) (h:Int)) :
    Support s (translates (boxCells s b w h) b) := by
  intro p
  rw [translates,List.mem_map]
  constructor
  · intro hp
    exact ⟨_,box_at inside hp,by apply Prod.ext <;> simp only [plus,minus] <;> omega⟩
  · rintro ⟨q,hq,rfl⟩
    exact (List.mem_filter.mp hq).2

theorem least (f : Site → Int) {s : Shape} (hne : s ≠ []) :
    ∃ p ∈ s, ∀ q ∈ s, f p ≤ f q := by
  induction s with
  | nil => contradiction
  | cons p s ih =>
    by_cases empty : s = []
    · subst s; exact ⟨p,by simp,by simp⟩
    obtain ⟨q,hq,min⟩ := ih empty
    by_cases h : f p ≤ f q
    · refine ⟨p,by simp,?_⟩
      intro a ha
      rcases List.mem_cons.mp ha with rfl | ha
      · exact Int.le_refl _
      · exact Int.le_trans h (min _ ha)
    · refine ⟨q,List.mem_cons_of_mem _ hq,?_⟩
      intro a ha
      rcases List.mem_cons.mp ha with rfl | ha
      · omega
      · exact min _ ha

theorem rectangle_cover {s : State} (head : s.head = origin) {b : Site} {w h : Nat}
    (inside : InRectangle s b (w:Int) (h:Int)) :
    s = seed [] ∨ ∃ t ∈ inBox w h, ∃ p, s = seed (translates t p) := by
  let l := translates (boxCells s b w h) b
  have supp : Support s l := box_support inside
  by_cases empty : l = []
  · rw [empty] at supp
    exact Or.inl (state_eq head supp)
  obtain ⟨x,hx,mx⟩ := least Prod.fst empty
  obtain ⟨y,hy,my⟩ := least Prod.snd empty
  let a : Site := (x.1,y.2)
  have bx := (supp _).mpr hx
  have by' := (supp _).mpr hy
  have aligned : InRectangle s a (w:Int) (h:Int) := by
    intro q hq
    have ux := (inside x bx).1
    have uy := (inside y by').2.2.1
    have vx := mx q ((supp _).mp hq)
    have vy := my q ((supp _).mp hq)
    have hi := inside q hq
    unfold a
    omega
  right
  refine ⟨boxCells s a w h,List.mem_filter.mpr ⟨filtered_subset _ _,?_⟩,a,
    state_eq head (box_support aligned)⟩
  simp only [anchored,Bool.and_eq_true,List.any_eq_true,beq_iff_eq]
  exact ⟨⟨_,box_at aligned bx,by simp [minus,a]⟩,
    ⟨_,box_at aligned by',by simp [minus,a]⟩⟩

theorem area_cases {w h : Int} (hw : 0 < w) (hh : 0 < h) (area : w*h ≤ 12) :
    ∃ z ∈ boxes, w ≤ (z.1:Int) ∧ h ≤ (z.2:Int) := by
  by_cases w1 : w = 1
  · subst w; rw [Int.one_mul] at area
    exact ⟨(1,12),by decide,by decide,area⟩
  by_cases h1 : h = 1
  · subst h; rw [Int.mul_one] at area
    exact ⟨(12,1),by decide,area,by decide⟩
  by_cases w2 : w = 2
  · subst w
    exact ⟨(2,6),by decide,by decide,by omega⟩
  by_cases h2 : h = 2
  · subst h
    exact ⟨(6,2),by decide,by omega,by decide⟩
  have x := Int.mul_le_mul_of_nonneg_left (by omega : 3 ≤ h) (by omega : 0 ≤ w)
  have y := Int.mul_le_mul_of_nonneg_right (by omega : 3 ≤ w) (by omega : 0 ≤ h)
  exact ⟨(4,4),by decide,by omega,by omega⟩

theorem box_mem {w h : Nat} {s : Shape} (box : (w,h) ∈ boxes) (mem : s ∈ inBox w h) :
    s ∈ catalogue := mem_distinct.mpr
      (List.mem_append_left _ (List.mem_flatMap.mpr ⟨(w,h),box,mem⟩))

theorem domain_cover {s : State} (head : s.head = origin) (good : Domain s) :
    s = seed [] ∨ ∃ t ∈ catalogue, ∃ p, s = seed (translates t p) := by
  rcases good with ⟨b,box⟩ | ⟨b,w,h,hw,hh,area,box⟩ | ⟨conn,finite⟩
  · rcases rectangle_cover (w:=4) (h:=4) head box with empty | ⟨t,ht,p,e⟩
    · exact Or.inl empty
    · exact Or.inr ⟨t,box_mem (by decide) ht,p,e⟩
  · obtain ⟨⟨u,v⟩,hb,uw,vh⟩ := area_cases hw hh area
    have expand : InRectangle s b (u:Int) (v:Int) := by
      intro q hq
      have := box q hq
      omega
    rcases rectangle_cover head expand with empty | ⟨t,ht,p,e⟩
    · exact Or.inl empty
    · exact Or.inr ⟨t,box_mem hb ht,p,e⟩
  · rcases connected_cover head conn finite with empty | ⟨t,ht,p,e⟩
    · exact Or.inl empty
    · exact Or.inr ⟨t,mem_distinct.mpr (List.mem_append_right _ ht),p,e⟩

end Langton.Exclusion
