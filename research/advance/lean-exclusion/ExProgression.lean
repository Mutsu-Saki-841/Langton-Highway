import ExDirection

/-! Translate a physical progression to a normalized row if one member
    is flagged. The input Shape may be unsorted and contain duplicates. -/

namespace Langton.Exclusion

def Hit (s : Shape) (p u : Site) : Prop :=
  ∃ i, Flagged (seed (translates s (point p u i)))

theorem special_mem {e : Shape × Site} (he : e ∈ special) : e.1 ∈ catalogue := by
  have marks : ∀ e ∈ special, anchored e.1 = true ∧
      ∃ m ∈ cases18, decoded m.1 = e.1 := by decide +kernel
  obtain ⟨ok,m,_,eq⟩ := marks _ he
  apply box_mem (w:=4) (h:=4) (by decide)
  refine List.mem_filter.mpr ⟨?_,ok⟩
  rw [←eq]
  exact filtered_subset _ _

theorem composition (s : Shape) (p q : Site) :
    translates (translates s p) q = translates s (plus q p) := by
  have add : plus q ∘ plus p = plus (plus q p) := by
    funext a
    simp [plus,Int.add_assoc]
  rw [translates,translates,List.map_map,add]
  rfl

theorem point_add (p u a : Site) (i : Nat) :
    plus (point p u i) a = point (plus p a) u i := by
  apply Prod.ext <;> simp only [point,plus] <;> omega

theorem move_progression {s t : Shape} {a : Site} (base : seed s = seed (translates t a))
    (p u : Site) (i : Nat) :
    seed (translates s (point p u i)) = seed (translates t (point (plus p a) u i)) := by
  rw [translate_same base,point_add]

theorem progress_unbounded {s t : Shape} {a : Site} (base : seed s = seed (translates t a))
    (p u : Site) (r : Nat) : UnboundedOn s p u r ↔ UnboundedOn t (plus p a) u r := by
  simp only [UnboundedOn,move_progression base]

theorem progress_tends {s t : Shape} {a : Site} (base : seed s = seed (translates t a))
    (p u : Site) (r : Nat) : TendsOn s p u r ↔ TendsOn t (plus p a) u r := by
  simp only [TendsOn,move_progression base]

theorem place_hit {s : Shape} {p u : Site} {i : Nat}
    (hit : Flagged (seed (translates s (point p u i)))) :
    ∃ t ∈ catalogue, ∃ a, seed s = seed (translates t a) ∧
      ∃ b, (t,b) ∈ special ∧ ∃ k, point (plus p a) u i = later b k := by
  rcases hit with ⟨e,he,k,eq⟩
  let q := point p u i
  let z := minus (0,0) q
  let a := plus z (later e.2 k)
  have add : plus z q = (0,0) := by simp [z,minus,plus] <;> omega
  have zero : translates s (0,0) = s := by
    have e : plus (0,0) = id := by funext p; simp [plus]
    simp [translates,e]
  have base := translate_same eq z
  rw [composition,add,zero] at base
  refine ⟨e.1,special_mem he,a,base,e.2,he,k,?_⟩
  rw [←point_add]
  apply Prod.ext <;> simp only [a,z,q,minus,plus] <;> omega

theorem hits_description (s : Shape) (p u : Site) :
    Hit s p u ↔ ∃ t ∈ catalogue, ∃ a,
      seed s = seed (translates t a) ∧ Joins t (plus p a) u := by
  constructor
  · rintro ⟨i,hit⟩
    obtain ⟨t,mem,a,base,b,hb,k,eq⟩ := place_hit hit
    exact ⟨t,mem,a,base,b,hb,i,k,eq⟩
  · rintro ⟨t,_,a,base,b,hb,i,j,eq⟩
    refine ⟨i,(t,b),hb,j,?_⟩
    rw [move_progression base,eq]

theorem Coverage.direction_iff (h : Coverage) {s : Shape} (dom : Domain (seed s))
    (p u : Site) (r : Nat) :
    UnboundedOn s p u r ↔ 5 ≤ r ∧ (∃ d, 0 < d ∧ u = diagonal d) ∧ Hit s p u := by
  constructor
  · intro high
    rcases domain_cover rfl dom with empty | ⟨t,mem,a,base⟩
    · exfalso
      apply empty_bounded empty r
      intro B
      obtain ⟨i,n,above⟩ := high B
      exact ⟨_,_,above⟩
    · obtain ⟨long,dir,row⟩ := (h.unbounded_on mem _ _ _).mp
        ((progress_unbounded base _ _ _).mp high)
      exact ⟨long,dir,(hits_description _ _ _).mpr ⟨t,mem,a,base,row⟩⟩
  · rintro ⟨long,dir,hit⟩
    obtain ⟨t,mem,a,base,row⟩ := (hits_description _ _ _).mp hit
    exact (progress_unbounded base _ _ _).mpr
      ((h.unbounded_on mem _ _ _).mpr ⟨long,dir,row⟩)

theorem Coverage.divergence_iff (h : Coverage) {s : Shape} (dom : Domain (seed s))
    (p u : Site) (r : Nat) :
    TendsOn s p u r ↔
      5 ≤ r ∧ (∃ d, 0 < d ∧ d%2 = 0 ∧ u = diagonal d) ∧ Hit s p u := by
  constructor
  · intro tends
    obtain ⟨long,_,hit⟩ := (h.direction_iff dom _ _ _).mp tends.unbounded
    obtain ⟨t,mem,a,base,row⟩ := (hits_description _ _ _).mp hit
    exact ⟨long,((h.tends_on mem _ _ _).mp ((progress_tends base _ _ _).mp tends)).2.1,hit⟩
  · rintro ⟨long,dir,hit⟩
    obtain ⟨t,mem,a,base,row⟩ := (hits_description _ _ _).mp hit
    exact (progress_tends base _ _ _).mpr
      ((h.tends_on mem _ _ _).mpr ⟨long,dir,row⟩)

/-- Exact values on the even subsequence of the unit example. -/
theorem unit_values (k : Nat) :
    Values (unitWalk (2*k)) (34755+220*k) (520+k) (12846+47*k) := by
  let j : Fin 17 := ⟨0,by decide⟩
  have row : shortCase j = (decoded 0x1176,(-150,-123)) := by decide +kernel
  have e := short_values j k
  rw [row] at e
  have eq : point (-150,-123) (-1,-1) (2*k) = later (-150,-123) k := by
    simp [point,later] <;> omega
  rw [unitWalk,eq]
  change Values _ (34095+220*(3+k)) (517+(3+k)) (12705+47*(3+k)) at e
  rw [show 34755+220*k = 34095+220*(3+k) by omega,show 520+k = 517+(3+k) by omega,
    show 12846+47*k = 12705+47*(3+k) by omega]
  exact e

theorem unit_lower (k r : Nat) (long : 5 ≤ r) :
    520+k ≤ Motif.defects (unitWalk (2*k)) r (34755+220*k) := by
  have a := ((unit_values k).2.2 _ (Nat.le_refl _)).1
  rw [Motif.five_exact] at a
  exact Nat.le_trans (Nat.le_of_eq a.symm) (Motif.count_le _ _ _ long)

theorem Coverage.alternation (h : Coverage) {s : Shape} {p : Site} {d i : Nat}
    (odd : d%2 = 1) (hit : Flagged (seed (translates s (point p (diagonal d) i))))
    (k : Nat) :
    (∃ e, StandardFrom (seed (translates s (point p (diagonal d) (i+2*k)))) e ∧
      ∀ r, 5 ≤ r → k-9 ≤
        Motif.defects (seed (translates s (point p (diagonal d) (i+2*k)))) r e) ∧
    (∀ r n, Motif.defects (seed (translates s (point p (diagonal d) (i+2*k+1)))) r n
      ≤ bound r) := by
  obtain ⟨t,mem,a,base,b,hb,j,meet⟩ := place_hit hit
  simp only [move_progression base]
  constructor
  · rw [every_other meet]
    obtain ⟨e,entry,above⟩ := along_special hb (j+k*d)
    have le := Nat.mul_le_mul_left k (show 1 ≤ d by omega)
    rw [Nat.mul_one] at le
    exact ⟨e,entry,fun r hr => Nat.le_trans (by omega) (above r hr)⟩
  · exact h.odd_skips mem hb odd meet k

theorem Coverage.zero_step (h : Coverage) {s : Shape} (dom : Domain (seed s))
    (p : Site) (r : Nat) :
    ∃ B, ∀ i n, Motif.defects (seed (translates s (point p (0,0) i))) r n ≤ B := by
  apply Classical.byContradiction
  intro no
  have high : UnboundedOn s p (0,0) r := by
    intro B
    apply Classical.byContradiction
    intro avoid
    exact no ⟨B,fun i n => Nat.le_of_not_gt (fun z => avoid ⟨i,n,z⟩)⟩
  obtain ⟨d,pos,eq⟩ := ((h.direction_iff dom _ _ _).mp high).2.1
  simp only [diagonal,Prod.mk.injEq] at eq
  omega

end Langton.Exclusion
