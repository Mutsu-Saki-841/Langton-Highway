import ExAllRays
import ExIdentity

/-! Conclusions not requiring any of the long bounded-placement batches. -/

namespace Langton.Exclusion

theorem far_checked {s : Shape} (h : s ∈ catalogue) : classified s :=
  List.all_eq_true.mp ExAllRays_ok _ h

theorem finite_classification {s : Shape} (dom : Domain (seed s)) (r : Nat) :
    FiniteUnbounded s r ↔ 5 ≤ r ∧ Listed s := by
  constructor
  · intro high
    rcases domain_cover rfl dom with eq | ⟨t,mem,p,eq⟩
    · exact False.elim (empty_bounded eq r high.large)
    have highT : FiniteUnbounded t r := by
      intro B
      obtain ⟨a,n,h⟩ := high B
      rw [translate_same eq] at h
      exact ⟨_,_,h⟩
    exact ⟨high.large.long,t,((finite_iff (far_checked mem) r).mp highT).2,p,eq⟩
  · rintro ⟨long,listed⟩ B
    obtain ⟨p,e,std,high⟩ := listed_simultaneous listed B
    exact ⟨p,e,finite_of_standard std r,high _ long⟩

theorem far_reduction {s : Shape} (mem : s ∈ catalogue) (r : Nat) :
    Unbounded s r ↔ (5 ≤ r ∧ s ∈ named) ∨
      ∃ p ∈ direct s, ¬ HasFiniteCount (seed (translates s p)) r :=
  full_iff (far_checked mem) r

def ArbitrarilyFar (s : Shape) (p : Site) (r : Nat) : Prop :=
  ∀ B I, ∃ i ≥ I, ∃ n, B < Motif.defects (seed (translates s (later p i))) r n

private theorem escape (p : Site) (l : List Site) :
    ∃ I, ∀ i ≥ I, later p i ∉ l := by
  induction l with
  | nil => exact ⟨0,by simp⟩
  | cons a l ih =>
    obtain ⟨I,low⟩ := ih
    refine ⟨I+(p.1-a.1).toNat+1,?_⟩
    intro i hi
    have ne : later p i ≠ a := by
      intro h
      have x := congrArg Prod.fst h
      simp only [later] at x
      omega
    simpa only [List.mem_cons,ne,false_or] using low i (by omega)

theorem distant_iff {s : Shape} (mem : s ∈ catalogue) (p : Site) (r : Nat) :
    ArbitrarilyFar s p r ↔ 5 ≤ r ∧ ∃ b, (s,b) ∈ special ∧ Meet p b := by
  constructor
  · intro high
    have large : Unbounded s r := by
      intro B
      obtain ⟨i,_,n,count⟩ := high B 0
      exact ⟨_,_,count⟩
    obtain ⟨I,absent⟩ := escape p (direct s)
    obtain ⟨i,hi,n,above⟩ := high (bound r) I
    rcases trichotomy (far_checked mem) (later p i) with low | small | ⟨b,hb,j,eq⟩
    · exact False.elim (Nat.not_lt_of_le (defects_le low n r) above)
    · exact False.elim (absent _ hi small)
    · exact ⟨large.long,b,hb,i,j,eq⟩
  · rintro ⟨long,b,hb,meet⟩ B I
    obtain ⟨J,ok⟩ := along_meeting hb meet long B
    exact ⟨I+J,by omega,ok _ (by omega)⟩

theorem tends_iff {s : Shape} (mem : s ∈ catalogue) (p : Site) (r : Nat) :
    TendsToInfinity s p r ↔ 5 ≤ r ∧ ∃ b, (s,b) ∈ special ∧ Meet p b := by
  constructor
  · intro tends
    apply (distant_iff mem p r).mp
    intro B I
    obtain ⟨J,ok⟩ := tends B
    exact ⟨I+J,by omega,ok _ (by omega)⟩
  · rintro ⟨long,b,hb,meet⟩
    exact along_meeting hb meet long

end Langton.Exclusion
