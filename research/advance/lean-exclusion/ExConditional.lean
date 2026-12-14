import ExAbstract

/-! Complete implication from the two finite tests to the exclusion
    claim. In particular neither the forward direction of classification
    nor the uniform bound requires computational facts about the examples. -/

namespace Langton.Exclusion

structure Coverage : Prop where
  finite : catalogue.all Fast.checked = true
  rays : catalogue.all classified = true

def Listed (s : Shape) : Prop := ∃ t ∈ named, Equivalent s t
def SpecialState (s : State) : Prop := ∃ t ∈ named, ∃ p, s = seed (translates t p)

theorem Certified.result {s : State} (done : Certified s) :
    (∃ e, StandardFrom s e) ∧ ∀ r n, Motif.defects s r n ≤ bound r :=
  ⟨done.imp (fun _ h => h.1),fun _ _ => defects_le done _ _⟩

def Flagged (s : State) : Prop :=
  ∃ e ∈ special, ∃ k, s = seed (translates e.1 (later e.2 k))

/-- Even for an exceptional *shape*, all its other placements have
    the same uniform bound, including the initial segment preceding its flagged half-line. -/
theorem Coverage.or_tail (h : Coverage) {s : Shape} (mem : s ∈ catalogue) (p : Site) :
    Certified (seed (translates s p)) ∨ ∃ b, (s,b) ∈ special ∧ ∃ k, p = later b k := by
  rcases trichotomy (List.all_eq_true.mp h.rays _ mem) p with low | small | ok
  · exact Or.inl low
  · exact Or.inl (prompt_certified (Fast.checked_sound
      (List.all_eq_true.mp h.finite _ mem) p small))
  · exact Or.inr ok

theorem Coverage.locations (h : Coverage) {s : State} (head : s.head = origin)
    (domain : Domain s) : Certified s ∨ Flagged s := by
  rcases domain_cover head domain with rfl | ⟨t,mem,p,rfl⟩
  · exact Or.inl (inactive (fun _ => rfl))
  · rcases h.or_tail mem p with ordinary | ⟨b,hb,k,rfl⟩
    · exact Or.inl ordinary
    · exact Or.inr ⟨_,hb,k,rfl⟩

theorem Coverage.exclusion (h : Coverage) {s : State}
    (head : s.head = origin) (dom : Domain s) (ordinary : ¬ Flagged s) :
    (∃ e, StandardFrom s e) ∧ ∀ r n, Motif.defects s r n ≤ bound r :=
  ((h.locations head dom).resolve_right ordinary).result

theorem Coverage.necessary (h : Coverage) {s : Shape}
    (domain : Domain (seed s)) {r : Nat} (growth : Unbounded s r) :
    5 ≤ r ∧ Listed s := by
  refine ⟨growth.long,?_⟩
  rcases domain_cover rfl domain with eq | ⟨t,mem,p,eq⟩
  · exact False.elim (empty_bounded eq r growth)
  · have shifted : Equivalent s t := ⟨p,eq⟩
    obtain ⟨a,n,high⟩ := (shifted.transport r).mp growth (bound r)
    rcases h.or_tail mem a with low | ⟨b,hb,_⟩
    · exact False.elim (Nat.not_lt_of_le (defects_le low n r) high)
    · exact ⟨t,pair_named hb,shifted⟩

end Langton.Exclusion
