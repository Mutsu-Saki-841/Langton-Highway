import JointControl

/-! Full-plane classification for the three-parameter estimate.
    The ordinary case retains the earlier small-window estimates. -/

namespace Langton.Exclusion.Radius.Joint
open Motif

structure Scope : Prop where
  area : Plus.Extended
  early : shapes4.all near = true
  waves : shapes4.all rays = true

theorem static_at {s p e} (finite : Finite s p) (std : StandardFrom s e)
    (time : e ≤ cap) : Static s p := by
  refine ⟨finite,?_⟩
  intro r v val
  rw [val.eq std]
  exact Nat.le_trans (length_le ..) time

theorem Scope.cases (ok : Scope) {s : Shape} (shape : s ∈ shapes4) (p : Site) :
    (Ordinary (boardAt s p) p ∧ Controlled (boardAt s p) p) ∨
    (∃ j : Fin 17, ∃ k, p = later (shortCase j).2 k ∧
       boardAt s p = Short.seed j (offset j+k)) ∨
    (∃ n, s = champion ∧ p = Deep.boxAnchor n) := by
  rcases Plus.first_hit (coordinates shape) p with untouched | close | ⟨b,hb,k,rfl⟩
  · refine Or.inl ⟨(never_seen (single_sound ok.area.base.blank) untouched).implies p,?_⟩
    have std : StandardFrom (boardAt s p) 9977 := by
      refine ⟨0,?_⟩
      intro i
      rw [Nat.zero_add]
      exact (unchanged (t:=allWhite) (s:=boardAt s p) rfl untouched _).trans (White.reads i)
    exact Or.inl (static_at (shorter std (by decide)) std (by decide))
  · have earlier := Radius.near_sound (List.all_eq_true.mp ok.area.base.near4 _ shape) p close
    have bound := qualified (near_sound (List.all_eq_true.mp ok.early _ shape) p close)
    refine Or.inl ⟨earlier.implies p,Or.inl ?_⟩
    obtain ⟨e,time,std,_⟩ := earlier
    exact static_at bound std time
  have base := List.all_eq_true.mp (List.all_eq_true.mp ok.area.base.far4 s shape) b hb
  have more := List.all_eq_true.mp (List.all_eq_true.mp ok.waves s shape) b hb
  rw [Bool.or_eq_true] at base more
  by_cases copy : special.contains (s,b)
  · rw [List.contains_iff_mem,special_iff] at copy
    rcases copy with ⟨j,eq⟩|eq
    · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq.symm
      exact Or.inr (Or.inl ⟨j,k,rfl,short_eq j k⟩)
    · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq
      exact Or.inr (Or.inr ⟨3+k,rfl,deep_front k⟩)
  · exact Or.inl ⟨Radius.along_sound (base.resolve_left copy) k,
      along_sound (more.resolve_left copy) k⟩

end Langton.Exclusion.Radius.Joint
