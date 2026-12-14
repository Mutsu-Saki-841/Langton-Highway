import ExLines

/-! Sharpness counts distinct translation classes, without identifying
    rotations or reflections. -/

namespace Langton.Exclusion

set_option maxHeartbeats 3000000 in
theorem roots : special.length = 18 ∧ named.Nodup ∧
    (∀ s ∈ named, enclosed s 4 4 = true) ∧
    (∀ e ∈ special, ∀ f ∈ special, sameSet e.1 f.1 = true → e = f) := by
  decide +kernel

private theorem le_corner {s t : Shape} {a b : Site} (hs : s ∈ named)
    (ht : t ∈ named) (eq : seed (translates s a) = seed (translates t b)) :
    b.1 ≤ a.1 ∧ b.2 ≤ a.2 := by
  have ge (p : Site) (hp : p ∈ s) :
      b.1 ≤ a.1+p.1 ∧ b.2 ≤ a.2+p.2 := by
    have mem : (seed (translates s a)).tape (plus a p) = true :=
      List.contains_iff_mem.mpr (List.mem_map.mpr ⟨p,hp,rfl⟩)
    rw [eq] at mem
    obtain ⟨q,hq,e⟩ := List.mem_map.mp (seed_support mem)
    have box := of_decide_eq_true (List.all_eq_true.mp (roots.2.2.1 t ht) q hq)
    simp only [plus,Prod.mk.injEq] at e
    omega
  obtain ⟨_,_,_,⟨p,hp,px⟩,⟨q,hq,qy⟩,_⟩ := catalogue_geometry _ hs
  have := ge p hp
  have := ge q hq
  omega

private theorem pullback {s t : Shape} {a : Site}
    (eq : seed (translates s a) = seed (translates t a)) : s.all t.contains = true := by
  apply List.all_eq_true.mpr
  intro p hp
  have mem : (seed (translates s a)).tape (plus a p) = true :=
    List.contains_iff_mem.mpr (List.mem_map.mpr ⟨p,hp,rfl⟩)
  rw [eq] at mem
  obtain ⟨q,hq,e⟩ := List.mem_map.mp (seed_support mem)
  rw [← (Guide.plus_inj a q p).mp e]
  exact List.contains_iff_mem.mpr hq

/-- The eighteen exceptional shapes are pairwise distinct modulo
    arbitrary translations of their black supports. -/
theorem distinct_cases {e f : Shape × Site} (he : e ∈ special) (hf : f ∈ special)
    {a b : Site} (eq : seed (translates e.1 a) = seed (translates f.1 b)) :
    e = f ∧ a = b := by
  have x := pair_named (s:=e.1) (p:=e.2) he
  have y := pair_named (s:=f.1) (p:=f.2) hf
  have lo := le_corner x y eq
  have hi := le_corner y x eq.symm
  have ab : a = b := by apply Prod.ext <;> omega
  subst b
  exact ⟨roots.2.2.2 _ he _ hf ((Bool.and_eq_true _ _).mpr
    ⟨pullback eq,pullback eq.symm⟩),rfl⟩

theorem distinct_names {s t : Shape} (hs : s ∈ named) (ht : t ∈ named)
    (shift : Equivalent s t) : s = t := by
  obtain ⟨p,eq⟩ := shift
  obtain ⟨a,ha⟩ := named_pair hs
  obtain ⟨b,hb⟩ := named_pair ht
  have zero : seed (translates s (0,0)) = seed s := by
    have e : plus (0,0) = id := by funext q; simp [plus]
    simp [translates,e]
  exact congrArg Prod.fst (distinct_cases ha hb (zero.trans eq)).1

/-- A flagged initial tape determines both a unique row in the
    list of eighteen and a unique nonnegative offset on that row. -/
theorem distinct_locations {e f : Shape × Site} (he : e ∈ special) (hf : f ∈ special)
    {i j : Nat} (eq : seed (translates e.1 (later e.2 i)) =
      seed (translates f.1 (later f.2 j))) : e = f ∧ i = j := by
  obtain ⟨rfl,pos⟩ := distinct_cases he hf eq
  simp only [later,Prod.mk.injEq] at pos
  exact ⟨rfl,by omega⟩

end Langton.Exclusion
