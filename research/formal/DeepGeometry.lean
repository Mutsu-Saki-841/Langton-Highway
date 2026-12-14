import DeepReplay
import ReplayGeometry

/-!
The formula uses the lower-left anchor of the occupied 4 by 4 box.
The box is tight on both axes. The stated mask is checked bit by bit.
-/
namespace Langton.Deep

def boxAnchor (n : Nat) : Point := (-146 - 2*(n:Int), -117 - 2*(n:Int))
def boxRadius (p : Point) : Nat := max p.1.natAbs p.2.natAbs

def FiveBlack (s : State) : Prop :=
  ∃ cells : List Point, cells.Nodup ∧ cells.length = 5 ∧
    ∀ p, s.tape p = true ↔ p ∈ cells

def Box4x4 (s : State) (a : Point) : Prop :=
  InRectangle s a 4 4 ∧
  ∀ b w h, InRectangle s b w h →
    4 ≤ w ∧ 4 ≤ h ∧ (w = 4 → b.1 = a.1) ∧ (h = 4 → b.2 = a.2)

/-- Bit i represents (i mod 4, i div 4) measured from the lower left. -/
def maskOffset (a : Point) (i : Nat) : Point :=
  (a.1 + ((i%4:Nat):Int), a.2 + ((i/4:Nat):Int))

def maskCells (m : Nat) (a : Point) : List Point :=
  ((List.range 16).filter m.testBit).map (maskOffset a)

theorem seed_support (n : Nat) (p : Point) :
    (seed n).tape p = true ↔ p ∈ initialCells.map (jumpPoint n) := by
  rw [List.mem_map]
  constructor
  · intro hp
    exact ⟨(p.1+2*(n:Int), p.2+2*(n:Int)), List.contains_iff_mem.mp hp, by simp [jumpPoint]⟩
  · rintro ⟨z,hz,rfl⟩
    simpa [seed, shiftSeed, jumpPoint] using hz

theorem seed_mask (n : Nat) (p : Point) :
    (seed n).tape p = true ↔ p ∈ maskCells 0x4238 (boxAnchor n) := by
  have base_mask : initialCells = maskCells 0x4238 (boxAnchor 0) := by decide
  have h : initialCells.map (jumpPoint n) = maskCells 0x4238 (boxAnchor n) := by
    rw [base_mask, maskCells, maskCells, List.map_map]
    apply List.map_congr_left
    intro i _
    apply Prod.ext <;> simp only [Function.comp_apply, jumpPoint, maskOffset, boxAnchor] <;> omega
  rw [seed_support, h]

theorem five_black (n : Nat) : FiveBlack (seed n) := by
  refine ⟨initialCells.map (jumpPoint n), ?_, by simp [initialCells], seed_support n⟩
  have h : List.Pairwise (· ≠ ·) initialCells := by decide
  apply List.pairwise_map.mpr
  apply h.imp
  intro p q hpq he
  apply hpq
  simp only [jumpPoint, Prod.mk.injEq] at he
  apply Prod.ext <;> omega

private theorem occupied (n : Nat) (p : Point) (hp : p ∈ initialCells) :
    (seed n).tape (jumpPoint n p) = true := by
  exact (seed_support _ _).mpr (List.mem_map.mpr ⟨_,hp,rfl⟩)

theorem exact_box (n : Nat) : Box4x4 (seed n) (boxAnchor n) := by
  constructor
  · intro p hp
    obtain ⟨q,hq,rfl⟩ := List.mem_map.mp ((seed_support _ _).mp hp)
    have bound : ∀ z ∈ initialCells,
        -146 ≤ z.1 ∧ z.1 ≤ -143 ∧ -117 ≤ z.2 ∧ z.2 ≤ -114 := by
      simp [initialCells]
    have := bound q hq
    simp only [boxAnchor, jumpPoint]
    omega
  · intro b w h box
    have bottomRight := box _ (occupied n (-143,-117) (by decide))
    have left := box _ (occupied n (-146,-116) (by decide))
    have top := box _ (occupied n (-144,-114) (by decide))
    simp only [jumpPoint] at bottomRight left top
    simp only [boxAnchor]
    omega

theorem radius_eq (n : Nat) : boxRadius (boxAnchor n) = 146 + 2*n := by
  simp only [boxRadius, boxAnchor]
  rw [Nat.max_eq_left (by omega)]
  omega

theorem seed_geometry (n : Nat) :
    FiveBlack (seed n) ∧ Box4x4 (seed n) (boxAnchor n) ∧
      boxRadius (boxAnchor n) = 146 + 2*n :=
  ⟨five_black n, exact_box n, radius_eq n⟩

end Langton.Deep
