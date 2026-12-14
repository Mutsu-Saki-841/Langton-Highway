import ExConditional
import ExBandWitness

/-! Standalone source-level reduction. The two hypotheses in SixChecks
    are exactly the signed near and ray runs for connected shapes through
    six cells. The seven-cell lower bound has no such hypothesis. -/

namespace Langton.Exclusion

structure SixChecks : Prop where
  finite : (connectedShapes 6).all checkNear = true
  rays : (connectedShapes 6).all checkRay = true

theorem SixChecks.small (h : SixChecks) (s : State) (head : s.head = origin)
    (connected : FourConnected s) (few : AtMost s 6) :
    (∃ e, StandardFrom s e) ∧ ∀ r n, Motif.defects s r n ≤ bound r := by
  apply Certified.result
  rcases connected_cover head connected few with rfl | ⟨t,ht,p,rfl⟩
  · exact inactive (fun _ => rfl)
  · obtain ⟨sign,rays⟩ := (Bool.and_eq_true _ _).mp (List.all_eq_true.mp h.rays t ht)
    rcases first_contact sign p with hit | active | ⟨b,hb,j,rfl⟩
    · exact hit
    · exact prompt_certified (near_sound (List.all_eq_true.mp
        (List.all_eq_true.mp h.finite t ht) p active))
    · exact oneRay_sound (List.all_eq_true.mp rays b hb) j

/-- A single placement, and even a single prefix of that placement,
    works simultaneously for all r from five upwards. -/
def UniformGrowth (m : Nat) : Prop :=
  ∀ B, ∃ s : State, s.head = origin ∧ FourConnected s ∧ AtMost s m ∧
    ∃ e, StandardFrom s e ∧ ∀ r, 5 ≤ r → B < Motif.defects s r e

theorem uniform_seven {m : Nat} (enough : 7 ≤ m) : UniformGrowth m := by
  intro B
  obtain ⟨⟨l,nd,sz,supp⟩,conn,_⟩ := seed1176_geometry (B+1)
  obtain ⟨tail,large⟩ := Ledger.family_grows (B+1)
  exact ⟨family (B+1),rfl,conn,⟨l,nd,by omega,supp⟩,_,tail,large⟩

theorem SixChecks.sharp (h : SixChecks) (m : Nat) : UniformGrowth m ↔ 7 ≤ m := by
  refine ⟨?_,uniform_seven⟩
  intro growth
  obtain ⟨s,head,conn,⟨l,nd,sz,supp⟩,e,_,high⟩ := growth (bound 5)
  apply Classical.byContradiction
  intro small
  have low := (h.small s head conn ⟨l,nd,by omega,supp⟩).2 5 e
  exact Nat.not_lt_of_le low (high 5 (by decide))

end Langton.Exclusion
