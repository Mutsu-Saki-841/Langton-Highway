import ExtraReplay

/-! The finite list need only cover the non-square part. Empty and
    untouched configurations read the white orbit. A shape passing
    the square test is re-anchored using the rectangle lemma, so this
    reduction does not assume any order on the list of its cells. -/

namespace Langton.Exclusion.Radius.Extension
open Menu Motif

structure Coverage : Prop where
  base : Plus.Certified
  direct : extras.all near = true
  frontier : extras.all rays = true

theorem limit_le {exact : Bool} {r b f : Nat}
    (late : Plus.changeover exact r ≤ b) (paid : Plus.Funds exact b f) :
    limit r f ≤ affine r b := by
  have low : (if f < exactStart r then atMostStart r else f) ≤ b := by
    cases exact <;> simp only [Plus.changeover,Plus.Funds,Bool.false_eq_true,
      if_false,if_true] at late paid <;> split <;> omega
  exact Nat.sub_le_sub_right (Nat.mul_le_mul_left (slope r) low) _

theorem strict_of_below {t : State} (h : Plus.Below t) (ok : Plus.Crossings)
    (std : ∃ n, StandardFrom t n) : Strict t := by
  refine ⟨std,?_⟩
  intro r lo hi f u a b
  have lt := h r lo hi f u a b
  unfold limit
  split
  · rename_i early
    have order := (Plus.menu_parameters lo hi).2.2.2.2.1
    exact Nat.lt_trans lt (ok.strict lo hi (Nat.le_refl _) _ (by omega))
  · rename_i late
    rwa [(Plus.high_price (Nat.le_of_not_lt late)).1] at lt

theorem Coverage.white (ok : Coverage) : Plus.Ready (seed []) (0,0) :=
  Plus.single_sound (s:=[]) (p:=(0,0)) ok.base.scope.blank

theorem Coverage.empty (ok : Coverage) : Strict (seed []) :=
  strict_of_below ok.white.1 ok.base.crosses (ok.white.2.imp (fun _ => And.left))

theorem Coverage.extra (ok : Coverage) {s : Shape} (hs : s ∈ extras) (p : Site) :
    Strict (boardAt s p) := by
  have checked := List.all_eq_true.mp ok.frontier s hs
  obtain ⟨coords,far⟩ := Bool.and_eq_true _ _ |>.mp checked
  rcases Plus.first_hit coords p with avoid | close | ⟨b,hb,k,rfl⟩
  · obtain ⟨e,_,std,_⟩ := never_seen (s:=translates s p)
      (Radius.single_sound ok.base.scope.base.blank) avoid
    exact strict_of_below (Plus.unseen (s:=translates s p) ok.white avoid p).1
      ok.base.crosses ⟨e,std⟩
  · exact near_sound (List.all_eq_true.mp ok.direct s hs) p close
  · exact along_sound (List.all_eq_true.mp far b hb) k

theorem square_box {s : Shape} (h : Cost.square s) (p : Site) :
    InRectangle (boardAt s p) p 4 4 := by
  intro q hq
  obtain ⟨a,ha,rfl⟩ := List.mem_map.mp (seed_support hq)
  have := of_decide_eq_true (List.all_eq_true.mp h a ha)
  unfold plus
  omega

theorem Coverage.split (ok : Coverage) {t : State} (head : t.head = origin)
    (shape : Domain t) :
    Strict t ∨ ∃ s ∈ shapes4, ∃ p, t = boardAt s p := by
  rcases domain_cover head shape with rfl | ⟨s,hs,p,rfl⟩
  · exact Or.inl ok.empty
  by_cases h : Cost.square s
  · rcases rectangle_cover (w:=4) (h:=4) head (square_box h p) with empty | result
    · rw [empty]; exact Or.inl ok.empty
    · exact Or.inr result
  · exact Or.inl (ok.extra (List.mem_filter.mpr ⟨hs,by simp [h]⟩) p)

theorem Coverage.every (ok : Coverage) {t : State} (head : t.head = origin)
    (good : Domain t) :
    (∃ e, Onset t e) ∧ ∀ r, ∃ v, Count r t v := by
  rcases ok.split head good with h | ⟨s,hs,p,rfl⟩
  case inr => exact ok.base.scope.base.every hs p
  obtain ⟨n,start⟩ := h.1
  refine ⟨?_,fun r => ⟨_,count_at start r⟩⟩
  have least (m : Nat) (found : ∃ i ≤ m, StandardFrom t i) :
      ∃ e, Onset t e := by
    induction m with
    | zero =>
      obtain ⟨i,h,g⟩ := found
      exact ⟨i,g,fun _ _ => by omega⟩
    | succ m ih =>
      by_cases early : ∃ i ≤ m, StandardFrom t i
      · exact ih early
      obtain ⟨i,h,g⟩ := found
      refine ⟨i,g,?_⟩
      intro j hj
      exact Nat.le_of_not_gt (fun cut => early ⟨j,by omega,hj⟩)
  exact least n ⟨n,Nat.le_refl _,start⟩

end Langton.Exclusion.Radius.Extension
