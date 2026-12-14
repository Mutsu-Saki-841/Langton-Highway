import RadiusDeepBounds
import RadiusOrdinary

/-! The uniform comparison inequalities. The onset and the six
    shortest nontrivial counts are treated already from q = 35;
    all lengths are simultaneous from q = 75. -/

namespace Langton.Exclusion.Radius
open Law Motif

theorem first_part (ok : LongChecked) {s e q r} (p : Profile s e)
    (large : 75 ≤ q) (lo : 22 ≤ r) (hi : r ≤ 104) :
    defects s r e < top q r := by
  obtain ⟨n,z,small,six,_,_,le⟩ := p
  have raw := le r (by omega)
  have bound := Nat.mul_le_mul (show z ≤ 6 from six) (show r-20 ≤ 84 by omega)
  have mono : top q 22 ≤ top q r := price_mono ok _ lo
  rw [top_narrow q (by decide) (by decide),show intercept 9 22 = 141467 by decide,
    show gain 22 = 2434 by decide] at mono
  unfold cap at small
  omega

theorem tiers {s e r} (p : Profile s e) (lo : 21 ≤ r) :
    defects s r e ≤ 320400+4*(r-20) ∨ defects s r e ≤ 203000+5*(r-20) ∨
      defects s r e ≤ 178000+6*(r-20) := by
  obtain ⟨n,z,small,six,five,four,le⟩ := p
  have raw := le r lo
  rcases five with h|h
  · exact Or.inl (Nat.le_trans raw (Nat.add_le_add small (Nat.mul_le_mul_right _ h)))
  rcases four with b|b
  · exact Or.inr (Or.inl (Nat.le_trans raw (Nat.add_le_add h (Nat.mul_le_mul_right _ b))))
  · exact Or.inr (Or.inr (Nat.le_trans raw (Nat.add_le_add b (Nat.mul_le_mul_right _ six))))

theorem last_part (ok : LongChecked) {s e q r} (p : Profile s e)
    (large : 75 ≤ q) (earlier : e < topTime q) (hi : 104 ≤ r) :
    defects s r e < top q r := by
  by_cases h : 1040*q+7502 ≤ r
  · rw [(saturation ok q r).mpr h]
    exact Nat.lt_of_le_of_lt (length_le ..) earlier
  have alternatives := tiers p (r:=r) (by omega)
  rw [top_wide q hi,topTime]
  omega

def Behind (s : State) (q : Nat) : Prop :=
  ∃ e, StandardFrom s e ∧ e < topTime q ∧
    (∀ r, 5 ≤ r → r ≤ 10 → defects s r e ≤ peak r ∨ defects s r e < top q r) ∧
    (75 ≤ q → ∀ r, 5 ≤ r → defects s r e < top q r)

theorem Ordinary.behind {s p q} (ordinary : Ordinary s p) (ok : LongChecked)
    (large : 35 ≤ q) (inside : radius p ≤ 183+20*q) : Behind s q := by
  obtain ⟨e,std,guard,small,prof⟩ := ordinary
  have le : e < topTime q := guard q large inside
  refine ⟨e,std,le,fun r a b => Or.inl (small r a (by omega)),?_⟩
  intro wide r lo
  by_cases high : r ≤ 21
  · exact Nat.lt_of_le_of_lt (small r lo high) (peak_margin lo high wide)
  by_cases long : r ≤ 104
  · exact first_part ok prof wide (by omega) long
  · exact last_part ok prof wide le (by omega)

theorem strictly_behind {s e q} (std : StandardFrom s e) (lt : e < topTime q)
    (all : ∀ r, 5 ≤ r → defects s r e < top q r) : Behind s q :=
  ⟨e,std,lt,fun _ h _ => Or.inr (all _ h),fun _ => all⟩

theorem deep_behind (ok : LongChecked) {q n} (allowed : 146+2*n ≤ 183+20*q)
    (other : n ≠ win q) : Behind (Deep.seed n) q := by
  have le := time_gap allowed other
  apply strictly_behind (s:=Deep.seed n) (e:=time n) (Deep.exact_all n).1 (by omega)
  intro r lo
  rw [price_exact ok]
  exact deep_less ok allowed other _ lo

theorem short_anchor (j : Fin 17) :
    (shortCase j).2.1 ≤ 0 ∧ (shortCase j).2.2 ≤ 0 ∧
    141 + 2*offset j ≤ radius (shortCase j).2 ∧ (Short.row j).e ≤ 49799 := by
  revert j
  decide +kernel

theorem short_behind (ok : LongChecked) (j : Fin 17) (test : shortTest j)
    {q k : Nat} (large : 35 ≤ q) (inside : radius (later (shortCase j).2 k) ≤ 183+20*q) :
    Behind (Short.seed j (offset j+k)) q := by
  obtain ⟨x,y,base,small⟩ := short_anchor j
  rw [anchor_step x y] at inside
  have earlier : Short.E j (offset j+k) ≤ 54419+2200*q := by unfold Short.E; omega
  apply strictly_behind (Short.exact_all j (offset j+k)).1 (by unfold topTime; omega)
  intro r lo
  by_cases low : r ≤ 16
  · exact Nat.lt_of_le_of_lt (short_limit _ test _ lo (by omega))
      (short_margin lo low large (by omega))
  have mono : top q 17 ≤ top q r := price_mono ok _ (by omega)
  rw [top_narrow q (by decide) (by decide),show intercept 9 17 = 130969 by decide,
    show gain 17 = 2218 by decide] at mono
  exact Nat.lt_of_le_of_lt (length_le ..) (by omega)

end Langton.Exclusion.Radius
