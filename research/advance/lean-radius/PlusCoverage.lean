import PlusRays

/-! Extend the frontier decomposition with strict short-price
    domination and a sharper upper envelope on ordinary rays. -/

namespace Langton.Exclusion.Radius.Plus
open Motif

structure Extended : Prop where
  base : Evidence
  blank : single [] (0,0) = true
  near4 : shapes4.all near = true
  far4 : shapes4.all rays = true

theorem unseen {s : Shape} (blank : Ready (seed []) (0,0))
    (miss : ∀ i, (seed s).tape (blankPos i) = false) (p : Site) : Room (seed s) p := by
  have same (i : Nat) : bit (run i (seed s)) = bit (run i (seed [])) :=
    unchanged (t:=allWhite) (s:=seed s) rfl miss i
  have transfer {r v : Nat} (h : Count r (seed s) v) : Count r (seed []) v := by
    have eq : missing (seed s) r = missing (seed []) r := by
      funext i; simp only [missing,block,same]
    simpa only [Count,defects,eq] using h
  obtain ⟨b,e,⟨a,std⟩,g⟩ := blank
  refine ⟨fun r lo hi f u c d => b r lo hi f u (transfer c) (transfer d),?_⟩
  refine barrier_of_guard (e:=e) ⟨a,fun i => (same _).trans (std i)⟩ ?_
  have := of_decide_eq_true g
  rw [show radius (0,0) = 0 by decide] at this
  exact decide_eq_true (by omega)

theorem first_hit {s : Shape} (ok : nonnegative s) (p : Site) :
    (∀ i, (boardAt s p).tape (blankPos i) = false) ∨ p ∈ direct s ∨
      ∃ b ∈ boundary s, ∃ j, p = later b j := by
  by_cases avoid : ∀ t, (seed (translates s p)).tape (blankPos t) = false
  · exact Or.inl avoid
  right
  obtain ⟨t,hit⟩ := Classical.not_forall.mp avoid
  change ¬(translates s p).contains (blankPos t) = false at hit
  rw [Bool.not_eq_false,List.contains_iff_mem,translates,List.mem_map] at hit
  obtain ⟨q,hq,e⟩ := hit
  have diff : p = minus (blankPos t) q := by
    rw [←e]
    simp [minus,plus]
  by_cases early : t < horizon
  · have mem : p ∈ anchors s := diff.symm ▸ anchors_mem (before_mem early) hq
    by_cases small : level p < frontier
    · left; rw [direct,mem_distinct]
      exact List.mem_filter.mpr ⟨mem,decide_eq_true small⟩
    · right
      simpa only [show later p 0 = p by simp [later]] using as_front mem (Int.le_of_not_gt small) 0
  · right
    obtain ⟨z,hz,here,j,loc⟩ := distant (Nat.le_of_not_gt early)
    have v : 0 ≤ q.1+q.2 := of_decide_eq_true (List.all_eq_true.mp ok _ hq)
    have eq : p = later (minus z q) j := by
      rw [diff,loc]
      apply Prod.ext <;> simp only [later,minus] <;> omega
    rw [eq]
    exact as_front (anchors_mem hz hq) (by unfold level minus at *; omega) j

theorem Extended.alternatives (ok : Extended) {s : Shape} (shape : s ∈ shapes4) (p : Site) :
    (Ordinary (boardAt s p) p ∧ Claim s p) ∨
    (∃ j : Fin 17, ∃ k, s = (shortCase j).1 ∧ p = later (shortCase j).2 k ∧
       boardAt s p = Short.seed j (offset j+k)) ∨
    (∃ n, s = champion ∧ p = Deep.boxAnchor n) := by
  rcases first_hit (coordinates shape) p with
    untouched | close | ⟨b,hb,k,rfl⟩
  · refine Or.inl ⟨(never_seen (Radius.single_sound ok.base.blank) untouched).implies p,?_⟩
    have blank := single_sound (s:=[]) (p:=(0,0)) ok.blank
    change Ready (seed []) (0,0) at blank
    exact Room.claim (s:=s) (p:=p) (unseen (s:=translates s p) blank untouched p)
  · exact Or.inl ⟨(Radius.near_sound (List.all_eq_true.mp ok.base.near4 _ shape) p close).implies p,
      near_sound (List.all_eq_true.mp ok.near4 _ shape) p close⟩
  have base := List.all_eq_true.mp (List.all_eq_true.mp ok.base.far4 s shape) b hb
  have far := List.all_eq_true.mp ok.far4 s shape
  have run := List.all_eq_true.mp far b hb
  rw [Bool.or_eq_true] at run base
  by_cases copy : special.contains (s,b)
  · rw [List.contains_iff_mem,special_iff] at copy
    rcases copy with ⟨j,eq⟩|eq
    · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq.symm
      exact Or.inr (Or.inl ⟨j,k,rfl,rfl,short_eq j k⟩)
    · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq
      exact Or.inr (Or.inr ⟨3+k,rfl,deep_front k⟩)
  · exact Or.inl ⟨Radius.along_sound (base.resolve_left copy) k,
      Room.claim (along_sound (run.resolve_left copy) k)⟩

end Langton.Exclusion.Radius.Plus
