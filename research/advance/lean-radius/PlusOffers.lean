import PlusBases

/-! Price domination for both types of positive families. The
    affine witnesses use 0x453A from cost 285 on, extending the
    separately replayed original positions for costs 280 to 284. -/

namespace Langton.Exclusion.Radius.Plus
open Menu Motif

theorem affine_step (r b k : Nat) (v : Nat) (eq : v + Menu.offset r = slope r * b) :
    v+k*slope r = affine r (b+k) := by
  rw [affine,Nat.mul_add,Nat.mul_comm (slope r) k]
  omega

theorem Basis.offer {j : Fin 17} {z : Receipt} (basis : Basis j z)
    (ok : ShortChecks) (k : Nat) :
    Offer (Short.seed j k) (decoded (Law.shortCode j).1) (later (Law.shortCode j).2 k) := by
  intro r lo hi f u five bill
  have h := basis.counts ok k (r:=r) (by omega) hi
  have param := menu_parameters lo hi
  rw [param.1] at h
  rw [count_unique _ _ _ _ five (basis.five ok k),count_unique _ _ _ _ bill h]
  by_cases early : k < 15
  · exact basis.first _ lo hi k early
  have high : exactStart r ≤ z.f.toNat+k := by have := basis.lower; omega
  have trend := basis.trend r lo hi
  rw [permit_iff,(high_price high).1,matched_high high]
  split at trend
  · rename_i key
    obtain rfl : j = 4 := Fin.ext key
    right
    refine ⟨affine_step r _ _ _ trend.2,?_,?_⟩
    · decide
    · rw [trend.1,favoured_anchor]; rfl
  · left
    rw [affine,Nat.mul_add,Nat.mul_comm (slope r) k]
    omega

theorem Families.short (ok : Families) (base : ShortChecks) (j : Fin 17) (k : Nat) :
    Offer (Short.seed j (offset j+k)) (shortCase j).1 (later (shortCase j).2 k) := by
  obtain ⟨z,w⟩ := ok.records j
  rw [(short_coordinates j k).1,(short_coordinates j k).2]
  exact w.offer base _

theorem Families.large (ok : Families) (base : ShortChecks) {r b : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) (high : max 285 (exactStart r) ≤ b) :
    Realized (favoured b) r b := by
  obtain ⟨k,rfl⟩ := Nat.exists_eq_add_of_le (show 285 ≤ b by omega)
  obtain ⟨z,w⟩ := ok.records 4
  have trend := w.trend r lo hi
  rw [if_pos (by decide : (4:Fin 17).val = 4)] at trend
  refine ⟨decoded_ok (by decide : anchored (decoded 0x453A)),?_⟩
  change Count 5 (boardAt (decoded 0x453A) (favoured (285+k)).2) _ ∧
    Count r (boardAt (decoded 0x453A) (favoured (285+k)).2) _
  rw [favoured_seed]
  have five := w.five base k
  have bill := w.counts base k (r:=r) (by omega) hi
  rw [trend.1] at five
  rw [(menu_parameters lo hi).1,affine_step _ _ _ _ trend.2,trend.1] at bill
  rw [(high_price (show exactStart r ≤ 285+k by omega)).1]
  exact ⟨five,bill⟩

theorem deep_prices : ∀ i : Fin 5, let r := i.val+6
    Law.gain r < slope r * Law.gain 5 ∧ ∀ j : Fin 10,
    exactStart r ≤ Law.intercept j.val 5 ∧
    Law.intercept j.val r + Menu.offset r < slope r * Law.intercept j.val 5 := by
  decide +kernel

theorem deep_below (ok : Law.LongChecked) (n : Nat) : Below (Deep.seed n) := by
  intro r lo hi f u five bill
  have z := deep_prices ⟨r-6,by omega⟩
  dsimp only at z
  rw [Nat.sub_add_cancel lo] at z
  obtain ⟨start,base⟩ := z.2 ⟨n%10,by omega⟩
  dsimp only at start base
  have std : StandardFrom (Deep.seed n) (Law.time n) := (Deep.exact_all n).1
  rw [five.eq std,bill.eq std,Law.price_exact ok,Law.price_exact ok,
    Law.price_narrow n (by decide : 5 ≤ 5) (by decide),
    Law.price_narrow n (by omega : 5 ≤ r) (by omega),Law.value,Law.value]
  rw [(high_price (show exactStart r ≤ Law.intercept (n%10) 5 + Law.gain 5 * (n/10)
    by omega)).1,affine,Nat.mul_add,←Nat.mul_assoc]
  have step := Nat.mul_le_mul_right (n/10) (Nat.le_of_lt z.1)
  omega

theorem Extended.offer (ok : Extended) (rates : Families) {s : Shape}
    (shape : s ∈ shapes4) (p : Site) : Offer (boardAt s p) s p := by
  rcases ok.alternatives shape p with ⟨_,prices,_⟩ | ⟨j,k,rfl,rfl,eq⟩ | ⟨n,rfl,rfl⟩
  · exact prices
  · rw [eq]; exact rates.short ok.base.short j k
  · rw [deep_at]; exact (deep_below ok.base.long n).offer _ _

end Langton.Exclusion.Radius.Plus
