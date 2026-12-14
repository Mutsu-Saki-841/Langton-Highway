import CornerProof
import PlatformCover

/-! Exhaustion of all lattice translations. Full audit does not
    assume the proposed records exhaust the admissible positions. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Fast Motif

structure Evidence (d : Array Card) (h : Hint) : Prop where
  good : Backed d
  low : Narrow d
  empty : blank d h = true
  close : shapes4.all (near d h) = true
  far : shapes4.all (rays d h) = true

theorem unseen {d h s p} (white : blank d h)
    (miss : ∀ i, (boardAt s p).tape (blankPos i) = false) :
    Covered d s p := by
  simp only [blank,Option.any_eq_true,Bool.and_eq_true,decide_eq_true_eq] at white
  obtain ⟨z,found,time,small⟩ := white
  obtain ⟨_,stop,paid⟩ := Plus.tryBoard_sound (j:=1) virgin (by decide) (by decide) found
  have low := beaten_sound stop paid time small
  have same (i : Nat) : bit (run i (boardAt s p)) = bit (run i (seed [])) :=
    unchanged (t:=allWhite) (s:=boardAt s p) rfl miss i
  have transfer {r v : Nat} (obs : Count r (boardAt s p) v) : Count r (seed []) v := by
    have eq : missing (boardAt s p) r = missing (seed []) r := by
      funext i; simp only [missing,block,same]
    simpa only [Count,defects,eq] using obs
  left
  intro r lo hi f u five bill
  obtain ⟨w,used,cost,room,gt⟩ := low _ lo hi f u (transfer five) (transfer bill)
  rw [show radius (0,0) = 0 by decide] at room
  exact ⟨w,used,cost,by omega,gt⟩

theorem batch_sound {d h s} {ps : List Site} {j : Nat} {a : ByteArray}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (done : batch d h s ps j a) : ∀ p ∈ ps, Covered d s p := by
  induction ps generalizing j a with
  | nil => simp
  | cons p ps ih =>
    rw [batch] at done
    split at done
    · contradiction
    · rename_i z found
      obtain ⟨next,stop,fees⟩ := Plus.tryBoard_sound safe low high found
      rw [Bool.and_eq_true,Bool.and_eq_true,decide_eq_true_eq] at done
      obtain ⟨⟨time,test⟩,rest⟩ := done
      intro q hq
      rcases List.mem_cons.mp hq with rfl|hq
      · exact covered (z:=z) stop fees time test
      · split at rest
        · exact ih (j:=1) virgin (by decide) (by decide) rest q hq
        · exact ih (j:=j+1) next (by omega) (by omega) rest q hq

theorem direct_sound {d h s} (done : near d h s) :
    ∀ p ∈ direct s, Covered d s p :=
  batch_sound (s:=s) (d:=d) (h:=h) (ps:=direct s) (j:=1) virgin (by decide) (by decide) done

theorem along_sound {d h s i p} (done : along d h s i p) (k : Nat) :
    Covered d s (later p k) := by
  induction i generalizing p k with
  | zero => contradiction
  | succ i ih =>
    simp only [along,Option.any_eq_true,Bool.and_eq_true,Bool.or_eq_true,decide_eq_true_eq] at done
    obtain ⟨z,found,time,⟨ok,test⟩|⟨ok,more⟩⟩ := done
    · obtain ⟨_,stop,fees⟩ := Plus.tryBoard_sound (j:=1) virgin (by decide) (by decide) found
      exact known_move (z:=z) stop fees time ((Bool.or_eq_true _ _).mpr ok) test k
    · cases k with
      | zero =>
        obtain ⟨_,stop,fees⟩ := Plus.tryBoard_sound (j:=1) virgin (by decide) (by decide) found
        rw [show later p 0 = p by simp [later]]
        exact covered (z:=z) stop fees time ((Bool.or_eq_true _ _).mpr ok)
      | succ k => rw [←later_add]; exact ih more k

theorem Evidence.cases {d h} (ok : Evidence d h) {s} (shape : s ∈ shapes4) (p : Site) :
    Covered d s p ∨ Platform.ShortPlace s p ∨ Platform.DeepPlace s p := by
  rcases Plus.first_hit (coordinates shape) p with empty|near|⟨b,hb,k,rfl⟩
  · exact Or.inl (unseen ok.empty empty)
  · exact Or.inl (direct_sound (List.all_eq_true.mp ok.close _ shape) p near)
  have test := List.all_eq_true.mp (List.all_eq_true.mp ok.far s shape) b hb
  rw [Bool.or_eq_true] at test
  rcases test with root|other
  · rw [List.contains_iff_mem,special_iff] at root
    rcases root with ⟨j,eq⟩|eq
    · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq.symm
      have both := Plus.short_coordinates j k
      exact Or.inr (Or.inl ⟨j,offset j+k,both.1,both.2⟩)
    · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq
      exact Or.inr (Or.inr ⟨3+k,rfl,deep_front k⟩)
  · exact Or.inl (along_sound other k)

end Langton.Exclusion.Radius.Joint.Corner
