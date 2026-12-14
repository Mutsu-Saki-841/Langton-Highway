import RadiusGeometry

/-! The exhaustive predicates are kept separate from the implication.
    An arbitrary translation is untouched, belongs to the direct table,
    or is a nonnegative member of a normalized frontier ray. -/

namespace Langton.Exclusion.Radius
open Motif

structure Evidence : Prop where
  blank : single [] = true
  near4 : shapes4.all near = true
  far4 : shapes4.all rays = true
  short : ∀ j : Fin 17, Law.shortTest j = true
  long : Law.LongChecked

theorem never_seen {s : Shape} (blank : Direct (seed []))
    (miss : ∀ i, (seed s).tape (blankPos i) = false) : Direct (seed s) := by
  have same (i : Nat) : bit (run i (seed s)) = bit (run i (seed [])) :=
    unchanged (t:=allWhite) (s:=seed s) rfl miss i
  obtain ⟨e,cap,⟨a,std⟩,lim⟩ := blank
  refine ⟨e,cap,⟨a,fun i => (same _).trans (std i)⟩,?_⟩
  intro r lo hi
  have eq : missing (seed s) r = missing (seed []) r := by
    funext i
    simp only [missing,block,same]
  change amount (missing (seed s) r) e ≤ _
  rw [eq]
  exact lim r lo hi

theorem first_hit (blank : Direct (seed [])) {s : Shape} (ok : nonnegative s) (p : Site) :
    Direct (seed (translates s p)) ∨ p ∈ direct s ∨
      ∃ b ∈ boundary s, ∃ j, p = later b j := by
  by_cases avoid : ∀ t, (seed (translates s p)).tape (blankPos t) = false
  · exact Or.inl (never_seen blank avoid)
  right
  obtain ⟨t,hit⟩ := Classical.not_forall.mp avoid
  change ¬(translates s p).contains (blankPos t) = false at hit
  rw [Bool.not_eq_false,List.contains_iff_mem,translates,List.mem_map] at hit
  obtain ⟨q,hq,e⟩ := hit
  have diff : p = minus (blankPos t) q := by
    rw [←e]
    simp [minus,plus]
  by_cases early : t < horizon
  · have mem : p ∈ anchors s := diff.symm ▸ anchors_mem (before_mem early) hq
    by_cases small : level p < frontier
    · left; rw [direct,mem_distinct]
      exact List.mem_filter.mpr ⟨mem,decide_eq_true small⟩
    · right
      simpa only [show later p 0 = p by simp [later]] using as_front mem (Int.le_of_not_gt small) 0
  · right
    obtain ⟨z,hz,here,j,loc⟩ := distant (Nat.le_of_not_gt early)
    have v : 0 ≤ q.1+q.2 := of_decide_eq_true (List.all_eq_true.mp ok _ hq)
    have eq : p = later (minus z q) j := by
      rw [diff,loc]
      apply Prod.ext <;> simp only [later,minus] <;> omega
    rw [eq]
    exact as_front (anchors_mem hz hq) (by unfold level minus at *; omega) j

theorem Evidence.alternatives (ok : Evidence) {s : Shape} (shape : s ∈ shapes4) (p : Site) :
    Ordinary (boardAt s p) p ∨
    (∃ j : Fin 17, ∃ k, p = later (shortCase j).2 k ∧
       boardAt s p = Short.seed j (offset j+k)) ∨
    (∃ n, s = champion ∧ p = Deep.boxAnchor n) := by
  rcases first_hit (single_sound ok.blank) (coordinates shape) p with
    untouched | close | ⟨b,hb,k,rfl⟩
  · exact Or.inl (untouched.implies p)
  · exact Or.inl ((near_sound (List.all_eq_true.mp ok.near4 _ shape) p close).implies p)
  have far := List.all_eq_true.mp ok.far4 s shape
  have run := List.all_eq_true.mp far b hb
  rw [Bool.or_eq_true,List.contains_iff_mem,special_iff] at run
  rcases run with (⟨j,eq⟩|eq) | normal
  · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq.symm
    exact Or.inr (Or.inl ⟨j,k,rfl,short_eq j k⟩)
  · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq
    exact Or.inr (Or.inr ⟨3+k,rfl,deep_front k⟩)
  · exact Or.inl (along_sound normal k)

theorem Evidence.comparison (ok : Evidence) {s : Shape} (shape : s ∈ shapes4)
    {p : Site} {q : Nat} (large : 35 ≤ q) (inside : radius p ≤ 183+20*q) :
    (s = champion ∧ p = position q) ∨ Behind (boardAt s p) q := by
  rcases ok.alternatives shape p with ordinary | ⟨j,k,rfl,board⟩ | ⟨n,rfl,rfl⟩
  · exact Or.inr (ordinary.behind ok.long large inside)
  · rw [board]
    exact Or.inr (short_behind ok.long j (ok.short j) large inside)
  · by_cases chosen : n = Law.win q
    · exact Or.inl ⟨rfl,by
        rw [chosen]
        apply Prod.ext <;> simp only [position,Deep.boxAnchor,Law.win] <;> omega⟩
    · rw [deep_at]
      rw [deep_radius] at inside
      exact Or.inr (deep_behind ok.long inside chosen)

theorem Evidence.loses (ok : Evidence) {R s p} (placed : Placement R s p)
    (large : 864 ≤ R) (other : ¬(s = champion ∧ p = position (index R))) :
    Behind (boardAt s p) (index R) := by
  have upper := placed.2
  exact (ok.comparison placed.1 (by unfold index; omega) (by unfold index; omega)).resolve_left other

end Langton.Exclusion.Radius
