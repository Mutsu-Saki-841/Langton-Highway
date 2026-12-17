import Pump
import Count
/-! Encoding the short-deadline part by relative times of first black reads. -/
set_option autoImplicit false
namespace Langton.Records

def span (X r : Nat) : Nat → Nat
  | 0 => (X*r)*(X*r)
  | m+1 => span X r m * span X r m

theorem span_pow (X r m : Nat) : span X r m = (X*r)^(2^(m+1)) := by
  induction m with
  | zero =>
    change (X*r)*(X*r) = (X*r)^2
    rw [Nat.pow_two]
  | succ m ih =>
    rw [span, ih, Nat.pow_succ 2 (m+1), Nat.mul_two, Nat.pow_add (X*r)]

theorem span_pos {X r : Nat} (px : 0 < X) (pr : 0 < r) (m : Nat) :
    0 < span X r m := by
  rw [span_pow]
  exact Nat.pow_pos (Nat.mul_pos px pr)

theorem span_div {X r : Nat} {i m : Nat} (hi : i ≤ m) :
    span X r i ∣ span X r m := by
  induction hi with
  | refl => exact Nat.dvd_refl _
  | @step k _ ih =>
    rw [span]
    exact Nat.dvd_trans ih (Nat.dvd_mul_right _ _)

theorem span_le {X r : Nat} (px : 0 < X) (pr : 0 < r) (i : Nat) :
    r*r ≤ span X r i := by
  have hr : r ≤ X*r := by
    have := Nat.mul_le_mul_right r px
    rwa [Nat.one_mul] at this
  have b := Nat.le_of_dvd (span_pos px pr i)
                   (span_div (i:=0) (Nat.zero_le i))
  exact Nat.le_trans (Nat.mul_le_mul hr hr) b

theorem span_width (X r i : Nat) : ∃ w, span X r i = X*w := by
  obtain ⟨a,h⟩ := span_div (X:=X) (r:=r) (i:=0) (Nat.zero_le i)
  refine ⟨r*(X*r)*a, ?_⟩
  rw [h, span, Nat.mul_assoc X r, Nat.mul_assoc X]

def tables (X r : Nat) : Nat → List (List Nat)
  | 0 => [[]]
  | m+1 => (List.range (2*span X r m)).flatMap
                  (fun t => (tables X r m).map (fun w => t::w))

theorem family_size {α β : Type} (ls : List α) (F : α → List β) (n : Nat)
    (h : ∀ a, (F a).length = n) : (ls.flatMap F).length = ls.length * n := by
  induction ls with
  | nil => simp
  | cons a ls ih =>
    rw [List.flatMap_cons, List.length_append, ih, h, List.length_cons, Nat.succ_mul, Nat.add_comm n]

theorem tables_size (X r m : Nat) :
    ((X*r)*(X*r)) * (tables X r m).length = 2^m * span X r m := by
  induction m with
  | zero => simp [span, tables]
  | succ m ih =>
    rw [tables, family_size _ _ ((tables X r m).length) (by intro; simp),
        List.length_range, show span X r (m+1) = span X r m * span X r m from rfl, Nat.pow_succ]
    rw [← Nat.mul_assoc, Nat.mul_right_comm _ (2*span X r m), ih]
    ac_rfl

abbrev Key := Nat × Dir × List Nat

def allKeys (X r h m : Nat) : List Key :=
  (List.range (h+1)).flatMap (fun i =>
    ([Dir.N, Dir.E, Dir.S, Dir.W]).flatMap (fun d =>
       (tables X r m).map (fun w => (i,d,w))))

theorem keys_size (X r h m : Nat) (hr : h+1 ≤ r*r) :
    X * (X * (allKeys X r h m).length) ≤
       (4 * 2^m) * span X r m := by
  unfold allKeys
  have e : ∀ i : Nat,
      (([Dir.N, Dir.E, Dir.S, Dir.W]).flatMap (fun d =>
       (tables X r m).map (fun w => (i,d,w)))).length = 4 * (tables X r m).length := by
    intro i
    rw [family_size _ _ ((tables X r m).length) (by intro; simp)]
    rfl
  rw [family_size _ _ _ e, List.length_range, Nat.mul_assoc 4 (2^m), ← tables_size]
  apply Nat.le_trans (Nat.mul_le_mul_left X (Nat.mul_le_mul_left X
           (Nat.mul_le_mul_right (4*(tables X r m).length) hr)))
  exact Nat.le_of_eq (by ac_rfl)

namespace Path
variable (g : Path)
noncomputable section
open Classical

def cost (u b : Nat) : Nat := hits u (b-u) (g.demand u)

theorem cost_mono {u e b : Nat} (h : e ≤ b) : g.cost u e ≤ g.cost u b :=
  hits_grow (Nat.sub_le_sub_right h u)

def represents (u e : Nat) (w : List Nat) : Prop :=
   ∀ i, (u+i < e ∧ g.demand u (u+i)) ↔ i ∈ w

theorem finite_table {X r h u e m : Nat}
    (px : 0 < X) (pr : 0 < r) (rh : h+1 ≤ r*r)
    (cm : g.cost u e ≤ m)
    (each : ∀ j, j < m → j < g.cost u (min e (u+h+span X r j))) :
    ∃ w ∈ tables X r m, g.represents u e w := by
  induction m generalizing e with
  | zero =>
    refine ⟨[], by simp [tables], ?_⟩
    intro i
    simp only [List.not_mem_nil, iff_false]
    rintro ⟨he,hi⟩
    have lower : hits u (i+1) (g.demand u) ≤ g.cost u e := hits_grow (by omega)
    rw [hits_succ, if_pos hi] at lower
    omega
  | succ m ih =>
    have top := each m (by omega)
    have eq : g.cost u e = m+1 := by
      have le := g.cost_mono (u:=u) (Nat.min_le_left e (u+h+span X r m))
      omega
    obtain ⟨f,uf,fe,hd,cc,none⟩ := find_last _ _ _ _ eq
    have fbound : f < e := by omega
    have low : g.cost u f = m := cc
    have at_most : f < u+h+span X r m := by
      apply Classical.byContradiction
      intro bad
      have := g.cost_mono (u:=u)
        (show min e (u+h+span X r m) ≤ f by omega)
      omega
    have sub : ∀ j, j < m → j < g.cost u (min f (u+h+span X r j)) := by
      intro j hj
      by_cases h1 : f ≤ u+h+span X r j
      · rw [Nat.min_eq_left h1, low]
        exact hj
      · rw [Nat.min_eq_right (by omega)]
        have hj' := each j (by omega)
        rwa [Nat.min_eq_right (by omega)] at hj'
    obtain ⟨ws,hs,rep⟩ := ih (e:=f) (by omega) sub
    refine ⟨(f-u)::ws, ?_, ?_⟩
    · apply List.mem_flatMap.mpr
      have sz := span_le px pr m
      exact ⟨f-u, List.mem_range.mpr (by omega), List.mem_map.mpr ⟨ws, hs, rfl⟩⟩
    · intro i
      rw [List.mem_cons, ← rep i]
      constructor
      · rintro ⟨ei,di⟩
        by_cases e1 : u+i < f
        · exact Or.inr ⟨e1,di⟩
        · left
          by_cases e2 : f < u+i
          · exact False.elim (none _ e2 (by omega) di)
          · omega
      · rintro (hi | ⟨hi,d⟩)
        · rw [show u+i = f by omega]
          exact ⟨fbound, hd⟩
        · exact ⟨by omega, d⟩

end
end Path
end Langton.Records
