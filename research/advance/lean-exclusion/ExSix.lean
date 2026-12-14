import ExNearSix
import ExConnectedRun
import ExAbstract
import ExBandWitness

/-! Full small-cardinality exclusion for arbitrary finite black supports.
    The quantifiers include arbitrary lattice translations.
    No eventual-entry or shape-normalization hypothesis is assumed. -/

namespace Langton.Exclusion

theorem ordinary_placement {t : Shape} (finite : checkNear t)
    (unlimited : checkRay t) (p : Site) : Certified (seed (translates t p)) := by
  obtain ⟨sign,rays⟩ := Bool.and_eq_true _ _ |>.mp unlimited
  rcases first_contact sign p with hit | active | ⟨b,hb,j,rfl⟩
  · exact hit
  · exact prompt_certified (near_sound (List.all_eq_true.mp finite p active))
  · exact oneRay_sound (List.all_eq_true.mp rays b hb) j

theorem six_certified (s : State) (head : s.head = origin) (connected : FourConnected s)
    (small : AtMost s 6) : Certified s := by
  rcases connected_cover head connected small with rfl | ⟨t,ht,p,rfl⟩
  · exact inactive (fun _ => rfl)
  · exact ordinary_placement (List.all_eq_true.mp ExNearSix_ok t ht)
      (List.all_eq_true.mp no_special_six t ht) p

/-- Every edge-connected set of at most six black cells reaches the
    standard highway. Its r-defect counts are bounded uniformly in the
    initial placement, for all r simultaneously. -/
theorem six (s : State) (head : s.head = origin) (connected : FourConnected s)
    (small : AtMost s 6) :
    (∃ e, StandardFrom s e) ∧
    ∀ r n, Motif.defects s r n ≤ (r-21+1)*400020 := by
  have h := six_certified s head connected small
  exact ⟨h.imp (fun _ e => e.1),fun _ _ => defects_le h _ _⟩

/-- Sharp threshold with no restriction on the diameter, position,
    bounding box or individual convergence. -/
theorem sharp_connected (m r : Nat) :
    (∀ B, ∃ s : State, s.head = origin ∧ FourConnected s ∧ AtMost s m ∧
      ∃ n, B < Motif.defects s r n) ↔ 7 ≤ m ∧ 5 ≤ r := by
  constructor
  · intro large
    obtain ⟨s,head,conn,⟨l,nd,sz,supp⟩,n,gt⟩ := large (bound r)
    constructor
    · apply Classical.byContradiction
      intro h
      exact Nat.not_lt_of_le (defects_le (six_certified s head conn
        ⟨l,nd,by omega,supp⟩) n r) gt
    · apply Classical.byContradiction
      intro h
      rw [Motif.no_short_defects _ _ _ (by omega)] at gt
      omega
  · rintro ⟨hm,hr⟩ B
    obtain ⟨⟨l,nd,sz,supp⟩,conn,_⟩ := seed1176_geometry (B+1)
    have high := (Ledger.family_grows (B+1)).2 r hr
    exact ⟨family (B+1),rfl,conn,⟨l,nd,by omega,supp⟩,_,high⟩

end Langton.Exclusion
