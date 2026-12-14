import ExProgression

/-! Finite arithmetic tests for all integer velocities. The test scans the
    eighteen specified rows, one candidate shift per input list entry.
    It never runs an ant or searches a sequence for a hit. -/

namespace Langton.Exclusion

/-- Equal diagonal line, parity, and a half-line condition only at speed zero. -/
def congruent (p b : Site) (d : Nat) : Bool :=
  let z := p.1 - b.1
  decide (z = p.2 - b.2 ∧ (d%2 = 1 ∨ z%2 = 0) ∧ (0 < d ∨ z ≤ 0))

/-- For positive d, stepping |z| times always suffices in the admissible
    residue class. At d=0 only membership of the starting point matters. -/
theorem congruent_iff (p b : Site) (d : Nat) :
    congruent p b d = true ↔ ∃ i j, point p (diagonal d) i = later b j := by
  simp only [congruent,decide_eq_true_eq]
  constructor
  · rintro ⟨line,par,side⟩
    let i := (p.1 - b.1).natAbs
    have large : p.1-b.1 ≤ ((i*d:Nat):Int) := by
      rcases side with h | h
      · have ge := Nat.mul_le_mul_left i h
        rw [Nat.mul_one] at ge
        unfold i at *
        omega
      · omega
    have mod : (i*d)%2 = i%2 := by
      rw [Nat.mul_mod]
      rcases par with h | h
      · simp [h]
      · have bit : i%2 = 0 := by unfold i; omega
        simp [bit]
    let j := ((((i*d:Nat):Int) - (p.1-b.1))/2).toNat
    refine ⟨i,j,?_⟩
    rw [point_diag]
    simp only [later,Prod.mk.injEq]
    unfold j i at *
    omega
  · rintro ⟨i,j,eq⟩
    rw [point_diag] at eq
    simp only [later,Prod.mk.injEq] at eq
    refine ⟨by omega,?_,?_⟩
    · by_cases even : d%2 = 0
      · have z : (i*d)%2 = 0 := by rw [Nat.mul_mod,even]; simp
        omega
      · omega
    · by_cases zero : d = 0
      · simp [zero] at eq
        omega
      · omega

def shifts (s t : Shape) : List Site := s.map (fun q => minus q (t.headD (0,0)))

theorem same_iff (s t : Shape) : sameSet s t = true ↔ seed s = seed t := by
  refine ⟨sameSet_seed,?_⟩
  intro eq
  have iff (q : Site) : q ∈ s ↔ q ∈ t := by
    rw [← List.contains_iff_mem,← List.contains_iff_mem]
    exact iff_of_eq (congrArg (fun u : State => u.tape q = true) eq)
  simp only [sameSet,Bool.and_eq_true,List.all_eq_true,List.contains_iff_mem]
  exact ⟨fun q => (iff q).mp,fun q => (iff q).mpr⟩

theorem shifts_complete {s t : Shape} {b a : Site}
    (row : (t,b) ∈ special) (base : seed s = seed (translates t a)) : a ∈ shifts s t := by
  have pins : ∀ e ∈ special, e.1.headD (0,0) ∈ e.1 := by decide +kernel
  have same := (same_iff s (translates t a)).mpr base
  have subset := List.all_eq_true.mp ((Bool.and_eq_true _ _).mp same).2
  have member : plus a (t.headD (0,0)) ∈ s := List.contains_iff_mem.mp
    (subset _ (List.mem_map.mpr ⟨_,pins _ row,rfl⟩))
  exact List.mem_map.mpr ⟨_,member,by simp [minus,plus]⟩

/-- Works with unsorted input, repeated points, and empty input. -/
def hitTest (s : Shape) (p : Site) (d : Nat) : Bool :=
  special.any fun e => (shifts s e.1).any fun a =>
    sameSet s (translates e.1 a) && congruent (plus p a) e.2 d

theorem hitTest_iff (s : Shape) (p : Site) (d : Nat) :
    hitTest s p d = true ↔ Hit s p (diagonal d) := by
  rw [hits_description]
  simp only [hitTest,List.any_eq_true,Bool.and_eq_true,same_iff,congruent_iff]
  constructor
  · rintro ⟨e,row,a,_,eq,hit⟩
    exact ⟨e.1,special_mem row,a,eq,e.2,row,hit⟩
  · rintro ⟨t,_,a,eq,b,row,hit⟩
    exact ⟨(t,b),row,a,shifts_complete row eq,eq,hit⟩

theorem at_zero (s : Shape) (p : Site) :
    hitTest s p 0 = true ↔ Flagged (seed (translates s p)) := by
  rw [hitTest_iff]
  simp [Hit,point,diagonal]

def strideSize (u : Site) : Nat := (-u.1).toNat

def unboundedTest (s : Shape) (p u : Site) (r : Nat) : Bool :=
  let d := strideSize u
  decide (5 ≤ r ∧ 0 < d ∧ u = diagonal d) && hitTest s p d

def divergenceTest (s : Shape) (p u : Site) (r : Nat) : Bool :=
  unboundedTest s p u r && decide (strideSize u % 2 = 0)

theorem readStride (d : Nat) : strideSize (diagonal d) = d := by
  simp [strideSize,diagonal]

theorem unbounded_code (s : Shape) (p u : Site) (r : Nat) :
    unboundedTest s p u r = true ↔
      5 ≤ r ∧ (∃ d, 0 < d ∧ u = diagonal d) ∧ Hit s p u := by
  simp only [unboundedTest,Bool.and_eq_true,decide_eq_true_eq,hitTest_iff]
  constructor
  · rintro ⟨⟨long,pos,line⟩,hit⟩
    rw [←line] at hit
    exact ⟨long,⟨_,pos,line⟩,hit⟩
  · rintro ⟨long,⟨d,pos,rfl⟩,hit⟩
    rw [readStride]
    exact ⟨⟨long,pos,rfl⟩,hit⟩

theorem divergence_code (s : Shape) (p u : Site) (r : Nat) :
    divergenceTest s p u r = true ↔
      5 ≤ r ∧ (∃ d, 0 < d ∧ d%2 = 0 ∧ u = diagonal d) ∧ Hit s p u := by
  simp only [divergenceTest,Bool.and_eq_true,decide_eq_true_eq,unbounded_code]
  constructor
  · rintro ⟨⟨long,⟨d,pos,rfl⟩,hit⟩,par⟩
    rw [readStride] at par
    exact ⟨long,⟨d,pos,par,rfl⟩,hit⟩
  · rintro ⟨long,⟨d,pos,par,rfl⟩,hit⟩
    rw [readStride]
    exact ⟨⟨long,⟨d,pos,rfl⟩,hit⟩,par⟩

end Langton.Exclusion
