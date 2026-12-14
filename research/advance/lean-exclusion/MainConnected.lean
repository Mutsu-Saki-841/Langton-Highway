import ExSeven

namespace Langton.Exclusion

/-- No normalization, order or uniqueness condition on the input list
    is needed. The cardinality is that of its exact black support. -/
theorem connected_classification {s : Shape} (conn : FourConnected (seed s))
    (few : AtMost (seed s) 7) (r : Nat) :
    Unbounded s r ↔ 5 ≤ r ∧ Equivalent s (decoded 0x1176) := by
  constructor
  · intro big
    rcases connected_cover rfl conn few with eq | ⟨t,ht,p,e⟩
    · exact False.elim (empty_bounded eq _ big)
    have shift : Equivalent s t := ⟨p,e⟩
    obtain ⟨long,rfl⟩ := (connected_iff ht r).mp ((shift.transport r).mp big)
    exact ⟨long,shift⟩
  · rintro ⟨long,eq⟩
    exact (eq.transport r).mpr (positive1176 r long)

end Langton.Exclusion
