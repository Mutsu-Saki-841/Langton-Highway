import PlusTariff

/-! For the 17 shorter exceptional rays, we need only the base prices,
    15 initial tests and one comparison of intercepts per objective.
    Every copied strip increases the five-window cost by exactly one. -/

namespace Langton.Exclusion.Radius.Plus
open Menu Motif
attribute [local instance] ordinary

def ShortChecks := ∀ j : Fin 17, Law.shortTest j = true

structure Basis (j : Fin 17) (z : Receipt) : Prop where
  initial : ∀ r, 5 ≤ r → r ≤ 10 →
    defects (Short.seed j 0) r (Short.E j 0) = z.price r
  lower : 285 ≤ z.f.toNat
  first : ∀ r, 6 ≤ r → r ≤ 10 → ∀ k, k < 15 →
    permit false (decoded (Law.shortCode j).1) (later (Law.shortCode j).2 k)
      (z.f.toNat+k) r (z.price r + k*slope r) = true
  trend : ∀ r, 6 ≤ r → r ≤ 10 →
    if j.val = 4 then z.f.toNat = 285 ∧ z.price r + Menu.offset r = slope r * z.f.toNat
    else z.price r + Menu.offset r < slope r * z.f.toNat

theorem Families.records (ok : Families) (j : Fin 17) : ∃ z, Basis j z := by
  have data := ok j
  simp only [family,Option.any_eq_true,Bool.and_eq_true,List.all_eq_true,
    decide_eq_true_eq] at data
  obtain ⟨z,test,⟨late,cost⟩,all⟩ := data
  obtain ⟨_,stop,paid⟩ :=
    tryBoard_sound (j:=1) Fast.virgin (by decide) (by decide) test
  refine ⟨z,?_,cost,?_,?_⟩
  · intro r lo hi
    have base := Law.short_copy j 0
    rw [Sensor.Seam.zero_seed] at base
    have std := (Short.exact_all j 0).1
    rw [base] at stop paid
    rw [stable std stop.read.standard]
    exact receipt (z:=z) stop paid late lo hi
  · intro r lo hi k hk
    exact (all r (by simp; omega)).1 k (List.mem_range.mpr hk)
  · intro r lo hi
    have h := (all r (by simp; omega)).2
    split at h <;> rename_i c <;> simp [c] at h ⊢ <;> exact h

theorem Basis.counts {j : Fin 17} {z : Receipt} (basis : Basis j z)
    (ok : ShortChecks) (k : Nat) {r : Nat} (lo : 5 ≤ r) (hi : r ≤ 10) :
    Count r (Short.seed j k) (z.price r + k * Law.shortGain r) := by
  have h := (Law.short_law j (ok j) k lo (by omega)).1
  rw [basis.initial _ lo hi] at h
  rw [←h]
  exact count_at (Short.exact_all _ _).1 _

theorem Basis.five {j : Fin 17} {z : Receipt} (basis : Basis j z)
    (ok : ShortChecks) (k : Nat) : Count 5 (Short.seed j k) (z.f.toNat + k) := by
  have h := basis.counts ok k (r:=5) (by decide) (by decide)
  rw [show Law.shortGain 5 = 1 by decide,Nat.mul_one] at h
  exact h

theorem short_coordinates (j : Fin 17) (k : Nat) :
    (shortCase j).1 = decoded (Law.shortCode j).1 ∧
      later (shortCase j).2 k = later (Law.shortCode j).2 (offset j+k) := by
  have check : ∀ i : Fin 17, (shortCase i).1 = decoded (Law.shortCode i).1 ∧
      (shortCase i).2 = later (Law.shortCode i).2 (offset i) := by decide +kernel
  refine ⟨(check j).1,?_⟩
  rw [(check j).2]
  apply Prod.ext <;> simp only [later] <;> omega

theorem favoured_anchor (k : Nat) : later (Law.shortCode 4).2 k = (favoured (285+k)).2 := by
  rw [show (Law.shortCode 4).2 = (-145,-116) by decide]
  apply Prod.ext <;> simp only [later,favoured] <;> omega

theorem favoured_seed (k : Nat) :
    boardAt (decoded 0x453A) (favoured (285+k)).2 = Short.seed 4 k := by
  rw [←favoured_anchor,boardAt,shift_seed]
  have same : sameSet (translates (decoded 0x453A) (Law.shortCode 4).2)
      (Law.shortShape 4) := by decide +kernel
  rw [sameSet_seed same]
  exact Law.short_copy ..

end Langton.Exclusion.Radius.Plus
