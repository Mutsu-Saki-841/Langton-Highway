import MainRays
import ExParity
import ExSpace
import ExAllNear

namespace Langton.Exclusion

theorem verified : Coverage := ⟨ExAllNear_ok,ExAllRays_ok⟩

/-- Every admissible tape enters. The same bound works for all shapes
    outside the eighteen named translation classes. -/
theorem all_enter {s : State} (head : s.head = origin) (domain : Domain s) :
    (∃ e, StandardFrom s e) ∧
    (¬ SpecialState s → ∀ r n, Motif.defects s r n ≤ (r-21+1)*400020) :=
  verified.entry head domain

/-- The exact classification for a normalized member of the catalogue. -/
theorem catalogue_iff {s : Shape} (mem : s ∈ catalogue) (r : Nat) :
    Unbounded s r ↔ 5 ≤ r ∧ s ∈ named := verified.classification mem r

/-- The exact classification without a normalization hypothesis. -/
theorem classification {s : Shape} (domain : Domain (seed s)) (r : Nat) :
    Unbounded s r ↔ 5 ≤ r ∧ Listed s := verified.all_shapes domain r

theorem sharp_side (d : Int) (r : Nat) :
    (∃ s b, InRectangle (seed s) b d d ∧ Unbounded s r) ↔ 4 ≤ d ∧ 5 ≤ r :=
  verified.sharp_side d r

theorem sharp_area (A : Int) (r : Nat) :
    (∃ s b w h, 0 < w ∧ 0 < h ∧ w*h ≤ A ∧ InRectangle (seed s) b w h ∧
      Unbounded s r) ↔ 12 ≤ A ∧ 5 ≤ r := verified.sharp_area A r

theorem sharp_square_mass (m r : Nat) :
    (∃ s b, InRectangle (seed s) b 4 4 ∧ AtMost (seed s) m ∧ Unbounded s r) ↔
      5 ≤ m ∧ 5 ≤ r := verified.sharp_square_mass m r

theorem area_minimizers {s : Shape} {b : Site} {w h : Int}
    (hw : 0 < w) (hh : 0 < h) (area : w*h ≤ 12)
    (box : InRectangle (seed s) b w h) (r : Nat) :
    Unbounded s r ↔ 5 ≤ r ∧
      (Equivalent s (decoded 0x1176) ∨ Equivalent s (decoded 0x1437)) := by
  constructor
  · intro large
    have dom : Domain (seed s) := Or.inr (Or.inl ⟨b,w,h,hw,hh,area,box⟩)
    obtain ⟨_,_,le,eq⟩ := geometry_lower ((classification dom r).mp large).2 box
    exact ⟨large.long,eq (by omega)⟩
  · rintro ⟨long,e|e⟩
    · exact (e.transport r).mpr (area_witnesses _ long 0x1176 (by decide)).2
    · exact (e.transport r).mpr (area_witnesses _ long 0x1437 (by decide)).2

theorem mass_minimizers {s : Shape} {b : Site}
    (box : InRectangle (seed s) b 4 4) (few : AtMost (seed s) 5) (r : Nat) :
    Unbounded s r ↔ 5 ≤ r ∧
      (Equivalent s (decoded 0x9602) ∨ Equivalent s (decoded 0x4238)) := by
  constructor
  · intro large
    have dom : Domain (seed s) := Or.inl ⟨b,box⟩
    exact ⟨large.long,(amount_lower ((classification dom r).mp large).2 few).2 rfl⟩
  · rintro ⟨long,e|e⟩
    · exact (e.transport r).mpr (square_witnesses _ long 0x9602 (by decide)).2.2
    · exact (e.transport r).mpr (square_witnesses _ long 0x4238 (by decide)).2.2

/-- An actual tape with more defects than the common bound fixes the
    exceptional row and its offset uniquely, even across different masks. -/
theorem high_unique {s : State} (head : s.head = origin) (dom : Domain s) {r n : Nat}
    (high : (r-21+1)*400020 < Motif.defects s r n) :
    ∃ e ∈ special, ∃ k, s = seed (translates e.1 (later e.2 k)) ∧
      ∀ f ∈ special, ∀ j, s = seed (translates f.1 (later f.2 j)) → e = f ∧ k = j := by
  rcases verified.locations head dom with low | ⟨e,he,k,eq⟩
  · exact False.elim (Nat.not_lt_of_le (defects_le low n r) high)
  · exact ⟨e,he,k,eq,fun f hf _ e' => distinct_locations he hf (eq.symm.trans e')⟩

theorem off_tails {s : State} (head : s.head = origin) (dom : Domain s)
    (outside : ¬ Flagged s) (r n : Nat) :
    Motif.defects s r n ≤ (r-21+1)*400020 :=
  (verified.exclusion head dom outside).2 r n

theorem ray_iff {s : Shape} (mem : s ∈ catalogue) (p : Site) (r : Nat) :
    GrowingRay s p r ↔ 5 ≤ r ∧ ∃ b, (s,b) ∈ special ∧ Meet p b :=
  verified.ray_iff mem p r

theorem growth_iff {s : Shape} (mem : s ∈ catalogue) (p : Site) (r : Nat) :
    GrowingRay s p r ↔ TendsToInfinity s p r :=
  verified.growth mem p r

/-- No restriction on position, velocity, shape ordering or the
    multiplicity of cells in the input list. -/
theorem direction_iff {s : Shape} (dom : Domain (seed s)) (p u : Site) (r : Nat) :
    UnboundedOn s p u r ↔ 5 ≤ r ∧ (∃ d, 0 < d ∧ u = diagonal d) ∧ Hit s p u :=
  verified.direction_iff dom p u r

theorem divergence_iff {s : Shape} (dom : Domain (seed s)) (p u : Site) (r : Nat) :
    TendsOn s p u r ↔ 5 ≤ r ∧
      (∃ d, 0 < d ∧ d%2 = 0 ∧ u = diagonal d) ∧ Hit s p u :=
  verified.divergence_iff dom p u r

theorem zero_step {s : Shape} (dom : Domain (seed s)) (p : Site) (r : Nat) :
    ∃ B, ∀ i n, Motif.defects (seed (translates s (point p (0,0) i))) r n ≤ B :=
  verified.zero_step dom p r

theorem alternation {s : Shape} {p : Site} {d i : Nat}
    (odd : d%2 = 1) (hit : Flagged (seed (translates s (point p (diagonal d) i))))
    (k : Nat) :
    (∃ e, StandardFrom (seed (translates s (point p (diagonal d) (i+2*k)))) e ∧
      ∀ r, 5 ≤ r → k-9 ≤
        Motif.defects (seed (translates s (point p (diagonal d) (i+2*k)))) r e) ∧
    (∀ r n, Motif.defects (seed (translates s (point p (diagonal d) (i+2*k+1)))) r n
      ≤ bound r) :=
  verified.alternation odd hit k

theorem unit_odd (k r n : Nat) :
    Motif.defects (unitWalk (2*k+1)) r n ≤ bound r := by
  have row : (decoded 0x1176,(-150,-123)) ∈ special := by decide
  have meet : point (-150,-123) (diagonal 1) 0 = later (-150,-123) 0 := by decide
  have q := verified.odd_skips member1176 row (by decide : 1%2 = 1) meet k r n
  simpa only [Nat.zero_add,unitWalk] using q

theorem spatial_iff {s : State} (head : s.head = origin) (dom : Domain s) {r B : Nat}
    (long : 5 ≤ r) (big : bound r ≤ B)
    (far : ∃ q, s.tape q = true ∧ Outside B q) :
    (∃ n, B < Motif.defects s r n) ↔ Flagged s :=
  verified.spatial_iff head dom long big far

theorem radius_iff {s : State} {b : Site}
    (head : s.head = origin) (dom : Domain s) (corner : TightCorner s b) {r B : Nat}
    (long : 5 ≤ r) (big : bound r ≤ B) (far : 2*B < radius b + 425) :
    (∃ n, B < Motif.defects s r n) ↔ Flagged s :=
  verified.radius_iff head dom corner long big far

/-- Finite tests with no search over an infinite arithmetic progression. -/
theorem unbounded_test {s : Shape} (dom : Domain (seed s)) (p u : Site) (r : Nat) :
    unboundedTest s p u r = true ↔ UnboundedOn s p u r :=
  (unbounded_code s p u r).trans (verified.direction_iff dom p u r).symm

theorem divergence_test {s : Shape} (dom : Domain (seed s)) (p u : Site) (r : Nat) :
    divergenceTest s p u r = true ↔ TendsOn s p u r :=
  (divergence_code s p u r).trans (verified.divergence_iff dom p u r).symm

/-- At stride zero the hit test can also recognize a single placement
    above threshold, provided one initial black cell is sufficiently far. -/
theorem spatial_test {s : Shape} (dom : Domain (seed s)) {r B : Nat}
    (long : 5 ≤ r) (big : bound r ≤ B) (far : ∃ q ∈ s, Outside B q) :
    hitTest s (0,0) 0 = true ↔ ∃ n, B < Motif.defects (seed s) r n := by
  obtain ⟨q,hq,pos⟩ := far
  have zero : translates s (0,0) = s := by
    have e : plus (0,0) = id := by funext p; simp [plus]
    simp [translates,e]
  rw [at_zero,zero]
  exact (verified.spatial_iff rfl dom long big ⟨q,List.contains_iff_mem.mpr hq,pos⟩).symm

end Langton.Exclusion
