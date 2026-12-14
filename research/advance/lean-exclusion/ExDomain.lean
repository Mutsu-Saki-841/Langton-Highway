import ExLogic
import ExConditional

/-! Combine finite and unbounded parameter ranges. All results here are
    explicitly conditional on the two lists of successful tests. The main
    module supplies these by replaying every element of the catalogue. -/

namespace Langton.Exclusion

theorem Coverage.placed (h : Coverage) {s : Shape} (mem : s ∈ catalogue) (p : Site) :
    (∃ e, StandardFrom (seed (translates s p)) e) ∧
    (s ∉ named → ∀ r n, Motif.defects (seed (translates s p)) r n ≤ bound r) := by
  by_cases direct : p ∈ Exclusion.direct s
  · have e := (prompt_certified (Fast.checked_sound
      (List.all_eq_true.mp h.finite s mem) p direct)).result
    exact ⟨e.1,fun _ => e.2⟩
  · exact all_far (List.all_eq_true.mp h.rays s mem) direct

theorem Coverage.entry (h : Coverage) {s : State} (head : s.head = origin) (domain : Domain s) :
    (∃ e, StandardFrom s e) ∧
      (¬ SpecialState s → ∀ r n, Motif.defects s r n ≤ bound r) := by
  rcases domain_cover head domain with rfl | ⟨t,mem,p,rfl⟩
  · have empty : Certified (seed []) := inactive (fun _ => rfl)
    exact ⟨empty.result.1,fun _ => empty.result.2⟩
  · have e := h.placed mem p
    exact ⟨e.1,fun outside => e.2 (fun z => outside ⟨t,z,p,rfl⟩)⟩

theorem Coverage.classification (h : Coverage) {s : Shape} (mem : s ∈ catalogue) (r : Nat) :
    Unbounded s r ↔ 5 ≤ r ∧ s ∈ named :=
  complete_iff (List.all_eq_true.mp h.rays s mem) r (fun p _ => (h.placed mem p).1)

theorem listed_unbounded {s : Shape} {r : Nat} (known : Listed s) (long : 5 ≤ r) :
    Unbounded s r := by
  obtain ⟨t,mem,eq⟩ := known
  exact (eq.transport r).mpr (named_large mem long).large

theorem Coverage.all_shapes (h : Coverage) {s : Shape} (domain : Domain (seed s))
    (r : Nat) : Unbounded s r ↔ 5 ≤ r ∧ Listed s :=
  ⟨h.necessary domain,fun z => listed_unbounded z.2 z.1⟩

theorem listed_simultaneous {s : Shape} (known : Listed s) (B : Nat) :
    ∃ p e, StandardFrom (seed (translates s p)) e ∧
      ∀ r, 5 ≤ r → B < Motif.defects (seed (translates s p)) r e := by
  obtain ⟨t,member,p,eq⟩ := known
  obtain ⟨q,flag⟩ := named_pair member
  obtain ⟨k,_,e,grows⟩ := grows_special flag B
  refine ⟨minus (later q k) p,e,?_⟩
  rw [translate_same eq,show plus (minus (later q k) p) p = later q k by simp [plus,minus]]
  exact grows

end Langton.Exclusion
