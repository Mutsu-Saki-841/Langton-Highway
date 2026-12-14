import ExCostTen

/-! The six isolated positions in the larger domain, off all exceptional
    half-lines. Five are square examples. The last uses a 12 by 1 strip. -/

namespace Langton.Exclusion.Cost

def HotRuns : Prop := ∀ z ∈ hot, single z.1 = some z.2

theorem narrow_box (p : Site) :
    InRectangle (seed (translates narrowD9 p)) p 12 1 := by
  intro q hq
  obtain ⟨u,hu,rfl⟩ := List.mem_map.mp (seed_support hq)
  have lo := (grid_iff 12 1 u).mp (List.mem_filter.mp hu).1
  simp only [plus]; omega

theorem in_domain {z : Shape × Nat × Nat} (row : z ∈ hot) : Domain (seed z.1) := by
  simp only [hot,List.mem_cons,List.not_mem_nil,or_false] at row
  rcases row with rfl | rfl | rfl | rfl | rfl | rfl
  all_goals first
    | exact Or.inl ⟨_,box_of_mask _ _⟩
    | exact Or.inr (Or.inl ⟨_,12,1,by decide,by decide,by decide,narrow_box _⟩)

set_option maxHeartbeats 1600000 in
theorem table_checks :
    hot.length = 6 ∧ (hot.map (fun z => z.2.1)).Nodup ∧
    (∀ z ∈ hot, 8012 ≤ z.2.1 ∧ ∃ p ∈ z.1, -120 < p.1) ∧
    ∀ e ∈ special, ∀ q ∈ e.1, e.2.1 + q.1 ≤ -120 := by
  decide +kernel

theorem hot_unflagged {z : Shape × Nat × Nat} (row : z ∈ hot) :
    ¬Flagged (seed z.1) := by
  obtain ⟨p,hp,lo⟩ := (table_checks.2.2.1 z row).2
  have ink : (seed z.1).tape p = true := List.contains_iff_mem.mpr hp
  rintro ⟨e,here,k,eq⟩
  rw [eq] at ink
  obtain ⟨q,hq,rfl⟩ := List.mem_map.mp (seed_support ink)
  have := table_checks.2.2.2 e here q hq
  simp only [plus,later] at lo
  omega

theorem hot_values (runs : HotRuns) {z : Shape × Nat × Nat} (row : z ∈ hot) :
    (seed z.1).head = origin ∧ Domain (seed z.1) ∧ ¬Flagged (seed z.1) ∧
    8012 ≤ z.2.1 ∧ ∃ t ≤ limit, Values (seed z.1) t z.2.1 z.2.2 := by
  obtain ⟨e,le,v⟩ := (single_sound (runs z row)).endAt
  obtain ⟨t,early,ok⟩ := v.earliest
  exact ⟨rfl,in_domain row,hot_unflagged row,(table_checks.2.2.1 _ row).1,
    t,Nat.le_trans early le,ok⟩

theorem distinct_hot (runs : HotRuns) {z u : Shape × Nat × Nat} (hz : z ∈ hot) (hu : u ∈ hot)
    (eq : seed z.1 = seed u.1) : z = u := by
  obtain ⟨_,_,v⟩ := (single_sound (runs z hz)).endAt
  obtain ⟨_,_,w⟩ := (single_sound (runs u hu)).endAt
  rw [eq] at v
  have same := v.eqFive w.finalFive
  have distinct : ∀ a ∈ hot, ∀ b ∈ hot, a.2.1 = b.2.1 → a = b := by decide +kernel
  exact distinct _ hz _ hu same

theorem Census.six_iff (h : Census) (runs : HotRuns) (s : State) (f g : Nat) :
    (s.head = origin ∧ Domain s ∧ ¬Flagged s ∧ 8012 ≤ f ∧ Five s f ∧ Ten s g)
    ↔ Isolated s f g := by
  constructor
  · rintro ⟨head,dom,off,large,five,ten⟩
    obtain ⟨a,iso⟩ := (h.large_cases head dom five large).resolve_left off
    obtain ⟨z,row,rfl,rfl,rfl⟩ := iso
    obtain ⟨e,_,v⟩ := (single_sound (runs z row)).endAt
    exact ⟨z,row,rfl,rfl,(v.eqTen ten).symm⟩
  · rintro ⟨z,row,rfl,rfl,rfl⟩
    obtain ⟨head,dom,off,large,t,_,v⟩ := hot_values runs row
    exact ⟨head,dom,off,large,(to_end v).finalFive,(to_end v).finalTen⟩

theorem Census.off_rays (h : Census) {s : State} (head : s.head = origin)
    (dom : Domain s) (off : ¬Flagged s) :
    ∃ e f g, Values s e f g ∧ f ≤ 8630 ∧ g ≤ 173750 ∧
      (8012 ≤ f → e ≤ limit ∧ Isolated s f g) := by
  obtain ⟨e,f,g,info⟩ := (h.domain head dom).resolve_right off
  obtain ⟨t,le,v⟩ := info.toEnd.earliest
  refine ⟨t,f,g,v,info.fiveMax,info.tenMax,fun hi => ?_⟩
  obtain ⟨_,late,iso⟩ := info.large hi
  exact ⟨Nat.le_trans le late,iso⟩

theorem sharp_off_rays (runs : HotRuns) :
    (∃ s, s.head = origin ∧ (∃ b, InRectangle s b 4 4) ∧ ¬Flagged s ∧ Five s 8630) ∧
    (∃ s, s.head = origin ∧ (∃ b, InRectangle s b 4 4) ∧ ¬Flagged s ∧ Ten s 173750) := by
  have a : (translates (decoded 0x0CA3) (20,-5),8630,169247) ∈ hot := by decide
  have b : (translates (decoded 0xB2F3) (-92,-75),8605,173750) ∈ hot := by decide
  obtain ⟨_,_,f⟩ := (single_sound (runs _ a)).endAt
  obtain ⟨_,_,g⟩ := (single_sound (runs _ b)).endAt
  exact ⟨⟨_,rfl,⟨_,box_of_mask _ _⟩,hot_unflagged a,f.finalFive⟩,
      ⟨_,rfl,⟨_,box_of_mask _ _⟩,hot_unflagged b,g.finalTen⟩⟩

def strip : Shape := translates narrowD9 (-89,-52)

theorem sixth_geometry :
    InRectangle (seed strip) (-89,-52) 11 1 ∧
    (∀ p w h, InRectangle (seed strip) p w h → 11 ≤ w ∧ 1 ≤ h) ∧
    ¬∃ p, InRectangle (seed strip) p 4 4 := by
  have tight : ∀ p ∈ strip, -89 ≤ p.1 ∧ p.1 < -89+11 ∧ -52 ≤ p.2 ∧ p.2 < -52+1 :=
    by decide +kernel
  have lo : (seed strip).tape (-89,-52) = true := by decide
  have hi : (seed strip).tape (-79,-52) = true := by decide
  have min (p w h) (box : InRectangle (seed strip) p w h) : 11 ≤ w ∧ 1 ≤ h := by
    have a := box _ lo
    have b := box _ hi
    simp only at a b
    omega
  refine ⟨fun _ hp => tight _ (seed_support hp),min,?_⟩
  rintro ⟨p,box⟩
  have := min _ _ _ box
  omega

theorem hot_boxes {z : Shape × Nat × Nat} (hz : z ∈ hot) :
    (∃ p, InRectangle (seed z.1) p 4 4) ↔ z ∈ hot.take 5 := by
  simp only [hot,List.mem_cons,List.not_mem_nil,or_false] at hz
  rcases hz with rfl | rfl | rfl | rfl | rfl | rfl
  all_goals first
    | exact iff_of_true ⟨_,box_of_mask _ _⟩ (by decide +kernel)
    | exact iff_of_false sixth_geometry.2.2 (by decide +kernel)

theorem Census.five_square (h : Census) (runs : HotRuns) (s : State) (f g : Nat) :
    (s.head = origin ∧ (∃ p, InRectangle s p 4 4) ∧ ¬Flagged s ∧ 8012 ≤ f ∧
       Five s f ∧ Ten s g)
      ↔ ∃ z ∈ hot.take 5, s = seed z.1 ∧ f = z.2.1 ∧ g = z.2.2 := by
  constructor
  · rintro ⟨head,box,rest⟩
    obtain ⟨z,hz,rfl,rfl,rfl⟩ := (h.six_iff runs s f g).mp ⟨head,Or.inl box,rest⟩
    exact ⟨z,(hot_boxes hz).mp box,rfl,rfl,rfl⟩
  · rintro ⟨z,hz,rfl,rfl,rfl⟩
    have a : z ∈ hot := List.mem_of_mem_take hz
    have eq := (h.six_iff runs (seed z.1) z.2.1 z.2.2).mpr ⟨z,a,rfl,rfl,rfl⟩
    exact ⟨rfl,(hot_boxes a).mpr hz,eq.2.2⟩

end Langton.Exclusion.Cost
