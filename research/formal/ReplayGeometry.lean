import Replay
import Transfer

/-!
Geometry of every translate used in the 0x1176 family. All arguments in this
file use ordinary kernel proofs, independently of the finite orbit checks.
-/
namespace Langton

/-- A complete duplicate-free enumeration of the black support. -/
def SevenBlack (s : State) : Prop :=
  ∃ cells : List Point, cells.Nodup ∧ cells.length = 7 ∧
    ∀ p, s.tape p = true ↔ p ∈ cells

abbrev FourAdjacent (p q : Point) : Prop :=
  (p.1 - q.1).natAbs + (p.2 - q.2).natAbs = 1

/-- Every vertex, including each endpoint, has to be black in s. -/
inductive BlackPath (s : State) : Point → Point → Prop where
  | stay {p} : s.tape p = true → BlackPath s p p
  | link {p q} : s.tape p = true → s.tape q = true → FourAdjacent p q → BlackPath s p q
  | join {p q r} : BlackPath s p q → BlackPath s q r → BlackPath s p r

def FourConnected (s : State) : Prop :=
  ∀ p q, s.tape p = true → s.tape q = true → BlackPath s p q

/-- The lower-left corner is included, the upper and right limits excluded. -/
def InRectangle (s : State) (a : Point) (width tall : Int) : Prop :=
  ∀ p, s.tape p = true →
    a.1 ≤ p.1 ∧ p.1 < a.1 + width ∧ a.2 ≤ p.2 ∧ p.2 < a.2 + tall

/-- Both the attainable size and the coordinatewise lower bound. -/
def Box3x4 (s : State) : Prop :=
  (∃ a, InRectangle s a 3 4) ∧
  ∀ a w h, InRectangle s a w h → 3 ≤ w ∧ 4 ≤ h

private def moved (k : Nat) (p : Point) : Point :=
  (p.1 - 2 * (k : Int), p.2 - 2 * (k : Int))

private theorem moved_color (k : Nat) (s : State) (p : Point) :
    (shiftSeed k s).tape (moved k p) = s.tape p := by
  simp [shiftSeed, moved]

private theorem moved_support (k : Nat) (p : Point) :
    (shiftSeed k seed1176).tape p = true ↔ p ∈ seed1176Cells.map (moved k) := by
  rw [List.mem_map]
  constructor
  · intro hp
    refine ⟨(p.1 + 2 * (k : Int), p.2 + 2 * (k : Int)), List.contains_iff_mem.mp hp, ?_⟩
    simp [moved]
  · rintro ⟨q, hq, rfl⟩
    rw [moved_color]
    exact List.contains_iff_mem.mpr hq

private theorem seven (k : Nat) : SevenBlack (shiftSeed k seed1176) := by
  refine ⟨seed1176Cells.map (moved k), ?_, by simp [seed1176Cells], moved_support k⟩
  have hx : List.Pairwise (· ≠ ·) seed1176Cells := by decide
  apply List.pairwise_map.mpr
  apply hx.imp
  intro p q hpq h
  apply hpq
  simp only [moved, Prod.mk.injEq] at h
  apply Prod.ext <;> omega

private theorem reverse_path {s : State} {p q : Point} (h : BlackPath s p q) :
    BlackPath s q p := by
  induction h with
  | stay e => exact .stay e
  | link a b near =>
    exact .link b a (by unfold FourAdjacent at *; omega)
  | join _ _ ih₁ ih₂ => exact .join ih₂ ih₁

private theorem moved_path (k : Nat) {s : State} {p q : Point} (h : BlackPath s p q) :
    BlackPath (shiftSeed k s) (moved k p) (moved k q) := by
  induction h with
  | stay e => exact .stay (by rw [moved_color]; exact e)
  | link a b near =>
    apply BlackPath.link
    · rw [moved_color]; exact a
    · rw [moved_color]; exact b
    · simp only [moved, FourAdjacent] at *
      omega
  | join _ _ ih₁ ih₂ => exact .join ih₁ ih₂

private theorem from_center (p : Point) (hp : p ∈ seed1176Cells) :
    BlackPath seed1176 (-41,-14) p := by
  have south : BlackPath seed1176 (-41,-14) (-41,-15) :=
    .link (by decide) (by decide) (by decide)
  have west : BlackPath seed1176 (-41,-14) (-42,-14) :=
    .link (by decide) (by decide) (by decide)
  have bend : BlackPath seed1176 (-41,-14) (-42,-13) :=
    .join west (.link (by decide) (by decide) (by decide))
  simp only [seed1176Cells, List.mem_cons, List.not_mem_nil, or_false] at hp
  rcases hp with rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact south
  · exact .join south (.link (by decide) (by decide) (by decide))
  · exact west
  · exact .stay (by decide)
  · exact .link (by decide) (by decide) (by decide)
  · exact bend
  · exact .join bend (.link (by decide) (by decide) (by decide))

private theorem connected (k : Nat) : FourConnected (shiftSeed k seed1176) := by
  intro p q hp hq
  obtain ⟨x, hx, rfl⟩ := List.mem_map.mp ((moved_support k p).mp hp)
  obtain ⟨y, hy, rfl⟩ := List.mem_map.mp ((moved_support k q).mp hq)
  exact moved_path k (.join (reverse_path (from_center x hx)) (from_center y hy))

private theorem bounding_box (k : Nat) : Box3x4 (shiftSeed k seed1176) := by
  constructor
  · refine ⟨moved k (-42,-15), ?_⟩
    intro p hp
    obtain ⟨q, hq, rfl⟩ := List.mem_map.mp ((moved_support k p).mp hp)
    have bound : ∀ x ∈ seed1176Cells,
        -42 ≤ x.1 ∧ x.1 ≤ -40 ∧ -15 ≤ x.2 ∧ x.2 ≤ -12 := by
      simp [seed1176Cells]
    have := bound q hq
    simp only [moved]
    omega
  · intro a w h box
    have upper := box (moved k (-42,-12)) (by rw [moved_color]; decide)
    have lower := box (moved k (-40,-15)) (by rw [moved_color]; decide)
    simp only [moved] at upper lower
    omega

theorem seed1176_geometry (k : Nat) :
    SevenBlack (shiftSeed k seed1176) ∧
    FourConnected (shiftSeed k seed1176) ∧
    Box3x4 (shiftSeed k seed1176) :=
  ⟨seven k, connected k, bounding_box k⟩

end Langton
