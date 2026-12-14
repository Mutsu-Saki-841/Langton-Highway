import NineScoreFactors

/-! Bit-parallel cache of a finite probe table. Outside the checked grid the
definition uses the original probe. -/
namespace Langton.Nine.Elim
open Entry
set_option maxRecDepth 50000
set_option maxHeartbeats 100000000
set_option exponentiation.threshold 2048

def grid (q : Point) : Bool :=
  decide (-16 ≤ q.1 ∧ q.1 < 16 ∧ -16 ≤ q.2 ∧ q.2 < 16)

def ix (q : Point) := (q.1+16).toNat * 32 + (q.2+16).toNat

theorem grid_inj (p q : Point) (gp : grid p = true) (gq : grid q = true) :
    ix p = ix q ↔ p = q := by
  constructor
  · intro eq
    simp only [grid,decide_eq_true_eq] at gp gq
    unfold ix at eq
    apply Prod.ext <;> omega
  · intro eq; rw [eq]

def raster : Table → Nat × Nat
  | [] => (0,0)
  | (p,b)::l =>
    let t := raster l
    let mark := 1 <<< ix p
    let ink := t.2 ||| mark
    (t.1 ||| mark, if b then ink else ink ^^^ mark)

def decode (v : Nat × Nat) (q : Point) : Option Bool :=
  if v.1.testBit (ix q) then some (v.2.testBit (ix q)) else none

theorem raster_sound (q : Point) (l : Table) (gq : grid q = true)
    (gl : l.all (fun x => grid x.1) = true) : decode (raster l) q = probe q l := by
  induction l with
  | nil => simp [decode,raster,probe]
  | cons z l ih =>
    rcases z with ⟨p,b⟩
    simp only [List.all_cons,Bool.and_eq_true] at gl
    specialize ih gl.2
    unfold decode at ih
    rw [probe,decode,raster]
    by_cases h : q = p
    · subst p
      cases b <;> simp [Nat.one_shiftLeft,Nat.testBit_xor,Nat.testBit_or]
    · have neq : ix p ≠ ix q := fun t => h ((grid_inj p q gl.1 gq).mp t).symm
      cases b <;> simp [Nat.one_shiftLeft,Nat.testBit_xor,Nat.testBit_or,h,neq,ih]

def cache (l : Table) (q : Point) : Option Bool :=
  if grid q && l.all (fun z => grid z.1) then decode (raster l) q else probe q l

theorem cache_sound (l : Table) (q : Point) : cache l q = probe q l := by
  unfold cache
  split
  next h =>
    rw [Bool.and_eq_true] at h
    exact raster_sound q l h.1 h.2
  next => rfl

end Langton.Nine.Elim
