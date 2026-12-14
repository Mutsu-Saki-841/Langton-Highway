import ExSizes
import ExReport

/-! Exceptions as actual placements and as one-parameter rays. -/

namespace Langton.Exclusion

/-- Two lattice rays in direction (-2,-2) eventually meet.
    Parallelism alone would miss the parity constraint. -/
def Meet (p b : Site) : Prop := ∃ i j, later p i = later b j

def GrowingRay (s : Shape) (p : Site) (r : Nat) : Prop :=
  ∀ B, ∃ i n, B < Motif.defects (seed (translates s (later p i))) r n

def TendsToInfinity (s : Shape) (p : Site) (r : Nat) : Prop :=
  ∀ B, ∃ I, ∀ i ≥ I, ∃ n, B < Motif.defects (seed (translates s (later p i))) r n

/-- A single lower bound tending to infinity works along all eighteen
    exceptional rays, at every step k and for every length at least five. -/
theorem along_special {s : Shape} {b : Site} (h : (s,b) ∈ special) (k : Nat) :
    ∃ n, StandardFrom (seed (translates s (later b k))) n ∧
      ∀ r, 5 ≤ r → k-9 ≤ Motif.defects (seed (translates s (later b k))) r n := by
  rcases linked h with ⟨j,m,eq⟩ | ⟨m,eq⟩
  · rw [eq]
    refine ⟨_,(Short.exact_all j (m+k)).1,?_⟩
    intro r hr
    exact Nat.le_trans (by unfold Motif.shortTotal; omega)
      (Motif.short_lower j r (m+k) _ hr (Nat.le_refl _))
  · rw [eq]
    refine ⟨_,(Deep.exact_all (m+k)).1,?_⟩
    intro r hr
    exact Nat.le_trans (by unfold Motif.deepTotal; omega)
      (Motif.deep_lower r (m+k) _ hr (Nat.le_refl _))

theorem along_meeting {s : Shape} {b p : Site} (mem : (s,b) ∈ special)
    (meet : Meet p b) {r : Nat} (long : 5 ≤ r) : TendsToInfinity s p r := by
  obtain ⟨i,j,eq⟩ := meet
  intro B
  refine ⟨i+B+10,?_⟩
  intro a ha
  have shift : later p a = later b (j+(a-i)) := by
    simp only [later,Prod.mk.injEq] at *
    constructor <;> omega
  rw [shift]
  obtain ⟨n,_,large⟩ := along_special mem (j+(a-i))
  exact ⟨n,Nat.lt_of_lt_of_le (by omega) (large _ long)⟩

theorem TendsToInfinity.growing {s : Shape} {p : Site} {r : Nat}
    (h : TendsToInfinity s p r) : GrowingRay s p r := by
  intro B
  obtain ⟨i,hi⟩ := h B
  exact ⟨i,hi i (Nat.le_refl _)⟩

theorem Coverage.ray_iff (h : Coverage) {s : Shape} (mem : s ∈ catalogue)
    (p : Site) (r : Nat) :
    GrowingRay s p r ↔ 5 ≤ r ∧ ∃ b, (s,b) ∈ special ∧ Meet p b := by
  constructor
  · intro high
    have large : Unbounded s r := by
      intro B
      obtain ⟨i,n,count⟩ := high B
      exact ⟨_,_,count⟩
    obtain ⟨i,n,above⟩ := high (bound r)
    rcases h.or_tail mem (later p i) with low | ⟨b,hb,j,eq⟩
    · exact False.elim (Nat.not_lt_of_le (defects_le low n r) above)
    · exact ⟨large.long,b,hb,i,j,eq⟩
  · rintro ⟨long,b,hb,meet⟩
    exact (along_meeting hb meet long).growing

theorem Coverage.growth (h : Coverage) {s : Shape} (mem : s ∈ catalogue)
    (p : Site) (r : Nat) : GrowingRay s p r ↔ TendsToInfinity s p r := by
  constructor
  · intro high
    obtain ⟨long,_,hb,meet⟩ := (h.ray_iff mem p r).mp high
    exact along_meeting hb meet long
  · exact TendsToInfinity.growing

end Langton.Exclusion
