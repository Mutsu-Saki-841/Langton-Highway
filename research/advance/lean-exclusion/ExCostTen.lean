import ExCostShape

/-! The two different ten-letter cutoffs for a translated 4 by 4 box.
    We also record the immediate corollary for the larger domain.
    All inequalities use addition so that Nat subtraction is harmless. -/

namespace Langton.Exclusion.Cost

theorem Census.square_ten (h : Census) {s : State} (head : s.head = origin)
    {b : Site} (rect : InRectangle s b 4 4) {f : Nat} (given : Five s f) :
    ∃ g, Ten s g ∧ (rival f g ∨ (280 ≤ f ∧ g+5463 = 47*f ∧ s = seed (winner f))) := by
  rcases h.box head rect with ⟨e,a,g,info⟩ | flag
  · obtain rfl := info.toEnd.eqFive given
    refine ⟨g,info.toEnd.finalTen,?_⟩
    rcases info.compare rfl with r | ⟨lo,_,eq,win⟩
    · exact Or.inl r
    · exact Or.inr ⟨lo,eq,win⟩
  · obtain ⟨e,a,g,low,ok⟩ := flagged flag
    have v := to_end ok.values
    obtain rfl := v.eqFive given
    refine ⟨g,v.finalTen,?_⟩
    by_cases same : s = seed (winner a)
    · have got := (to_end (champion a low).2.2.2.2.2.1).finalTen
      rw [←same] at got
      have := v.eqTen got
      exact Or.inr ⟨by omega,by omega,same⟩
    · have := (ok.strict same).2.1
      left
      rw [rival,decide_eq_true_eq]
      split <;> omega

theorem Census.exact (h : Census) {s : State} (head : s.head = origin)
    {b : Site} (rect : InRectangle s b 4 4) {f : Nat} (given : Five s f) (lo : 280 ≤ f) :
    ∃ g, Ten s g ∧ g + 5463 ≤ 47*f ∧ (g + 5463 = 47*f → s = seed (winner f)) := by
  obtain ⟨g,t,r | ⟨_,eq,win⟩⟩ := h.square_ten head rect given
  · rw [rival,decide_eq_true_eq] at r
    refine ⟨g,t,?_,fun _ => ?_⟩ <;> split at r <;> first | omega | contradiction
  · exact ⟨g,t,Nat.le_of_eq eq,fun _ => win⟩

theorem Census.atMost (h : Census) {s : State} (head : s.head = origin)
    {b : Site} (rect : InRectangle s b 4 4) {f : Nat} (given : Five s f)
    {B : Nat} (le : f ≤ B) (lo : 281 ≤ B) :
    ∃ g, Ten s g ∧ g+5463 ≤ 47*B ∧ (g+5463 = 47*B → f = B ∧ s = seed (winner B)) := by
  obtain ⟨g,t,r | ⟨_,eq,win⟩⟩ := h.square_ten head rect given
  · rw [rival,decide_eq_true_eq] at r
    refine ⟨g,t,?_,fun _ => ?_⟩ <;> split at r <;> omega
  · refine ⟨g,t,by omega,fun same => ?_⟩
    have : f = B := by omega
    exact ⟨this,this ▸ win⟩

theorem Census.generalTen (h : Census) {s : State} (head : s.head = origin)
    (dom : Domain s) {f : Nat} (given : Five s f) {B : Nat} (le : f ≤ B) (lo : 3814 ≤ B) :
    ∃ g, Ten s g ∧ g+5463 ≤ 47*B ∧ (g+5463 = 47*B → f = B ∧ s = seed (winner B)) := by
  rcases h.domain head dom with ⟨e,a,g,info⟩ | flag
  · have := info.tenMax
    exact ⟨g,info.toEnd.finalTen,by omega,fun _ => by omega⟩
  · obtain ⟨e,a,g,_,ok⟩ := flagged flag
    have v := to_end ok.values
    obtain rfl := v.eqFive given
    have := ok.defects
    refine ⟨g,v.finalTen,by omega,fun eq => ?_⟩
    have same : a = B := by omega
    refine ⟨same,?_⟩
    rw [←same]
    apply Classical.byContradiction
    intro no
    have := (ok.strict no).2.1
    omega

theorem box_of_mask (m : Nat) (b : Site) :
    InRectangle (seed (translates (decoded m) b)) b 4 4 := by
  intro q hq
  obtain ⟨u,hu,rfl⟩ := List.mem_map.mp (seed_support hq)
  have lo := (grid_iff 4 4 u).mp (List.mem_filter.mp hu).1
  simp only [plus]; omega

def FirstEight : Prop := ∀ i : Fin 8,
  single (winner (280+i.val)) = some (280+i.val,47*(280+i.val)-5463)

theorem wins (firsts : FirstEight) {f : Nat} (lo : 280 ≤ f) :
    let s := seed (winner f)
    s.head = origin ∧ InRectangle s (425-2*(f:Int),454-2*(f:Int)) 4 4 ∧
    Five s f ∧ Ten s (47*f-5463) := by
  refine ⟨rfl,box_of_mask _ _,?_⟩
  by_cases ok : 288 ≤ f
  · have v := to_end (champion f ok).2.2.2.2.2.1
    exact ⟨v.finalFive,v.finalTen⟩
  · have a : single (winner f) = some (f,47*f-5463) := by
      have x := firsts ⟨f-280,by omega⟩
      dsimp only at x
      rwa [show 280+(f-280) = f by omega] at x
    obtain ⟨e,_,v⟩ := (single_sound a).endAt
    exact ⟨v.finalFive,v.finalTen⟩

theorem last_failure (run : single obstruction = some (279,7701)) :
    let s := seed obstruction
    s.head = origin ∧ InRectangle s (-11,6) 4 4 ∧
    Five s 279 ∧ Ten s 7701 ∧ 47*279 < 47*280 ∧ 47*280 < 7701+5463 := by
  obtain ⟨e,_,v⟩ := (single_sound run).endAt
  exact ⟨rfl,box_of_mask _ _,v.finalFive,v.finalTen,by decide,by decide⟩

end Langton.Exclusion.Cost
