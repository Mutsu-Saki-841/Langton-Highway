import Std
/-!
The infinite square grid. At time n one reads, turns, flips and moves.
Neither finite initial support nor any correctness condition on the word
is built into Path. No working set or approximate board is used here.
-/
set_option autoImplicit false
namespace Langton.Records

inductive Dir where
  | N | E | S | W
  deriving DecidableEq, Repr

def Dir.turn (h : Dir) (black : Bool) : Dir :=
  match h, black with
  | .N, false => .E
  | .E, false => .S
  | .S, false => .W
  | .W, false => .N
  | .N, true => .W
  | .W, true => .S
  | .S, true => .E
  | .E, true => .N

def Dir.dx : Dir → Int
  | .E => 1
  | .W => -1
  | _ => 0

def Dir.dy : Dir → Int
  | .N => 1
  | .S => -1
  | _ => 0

abbrev Board := Int → Int → Bool

structure State where
  x : Int
  y : Int
  d : Dir
  ink : Board

def step (s : State) : State :=
  let h := s.d.turn (s.ink s.x s.y)
  ⟨s.x + h.dx, s.y + h.dy, h, fun i j =>
     if i = s.x ∧ j = s.y then !(s.ink i j) else s.ink i j⟩

def run (s : State) : Nat → State
  | 0 => s
  | n+1 => step (run s n)

structure Path where
  x : Nat → Int
  y : Nat → Int
  d : Nat → Dir
  ink : Nat → Board
  turn : ∀ i, d (i+1) = (d i).turn (ink i (x i) (y i))
  nextX : ∀ i, x (i+1) = x i + (d (i+1)).dx
  nextY : ∀ i, y (i+1) = y i + (d (i+1)).dy
  update : ∀ i a b, ink (i+1) a b =
    if a = x i ∧ b = y i then !(ink i a b) else ink i a b

def orbit (s : State) : Path where
  x i := (run s i).x
  y i := (run s i).y
  d i := (run s i).d
  ink i := (run s i).ink
  turn _ := rfl
  nextX _ := rfl
  nextY _ := rfl
  update _ _ _ := rfl

namespace Path

variable (g : Path)

def read (i : Nat) := g.ink i (g.x i) (g.y i)

def demand (a i : Nat) : Prop :=
  g.read i = true ∧ ∀ j, a ≤ j → j < i → ¬(g.x j = g.x i ∧ g.y j = g.y i)

def aligned (t u n : Nat) : Prop :=
  g.d (t+n) = g.d (u+n) ∧
  g.x (u+n) - g.x (t+n) = g.x u - g.x t ∧
  g.y (u+n) - g.y (t+n) = g.y u - g.y t

def tail : Prop :=
  ∃ t p : Nat, 0 < p ∧ ∃ X Y : Int, (X ≠ 0 ∨ Y ≠ 0) ∧
    ∀ i, t ≤ i →
    g.x (i+p) = g.x i + X ∧ g.y (i+p) = g.y i + Y ∧
    g.d (i+p) = g.d i ∧ g.read (i+p) = g.read i

structure Record (t : Nat) : Prop where
  east : g.d t = .E
  high : ∀ j, j < t → g.x j < g.x t
  clean : ∀ i j, g.x t ≤ i → g.ink t i j = false

theorem lip (i j : Nat) (ij : i ≤ j) : g.x j ≤ g.x i + ((j : Int) - i) := by
  induction ij with
  | refl => omega
  | @step k _ ih =>
    have e : (g.d (k+1)).dx ≤ 1 := by cases g.d (k+1) <;> decide
    rw [g.nextX k]
    omega

theorem no_visit (a t : Nat) (hat : a ≤ t) (i j : Int)
    (avoid : ∀ u, a ≤ u → u < t → ¬(i = g.x u ∧ j = g.y u)) :
    g.ink t i j = g.ink a i j := by
  induction hat with
  | refl => rfl
  | @step k hk ih =>
    rw [g.update, if_neg (avoid k hk (by omega))]
    exact ih fun u hu hv => avoid u hu (by omega)

theorem record_of_high {t : Nat} (ht : 0 < t)
    (high : ∀ j, j < t → g.x j < g.x t)
    (clean : ∀ i j, g.x t ≤ i → g.ink 0 i j = false) : g.Record t := by
  constructor
  · obtain ⟨j, rfl⟩ := Nat.exists_eq_succ_of_ne_zero (by omega : t ≠ 0)
    have h := high j (by omega)
    rw [g.nextX j] at h
    cases e : g.d (j+1) <;> rw [e] at h <;> simp only [Dir.dx] at h <;> first | rfl | omega
  · exact high
  · intro i j hi
    rw [g.no_visit 0 t (Nat.zero_le _) i j]
    · exact clean _ _ hi
    · intro u _ hu eq
      have := high u hu
      omega

theorem aligned_zero (t u : Nat) (h : g.d t = g.d u) : g.aligned t u 0 :=
  ⟨h, rfl, rfl⟩

theorem aligned_step {t u n : Nat} (h : g.aligned t u n)
    (c : g.read (t+n) = g.read (u+n)) : g.aligned t u (n+1) := by
  obtain ⟨hd, hx, hy⟩ := h
  unfold read at c
  have dir : g.d (t+n+1) = g.d (u+n+1) := by rw [g.turn, g.turn, hd, c]
  unfold aligned
  rw [← Nat.add_assoc, ← Nat.add_assoc]
  refine ⟨dir, ?_, ?_⟩
  · rw [g.nextX, g.nextX (t+n), dir]
    omega
  · rw [g.nextY, g.nextY (t+n), dir]
    omega

theorem visits_match {t u n k : Nat} (hn : g.aligned t u n) (hk : g.aligned t u k) :
    (g.x (t+n) = g.x (t+k) ∧ g.y (t+n) = g.y (t+k)) ↔
    (g.x (u+n) = g.x (u+k) ∧ g.y (u+n) = g.y (u+k)) := by
  unfold aligned at *
  omega

/-! The same cell, followed through all changes after a matching earlier time. -/
theorem match_from {t u n k : Nat} (kn : k ≤ n)
    (h : ∀ i, i ≤ n → g.aligned t u i)
    (e : g.ink (t+k) (g.x (t+n)) (g.y (t+n)) =
         g.ink (u+k) (g.x (u+n)) (g.y (u+n))) :
    g.read (t+n) = g.read (u+n) := by
  have both : ∀ j, k ≤ j → j ≤ n →
         g.ink (t+j) (g.x (t+n)) (g.y (t+n)) =
         g.ink (u+j) (g.x (u+n)) (g.y (u+n)) := by
    intro j kj
    induction kj with
    | refl => exact fun _ => e
    | @step m _ ih =>
      intro mn
      have a := g.visits_match (h n (Nat.le_refl _)) (h m (by omega))
      rw [Nat.add_succ, Nat.add_succ, g.update, g.update, ih (by omega)]
      simp only [a]
  exact both n kn (Nat.le_refl _)

theorem demand_match {t u n : Nat}
    (h : ∀ i, i ≤ n → g.aligned t u i)
    (r : ∀ i, i < n → g.read (t+i) = g.read (u+i))
    (tab : g.demand t (t+n) ↔ g.demand u (u+n)) :
    g.read (t+n) = g.read (u+n) := by
  by_cases he : ∃ i, i < n ∧ (g.x (t+n) = g.x (t+i) ∧ g.y (t+n) = g.y (t+i))
  · obtain ⟨i, hi, hxi, hyi⟩ := he
    obtain ⟨hx,hy⟩ := (g.visits_match (h n (Nat.le_refl _)) (h i (by omega))).mp ⟨hxi,hyi⟩
    apply g.match_from (k:=i) (by omega) h
    rw [hx,hy,hxi,hyi]
    exact r i hi
  · have left : ∀ j, t ≤ j → j < t+n → ¬(g.x j = g.x (t+n) ∧ g.y j = g.y (t+n)) := by
      intro j hj hj' hj''
      apply he
      exact ⟨j-t, by omega, by rw [show t+(j-t) = j by omega]; exact ⟨hj''.1.symm, hj''.2.symm⟩⟩
    have right : ∀ j, u ≤ j → j < u+n → ¬(g.x j = g.x (u+n) ∧ g.y j = g.y (u+n)) := by
      intro j hj hj' hj''
      apply he
      refine ⟨j-u, by omega, ?_⟩
      apply (g.visits_match (h n (Nat.le_refl _)) (h (j-u) (by omega))).mpr
      rw [show u+(j-u) = j by omega]
      exact ⟨hj''.1.symm, hj''.2.symm⟩
    exact Bool.eq_iff_iff.mpr
      ⟨fun a => (tab.mp ⟨a, left⟩).1, fun b => (tab.mpr ⟨b, right⟩).1⟩

end Path
end Langton.Records
