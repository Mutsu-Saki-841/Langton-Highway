import PlusCentre
import PlusDirect

/-! Lower sharpness needs no exhaustive campaign for the new
    constants. Besides the positive family we use 0xEDB2 at radius
    one and the original five-window competitor. Radius zero forms
    an additional extremal case when it is included. -/

namespace Langton.Exclusion.Radius.Plus
open Motif

theorem maximum_exists (ok : Evidence) {R r : Nat} (lo : 5 ≤ r) :
    ∃ v, Maximum R (Count r) v := by
  have bounded (b : Nat)
      (upper : ∀ s p, Placement R s p → ∀ u, Count r (boardAt s p) u → u ≤ b) :
      ∃ v, Maximum R (Count r) v := by
    induction b with
    | zero =>
      have member : Placement R champion (0,0) :=
        ⟨decoded_ok (by decide),Nat.zero_le _⟩
      obtain ⟨v,value⟩ := (ok.every member.1 (0,0)).2 r
      exact ⟨v,⟨_,_,member,value⟩,fun _ _ mem _ h => Nat.le_trans (upper _ _ mem _ h) (Nat.zero_le _)⟩
    | succ b ih =>
      by_cases found : ∃ s p, Placement R s p ∧ Count r (boardAt s p) (b+1)
      · exact ⟨b+1,found,upper⟩
      apply ih
      intro s p mem u h
      have := upper _ _ mem _ h
      by_cases last : u=b+1
      · exact False.elim (found ⟨s,p,mem,last ▸ h⟩)
      · omega
  have h := ((ok.joint (R+1664) (by omega)).2 _ lo).maximum (count_unique _)
  exact bounded _ (fun s p mem => h.2 s p ⟨mem.1,Nat.le_trans mem.2 (by omega)⟩)

theorem lower_count (ok : Evidence) {s p R r u v w} (win : Maximum R (Count r) v)
    (member : Placement R s p) (order : w ≤ r) (price : Count w (boardAt s p) u) :
    u ≤ v := by
  obtain ⟨e,std,_⟩ := (ok.every member.1 p).1
  rw [price.eq std]
  exact Nat.le_trans (nested _ order _) (win.2 _ _ member _ (count_at std _))

def ZeroChecks : Prop := shapes4.all originCase = true

theorem zero_cases (ok : ZeroChecks) {s : Shape} (member : s ∈ shapes4) :
    (s = decoded 0xF44B →
      Count 5 (boardAt s (0,0)) 3012 ∧ Count 6 (boardAt s (0,0)) 12230) ∧
    (s ≠ decoded 0xF44B → ∀ u, Count 5 (boardAt s (0,0)) u → u < 3012) := by
  have check := List.all_eq_true.mp ok _ member
  simp only [originCase,Option.any_eq_true,Bool.and_eq_true,decide_eq_true_eq] at check
  obtain ⟨z,found,late,rate⟩ := check
  obtain ⟨_,stop,paid⟩ :=
    tryBoard_sound (j:=1) Fast.virgin (by decide) (by decide) found
  have f : Count 5 (boardAt s (0,0)) z.f.toNat := by
    have bill := count_at stop.read.standard 5
    rw [receipt (z:=z) stop paid late (by decide) (by decide)] at bill
    exact bill
  have g : Count 6 (boardAt s (0,0)) z.g.toNat := by
    have bill := count_at stop.read.standard 6
    rw [receipt (z:=z) stop paid late (by decide) (by decide)] at bill
    exact bill
  split at rate
  · rename_i same
    simp only [Bool.and_eq_true,beq_iff_eq] at rate
    rw [rate.1] at f; rw [rate.2] at g
    exact ⟨fun _ => ⟨f,g⟩,fun ne => False.elim (ne (beq_iff_eq.mp same))⟩
  · rename_i different
    refine ⟨fun eq => False.elim (different (beq_iff_eq.mpr eq)),?_⟩
    intro _ u val
    rw [count_unique _ _ _ _ val f]
    exact of_decide_eq_true rate

theorem zero_win (ok : ZeroChecks) :
    UniqueAt 0 (Count 5) 3012 (decoded 0xF44B) (0,0) ∧
      Count 6 (boardAt (decoded 0xF44B) (0,0)) 12230 := by
  have shape : decoded 0xF44B ∈ shapes4 := decoded_ok (by decide)
  obtain ⟨f,g⟩ := (zero_cases ok shape).1 rfl
  refine ⟨⟨⟨shape,Nat.le_refl _⟩,f,?_⟩,g⟩
  intro s p mem ne
  have h := mem.2
  unfold radius at h
  obtain rfl : p = (0,0) := Prod.ext (by dsimp; omega) (by dsimp; omega)
  exact (zero_cases ok mem.1).2 (fun eq => ne ⟨eq,rfl⟩)

theorem one_witness (ok : unitCase) :
    let t := boardAt (decoded 0xEDB2) (1,0)
    Count 5 t 5193 ∧ Count 6 t 20976 ∧ Count 10 t 103500 := by
  simp only [unitCase,Option.any_eq_true,Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq] at ok
  obtain ⟨z,found,⟨⟨late,x⟩,y⟩,w⟩ := ok
  obtain ⟨_,stop,paid⟩ :=
    tryBoard_sound (j:=1) Fast.virgin (by decide) (by decide) found
  have rates (r : Nat) (lo : 5 ≤ r) (hi : r ≤ 10) :
      Count r (boardAt (decoded 0xEDB2) (1,0)) (z.price r) := by
    rw [←receipt (z:=z) stop paid late lo hi]; exact count_at stop.read.standard _
  have five := rates 5 (by decide) (by decide)
  have six := rates 6 (by decide) (by decide)
  have ten := rates 10 (by decide) (by decide)
  simp only [Receipt.price,x,y,w] at five six ten
  exact ⟨five,six,ten⟩

end Langton.Exclusion.Radius.Plus
