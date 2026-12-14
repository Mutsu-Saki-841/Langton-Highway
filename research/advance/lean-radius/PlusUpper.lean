import PlusObstacle
import PlusCoverage

/-! The coarse comparison with the centre is strict for the entire
    positive-speed set, all copied ordinary rays, and all direct
    placements except the explicitly evaluated rival. -/

namespace Langton.Exclusion.Radius.Plus
open Law Motif

theorem small_constants {r : Nat} (lo : 5 ≤ r) (hi : r ≤ 21) :
    10*shortGain r ≤ growth r ∧ shortBound r ≤ 49799 ∧ peak r ≤ 300000 := by
  have h : ∀ i : Fin 17, let a := i.val+5
      10*shortGain a ≤ growth a ∧ shortBound a ≤ 49799 ∧ peak a ≤ 300000 := by
    decide +kernel
  have z := h ⟨r-5,by omega⟩
  dsimp only at z; rwa [Nat.sub_add_cancel lo] at z

theorem ordinary_upper {t : State} {p : Site} {R r u : Nat}
    (record : Ordinary t p) (lo : 5 ≤ r) (hi : r ≤ 21)
    (price : Count r t u) : 20*u < 6003676 + centre R r := by
  obtain ⟨e,std,_,small,_⟩ := record
  rw [price.eq std]
  have := small r lo hi
  have := (small_constants lo hi).2.2
  omega

theorem delayed_upper {t : State} {p : Site} {R r u : Nat}
    (record : Barrier t p) (room : radius p ≤ R) (lo : 22 ≤ r)
    (price : Count r t u) : 20*u < 6003676 + centre R r := by
  have cap := record r lo u price
  have := centre_large (R:=radius p) lo
  have := centre_mono (r:=r) room
  omega

theorem family_upper (ok : Evidence) (j : Fin 17) (k : Nat) {R r u : Nat}
    (inside : radius (later (shortCase j).2 k) ≤ R) (lo : 5 ≤ r)
    (price : Count r (Short.seed j (offset j+k)) u) : 20*u < 6003676 + centre R r := by
  obtain ⟨x,y,base,small⟩ := short_anchor j
  rw [anchor_step x y] at inside
  rw [price.eq (Short.exact_all _ _).1]
  by_cases hi : r ≤ 21
  · have cap := short_limit j (ok.short j) (offset j+k) lo hi
    obtain ⟨slope,low,_⟩ := small_constants lo hi
    have h := Nat.mul_le_mul_left (offset j+k) slope
    have h' := Nat.mul_le_mul_right (growth r) (show 2*(offset j+k) ≤ R by omega)
    rw [Nat.mul_left_comm] at h
    rw [Nat.mul_assoc,Nat.mul_comm R] at h'
    unfold centre
    omega
  · have cap := length_le (Short.seed j (offset j+k)) r (Short.E j (offset j+k))
    have := centre_large (R:=R) (show 22 ≤ r by omega)
    unfold Short.E at cap ⊢
    omega

theorem deep_upper (ok : LongChecked) (n : Nat) {R r u : Nat}
    (inside : radius (Deep.boxAnchor n) ≤ R) (lo : 5 ≤ r)
    (price : Count r (Deep.seed n) u) : 20*u < 6003676 + centre R r := by
  rw [deep_radius] at inside
  have std : StandardFrom (Deep.seed n) (time n) := (Deep.exact_all n).1
  rw [price.eq std,price_exact ok]
  have bound := top_upper (R:=R) (q:=n/10) (by omega) lo
  have compare : Law.price n r ≤ top (n/10) r := by
    by_cases chosen : n = win (n/10)
    · exact Nat.le_of_eq (congrArg (fun i => Law.price i r) chosen)
    · exact Nat.le_of_lt (deep_less ok (by omega) chosen _ lo)
  omega

theorem Extended.strict_except (ok : Extended) {R r u : Nat} {s : Shape} {p : Site}
    (mem : Placement R s p) (lo : 5 ≤ r) (price : Count r (boardAt s p) u) :
    20*u < 6003676 + centre R r ∨
      (s = decoded 0xB2F3 ∧ p = (-92,-75) ∧ 22 ≤ r) := by
  rcases ok.alternatives mem.1 p with ⟨normal,_,h⟩ | ⟨j,k,rfl,rfl,eq⟩ | ⟨n,rfl,rfl⟩
  · by_cases hi : r ≤ 21
    · exact Or.inl (ordinary_upper normal lo hi price)
    rcases h with check | equal
    · exact Or.inl (delayed_upper check mem.2 (by omega) price)
    · simp only [Menu.realizes,Bool.and_eq_true,beq_iff_eq] at equal
      exact Or.inr ⟨equal.2,equal.1.symm,by omega⟩
  · rw [eq] at price
    exact Or.inl (family_upper ok.base j k mem.2 lo price)
  · rw [deep_at] at price
    exact Or.inl (deep_upper ok.base.long n mem.2 lo price)

end Langton.Exclusion.Radius.Plus
