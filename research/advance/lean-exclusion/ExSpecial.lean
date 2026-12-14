import ExAbstract
import Motif

/-! The flagged frontier pairs agree site by site with the established
    short and deep families, including their first frontier index. -/

namespace Langton.Exclusion

def cells17 (j : Fin 17) := Deep.maskCells (Short.row j).mask (Short.row j).anchor

def shortCase (j : Fin 17) : Shape × Site :=
  (decoded (Short.row j).mask,normalize (Short.row j).anchor)

def deepCase : Shape × Site := (decoded 0x4238,normalize (-146,-117))

def offset (j : Fin 17) : Nat := if j.val < 9 then 3 else 2

set_option maxHeartbeats 900000 in
theorem identify :
    special = (List.finRange 17).map shortCase ++ [deepCase] ∧
    (∀ j : Fin 17, sameSet (translates (shortCase j).1 (shortCase j).2)
      (stepCells (cells17 j) (offset j)) = true) ∧
    sameSet (translates deepCase.1 deepCase.2) (stepCells Deep.initialCells 3) = true := by
  decide +kernel

theorem special_iff (e : Shape × Site) :
    e ∈ special ↔ (∃ j, shortCase j = e) ∨ e = deepCase := by
  simp [identify.1]

theorem short_eq (j : Fin 17) (k : Nat) :
    seed (translates (shortCase j).1 (later (shortCase j).2 k)) =
      Short.seed j (offset j+k) :=
  later_seed (s:=(shortCase j).1) (p:=(shortCase j).2) (l:=cells17 j)
    (j:=offset j) (identify.2.1 j) k

theorem deep_eq (k : Nat) :
    seed (translates deepCase.1 (later deepCase.2 k)) = Deep.seed (3+k) :=
  later_seed (s:=deepCase.1) (p:=deepCase.2) (l:=Deep.initialCells)
    (j:=3) identify.2.2 k

theorem linked {s : Shape} {p : Site} (h : (s,p) ∈ special) :
    (∃ j : Fin 17, ∃ m : Nat, ∀ k,
      seed (translates s (later p k)) = Short.seed j (m+k)) ∨
    (∃ m : Nat, ∀ k, seed (translates s (later p k)) = Deep.seed (m+k)) := by
  rcases (special_iff _).mp h with ⟨j,eq⟩ | eq
  · left
    refine ⟨j,offset j,?_⟩
    have f := short_eq j
    rw [eq] at f
    exact f
  · right
    have f := deep_eq
    rw [←eq] at f
    exact ⟨3,f⟩

theorem converges_special {s : Shape} {p : Site} (h : (s,p) ∈ special) (k : Nat) :
    ∃ e, StandardFrom (seed (translates s (later p k))) e := by
  rcases linked h with ⟨j,m,eq⟩ | ⟨m,eq⟩
  · rw [eq]; exact ⟨_,(Short.exact_all j (m+k)).1⟩
  · rw [eq]; exact ⟨_,(Deep.exact_all (m+k)).1⟩

/-- The same placement beats a requested mark for every length ≥ 5.
    The anchor can be required to be as distant as desired. -/
theorem grows_special {s : Shape} {p : Site} (h : (s,p) ∈ special) (B : Nat) :
    ∃ k ≥ B, ∃ e, StandardFrom (seed (translates s (later p k))) e ∧
      ∀ r, 5 ≤ r → B < Motif.defects (seed (translates s (later p k))) r e := by
  rcases linked h with ⟨j,m,eq⟩ | ⟨m,eq⟩
  · refine ⟨B+1,by omega,?_⟩
    rw [eq]
    refine ⟨_,(Short.exact_all j _).1,?_⟩
    intro r hr
    exact Nat.lt_of_lt_of_le (by unfold Motif.shortTotal; omega)
      (Motif.short_lower j r (m+(B+1)) _ hr (Nat.le_refl _))
  · refine ⟨10*(B+1),by omega,?_⟩
    rw [eq]
    refine ⟨_,(Deep.exact_all _).1,?_⟩
    intro r hr
    exact Nat.lt_of_lt_of_le (by unfold Motif.deepTotal; omega)
      (Motif.deep_lower r (m+10*(B+1)) _ hr (Nat.le_refl _))

end Langton.Exclusion
