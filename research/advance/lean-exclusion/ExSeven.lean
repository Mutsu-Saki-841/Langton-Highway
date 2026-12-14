import ExSix
import ExNearSeven

/-! Full independent connected-domain theorem. The near cases in this
    module use the signed-integer simulator with a fresh tape each time.
    No large all-mask calculation is imported. -/

namespace Langton.Exclusion

theorem connectedSevenRows : connectedShapes 7 = connectedShapes 6 ++ shapes 6 := by
  rw [connectedShapes,connectedShapes,show 7 = 6+1 from rfl,List.range_succ,List.flatMap_append]
  simp

theorem small_classified {s : Shape} (h : checkRay s) : classified s := by
  obtain ⟨sign,all⟩ := Bool.and_eq_true _ _ |>.mp h
  refine Bool.and_eq_true _ _ |>.mpr ⟨sign,List.all_eq_true.mpr ?_⟩
  intro p hp
  exact (Bool.or_eq_true _ _).mpr (Or.inr (List.all_eq_true.mp all p hp))

theorem connected_data {s : Shape} (h : s ∈ connectedShapes 7) :
    checkNear s ∧ classified s := by
  rw [connectedSevenRows,List.mem_append] at h
  rcases h with small | equal
  · exact ⟨List.all_eq_true.mp ExNearSix_ok _ small,
      small_classified (List.all_eq_true.mp no_special_six _ small)⟩
  · exact ⟨List.all_eq_true.mp ExNearSeven_ok _ equal,
      List.all_eq_true.mp classified_seven _ equal⟩

theorem connected_name_iff {s : Shape} (h : s ∈ connectedShapes 7) :
    s ∈ named ↔ s = decoded 0x1176 := by
  have eq := List.mem_filter (x:=s) (as:=connectedShapes 7) (p:=named.contains)
  simpa only [only1176,List.mem_singleton,h,true_and,List.contains_iff_mem] using eq.symm

theorem start1176 (k : Nat) :
    seed (translates (decoded 0x1176) (later (-42,-15) k)) = family k := by
  have eq := later_seed (s:=decoded 0x1176) (p:=(-42,-15)) (l:=seed1176Cells) (j:=0)
    (by decide) k
  rw [Nat.zero_add] at eq
  exact eq

theorem positive1176 (r : Nat) (hr : 5 ≤ r) : Unbounded (decoded 0x1176) r := by
  intro B
  refine ⟨later (-42,-15) (B+1),Ledger.stop (B+1),?_⟩
  rw [start1176]
  exact (Ledger.family_grows (B+1)).2 _ hr

private theorem base1176 :
    ∀ e ∈ special, e.1 = decoded 0x1176 → e.2 = later (-42,-15) 54 := by decide +kernel

theorem connected_status {s : Shape} (h : s ∈ connectedShapes 7) (p : Site) :
    Certified (seed (translates s p)) ∨
    (s = decoded 0x1176 ∧ ∃ j, seed (translates s p) = family (54+j)) := by
  obtain ⟨finite,rays⟩ := connected_data h
  rcases trichotomy rays p with cert | direct | ⟨b,hb,j,rfl⟩
  · exact Or.inl cert
  · exact Or.inl (prompt_certified (near_sound (List.all_eq_true.mp finite _ direct)))
  · have eq := (connected_name_iff h).mp (pair_named hb)
    have pos : b = later (-42,-15) 54 := base1176 _ hb eq
    refine Or.inr ⟨eq,j,?_⟩
    rw [pos,eq,←start1176]
    have shift : later (later (-42,-15) 54) j = later (-42,-15) (54+j) := by
      apply Prod.ext <;> simp only [later] <;> omega
    rw [shift]

/-- Among normalized connected shapes with at most seven black cells,
    only 0x1176 gives a growing translation family. -/
theorem connected_iff {s : Shape} (h : s ∈ connectedShapes 7) (r : Nat) :
    Unbounded s r ↔ 5 ≤ r ∧ s = decoded 0x1176 := by
  constructor
  · intro high
    obtain ⟨p,n,large⟩ := high (bound r)
    rcases connected_status h p with low | ⟨eq,_⟩
    · exact False.elim (Nat.not_lt_of_le (defects_le low n r) large)
    · exact ⟨high.long,eq⟩
  · rintro ⟨long,rfl⟩
    exact positive1176 r long

/-- Arbitrary tapes. In the large-count alternative even the exact
    seven-cell half-line is specified, with no other exceptional offsets. -/
theorem seven_connected (s : State) (head : s.head = origin)
    (conn : FourConnected s) (size : AtMost s 7) :
    (∃ e, StandardFrom s e) ∧
    ((∃ j, s = family (54+j)) ∨ ∀ r n, Motif.defects s r n ≤ bound r) := by
  rcases connected_cover head conn size with rfl | ⟨t,mem,p,rfl⟩
  · have c : Certified (seed []) := inactive (fun _ => rfl)
    exact ⟨c.imp (fun _ e => e.1),Or.inr (fun _ _ => defects_le c _ _)⟩
  rcases connected_status mem p with cert | ⟨_,j,eq⟩
  · exact ⟨cert.imp (fun _ e => e.1),Or.inr (fun _ _ => defects_le cert _ _)⟩
  · exact ⟨⟨_,eq.symm ▸ (Ledger.family_grows (54+j)).1⟩,Or.inl ⟨j,eq⟩⟩

end Langton.Exclusion
