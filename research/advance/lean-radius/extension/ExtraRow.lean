import ExtraRowKernel
import ExtraBudget

/-! One and the same seed with budget eight beats every square
    seed in both budget conventions and all five short columns. -/

namespace Langton.Exclusion.Radius.Extension
open Fast

theorem row_domain : Domain (seed row) := by
  right; left
  refine ⟨(3,-2),12,1,by decide,by decide,by decide,?_⟩
  intro p h
  obtain ⟨q,hq,rfl⟩ := List.mem_map.mp (seed_support h)
  have := (grid_iff 12 1 q).mp hq
  unfold plus
  omega

theorem row_prices (test : data) :
    Onset (seed row) 1647 ∧ Count 5 (seed row) 8 ∧
    ∀ r, 6 ≤ r → r ≤ 10 → Count r (seed row) (bill r) ∧
      Menu.best r 8 = old r ∧ Plus.ceiling r 8 = old r ∧ old r < bill r := by
  simp only [data,Bool.and_eq_true,Option.any_eq_true,List.all_eq_true,beq_iff_eq,
             decide_eq_true_eq] at test
  obtain ⟨clock,z,found,⟨late,prices⟩,tests⟩ := test
  obtain ⟨_,stopped,fees⟩ := Plus.tryBoard_sound (j:=1) virgin (by decide) (by decide) found
  have rate (r : Nat) (lo : 5 ≤ r) (hi : r ≤ 10) : Count r (seed row) (bill r) := by
    have h := count_at stopped.read.standard r
    rw [Plus.receipt (z:=z) stopped fees late lo hi,prices r (by
      simp only [List.mem_cons,List.not_mem_nil]; omega)] at h
    exact h
  refine ⟨Cost.onset_sound clock,rate 5 (by decide) (by decide),?_⟩
  intro r lo hi
  exact ⟨rate r (by omega) hi,tests r (by simp only [List.mem_cons,List.not_mem_nil]; omega)⟩

theorem row_improves (base : Plus.Certified) (test : data) (exact : Bool)
    {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10) :
    Point exact r 8 (seed row) (bill r) ∧
    Plus.Optimum exact r 8 (old r) ∧ old r < bill r := by
  obtain ⟨_,mass,h⟩ := row_prices test
  obtain ⟨cost,low,high,lt⟩ := h r lo hi
  have q : Plus.quote exact r 8 = old r := by cases exact; exact high; exact low
  exact ⟨⟨rfl,row_domain,⟨8,by cases exact <;> simp [Plus.Funds],mass⟩,cost⟩,
    q ▸ base.best exact lo hi 8,lt⟩

end Langton.Exclusion.Radius.Extension
