import Bound
/-! From marked records to the maximal coordinate. -/
set_option autoImplicit false
namespace Langton.Records.Path
noncomputable section
open Classical

variable (g : Path)

/-- A black site at time t contributes precisely at its first read after t.
The upper bound on all finite horizons is a way to say μ(t) ≤ m without
enumerating an infinite set. -/
def limited (m t : Nat) : Prop := ∀ b, g.cost t b ≤ m

theorem new_column {B : Int} (start : g.x 0 ≤ B)
    (clear : ∀ i j, B < i → g.ink 0 i j = false)
    {F : Nat → Prop} (L : Nat)
    (cover : ∀ t, t < L → B < g.x t → g.Record t → F t) :
    ∀ j, j < L → g.x j ≤ B + (hits 0 L F : Int) := by
  induction L with
  | zero => omega
  | succ n ih =>
    have prev := ih (fun t ht => cover t (by omega))
    intro j hj
    rw [hits_succ]
    by_cases q : j < n
    · have := prev j q
      omega
    have jn : j = n := by omega
    subst j
    by_cases low : g.x n ≤ B + (hits 0 n F : Int)
    · omega
    have pos : 0 < n := by
      by_cases h : n=0
      · subst n; omega
      · omega
    have recd : g.Record n := by
      apply g.record_of_high pos
      · intro i hi
        have := prev i hi
        omega
      · intro i j le
        exact clear _ _ (by omega)
    have ht := cover n (by omega) (by omega) recd
    have h := prev (n-1) (by omega)
    have a := g.lip (n-1) n (by omega)
    rw [Nat.zero_add, if_pos ht]
    omega

/-- Upper bound for every position in the interval [0,L).
No legality or initial number of black cells is assumed. -/
theorem coordinate {X r h : Nat} (px : 0 < X) (pr : 0 < r) (rh : h+1 ≤ r*r)
    (nt : ¬g.tail) (m L : Nat) (sz : (X*r)^(2^(m+1)) ≤ L)
    (B : Int) (start : g.x 0 ≤ B) (clear : ∀ i j, B < i → g.ink 0 i j = false)
    (budget : ∀ t, t < L → B < g.x t → g.Record t →
       ∃ u, u ≤ t ∧ t-u ≤ h ∧ g.cost u L ≤ m) :
    ∀ j, j < L → X * (g.x j - B).toNat ≤ 2 * coeff m * L := by
  have top := g.new_column (F:=g.eligible L h m) start clear L
     (fun t ht e recd => ⟨recd,ht,budget t ht e recd⟩)
  intro j hj
  have q := top _ hj
  have q' : (g.x j-B).toNat ≤ hits 0 L (g.eligible L h m) := by omega
  exact Nat.le_trans (Nat.mul_le_mul_left X q') (g.power px pr rh nt m 0 L L sz)

/-- In particular one can choose h=0 and r=1. -/
theorem power_saving {X : Nat} (px : 0 < X) (nt : ¬g.tail)
    (m L : Nat) (sz : X^(2^(m+1)) ≤ L)
    (B : Int) (start : g.x 0 ≤ B) (clear : ∀ i j, B < i → g.ink 0 i j = false)
    (budget : ∀ t, t < L → B < g.x t → g.Record t → g.limited m t) :
    ∀ j, j < L → X * (g.x j - B).toNat ≤ 2 * ((5+2*m)*2^m) * L := by
  refine g.coordinate (r:=1) (h:=0) px (by decide) (by decide) nt m L
             (by rwa [Nat.mul_one]) B start clear ?_
  intro t ht u recd
  exact ⟨t,by omega,by omega,budget _ ht u recd L⟩

end
end Langton.Records.Path
