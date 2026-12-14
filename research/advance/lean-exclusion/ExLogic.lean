import ExSpecial

/-! In unrestricted translation problems distinguish a single trajectory
    with infinitely many defects from unboundedly many *finite* counts.
    The latter classification needs only the ray certificates. -/

namespace Langton.Exclusion

def HasFiniteCount (s : State) (r : Nat) : Prop := ∃ B, ∀ n, Motif.defects s r n ≤ B

def FiniteUnbounded (s : Shape) (r : Nat) : Prop :=
  ∀ B, ∃ p n, HasFiniteCount (seed (translates s p)) r ∧
    B < Motif.defects (seed (translates s p)) r n

theorem finite_of_standard {a : State} {e : Nat} (good : StandardFrom a e) (r : Nat) :
    HasFiniteCount a r := by
  refine ⟨e,?_⟩
  intro n
  have le (m : Nat) : Motif.defects a r m ≤ m := by
    rw [Motif.defects]
    exact Nat.le_trans (List.length_filter_le _ _) (Nat.le_of_eq List.length_range)
  by_cases h : e ≤ n
  · rw [Motif.defects_stable _ _ _ _ good h]
    exact le e
  · exact Nat.le_trans (le n) (by omega)

theorem named_large {s : Shape} (known : s ∈ named) {r : Nat} (hr : 5 ≤ r) :
    FiniteUnbounded s r := by
  obtain ⟨p,hp⟩ := named_pair known
  intro B
  obtain ⟨k,_,e,ok,large⟩ := grows_special hp B
  exact ⟨_,_,finite_of_standard ok r,large r hr⟩

theorem FiniteUnbounded.large {s : Shape} {r : Nat} (h : FiniteUnbounded s r) :
    Unbounded s r := by
  intro B
  obtain ⟨p,n,_,high⟩ := h B
  exact ⟨p,n,high⟩

theorem limited (s : Shape) (r : Nat) (l : List Site) :
    ∃ B, ∀ p ∈ l, HasFiniteCount (seed (translates s p)) r →
      ∀ n, Motif.defects (seed (translates s p)) r n ≤ B := by
  induction l with
  | nil => exact ⟨0,by simp⟩
  | cons p l ih =>
    obtain ⟨base,rest⟩ := ih
    by_cases hp : HasFiniteCount (seed (translates s p)) r
    · obtain ⟨b,first⟩ := hp
      refine ⟨base+b,?_⟩
      intro q hq fin n
      rcases List.mem_cons.mp hq with rfl | qmem
      · exact Nat.le_trans (first n) (by omega)
      · exact Nat.le_trans (rest q qmem fin n) (by omega)
    · refine ⟨base,?_⟩
      intro q hq fin n
      rcases List.mem_cons.mp hq with rfl | qmem
      · contradiction
      · exact rest q qmem fin n

theorem all_far {s : Shape} (proof : classified s) {p : Site} (outside : p ∉ direct s) :
    (∃ e, StandardFrom (seed (translates s p)) e) ∧
    (s ∉ named → ∀ r n, Motif.defects (seed (translates s p)) r n ≤ bound r) := by
  rcases trichotomy proof p with ordinary | direct | ⟨b,special,k,rfl⟩
  · exact ⟨ordinary.imp (fun _ h => h.1),fun _ _ _ => defects_le ordinary _ _⟩
  · contradiction
  · exact ⟨converges_special special k,fun h => False.elim (h (pair_named special))⟩

theorem finite_iff {s : Shape} (proof : classified s) (r : Nat) :
    FiniteUnbounded s r ↔ 5 ≤ r ∧ s ∈ named := by
  refine ⟨?_,fun h => named_large h.2 h.1⟩
  intro large
  refine ⟨large.large.long,?_⟩
  apply Classical.byContradiction
  intro ordinary
  obtain ⟨base,lim⟩ := limited s r (direct s)
  obtain ⟨p,n,fin,big⟩ := large (base+bound r)
  by_cases h : p ∈ direct s
  · have := lim p h fin n
    omega
  · have := (all_far proof h).2 ordinary r n
    omega

theorem full_iff {s : Shape} (proof : classified s) (r : Nat) :
    Unbounded s r ↔ (5 ≤ r ∧ s ∈ named) ∨
      ∃ p ∈ direct s, ¬ HasFiniteCount (seed (translates s p)) r := by
  constructor
  · intro large
    by_cases failed : ∃ p ∈ direct s, ¬ HasFiniteCount (seed (translates s p)) r
    · exact Or.inr failed
    left
    apply (finite_iff proof r).mp
    intro B
    obtain ⟨p,n,h⟩ := large B
    refine ⟨p,n,?_,h⟩
    by_cases direct : p ∈ Exclusion.direct s
    · exact Classical.byContradiction (fun no => failed ⟨p,direct,no⟩)
    · obtain ⟨e,ok⟩ := (all_far proof direct).1
      exact finite_of_standard ok _
  · rintro (⟨long,known⟩ | ⟨p,_,infinite⟩)
    · exact (named_large known long).large
    · intro B
      apply Classical.byContradiction
      intro no
      exact infinite ⟨B,fun n => Nat.le_of_not_gt (fun gt => no ⟨p,n,gt⟩)⟩

theorem classified_all {s : Shape} (proof : classified s) (finite : checkNear s)
    (p : Site) :
    (∃ e, StandardFrom (seed (translates s p)) e) ∧
    (s ∉ named → ∀ r n, Motif.defects (seed (translates s p)) r n ≤ bound r) := by
  by_cases h : p ∈ direct s
  · have ordinary := prompt_certified (near_sound (List.all_eq_true.mp finite p h))
    exact ⟨ordinary.imp (fun _ e => e.1),fun _ _ _ => defects_le ordinary _ _⟩
  · exact all_far proof h

theorem complete_iff {s : Shape} (proof : classified s) (r : Nat)
    (convergence : ∀ p ∈ direct s, ∃ e, StandardFrom (seed (translates s p)) e) :
    Unbounded s r ↔ 5 ≤ r ∧ s ∈ named := by
  rw [full_iff proof]
  refine or_iff_left ?_
  rintro ⟨p,hp,fail⟩
  obtain ⟨_,e⟩ := convergence _ hp
  exact fail (finite_of_standard e _)

end Langton.Exclusion
