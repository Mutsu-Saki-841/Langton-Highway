import CornerBoard

/-! A numerical exclusion either provides a real card of at most the
    same cost and radius, or covers the tested point itself. Ties at
    widths 6 through 10 require coverage of the point itself. -/

namespace Langton.Exclusion.Radius.Joint.Corner
open Fast

def Exceeded (d : Array Card) (t : State) (p : Site) :=
  ∀ r, 5 ≤ r → r ≤ 10 → ∀ f v, Count 5 t f → Count r t v →
  ∃ w ∈ d.toList, w.fee ≤ f ∧ radius w.pos ≤ radius p ∧
       (v < w.price r ∨ (r = 5 ∧ v = w.price r))

def Covered (d : Array Card) (s : Shape) (p : Site) :=
  Exceeded d (boardAt s p) p ∨ ∃ w ∈ d.toList, w.Belongs s p

theorem wins_sound {d h f R r v} (ok : wins d h f R r v) :
    ∃ w ∈ d.toList, w.fee ≤ f ∧ radius w.pos ≤ R ∧
      (v < w.price r ∨ (r = 5 ∧ v = w.price r)) := by
  rw [wins,Option.any_eq_true] at ok
  obtain ⟨w,index,test⟩ := ok
  rw [decide_eq_true_eq] at test
  exact ⟨w,Array.mem_toList_iff.mpr (Array.mem_of_getElem? index),test⟩

theorem beaten_sound {d h p} {s : State} {z : Plus.Receipt}
    (stop : Cost.Stop s z.e) (paid : Plus.Billing s z.e z.f z.g z.i z.j z.l z.v)
    (late : 20 ≤ z.e) (ok : beaten d h p z) : Exceeded d s p := by
  simp only [beaten,Bool.and_eq_true] at ok
  obtain ⟨⟨⟨⟨⟨a,b⟩,c⟩,x⟩,y⟩,w⟩ := ok
  intro r lo hi f v five bill
  rw [count_unique _ _ _ _ five (actual (z:=z) stop paid late (by decide) (by decide)),
      count_unique _ _ _ _ bill (actual (z:=z) stop paid late lo hi)]
  rcases (show r=5 ∨ r=6 ∨ r=7 ∨ r=8 ∨ r=9 ∨ r=10 by omega)
      with rfl|rfl|rfl|rfl|rfl|rfl
  · exact wins_sound a
  · exact wins_sound b
  · exact wins_sound c
  · exact wins_sound x
  · exact wins_sound y
  · exact wins_sound w

theorem known {d s p moves} (ok : named d s p moves)
    (k : Nat) (extra : moves = true ∨ k=0) :
    ∃ w ∈ d.toList, w.Belongs s (later p k) := by
  simp only [named,List.any_eq_true,Bool.and_eq_true,Bool.or_eq_true,
    Bool.not_eq_true',beq_iff_eq] at ok
  obtain ⟨w,⟨mem,⟨⟨a,b⟩,e⟩⟩⟩ := ok
  let j := (w.pos.1-p.1).toNat/2
  refine ⟨w,mem,e.symm,j+k,?_,?_⟩
  · rcases a with mobile|⟨static,start⟩
    · exact Or.inl mobile
    right
    have := extra.resolve_left (by simp [static])
    change j = 0 at start
    omega
  · have pos : w.atStep j = p := b
    rw [←pos]
    apply Prod.ext <;> simp only [Card.atStep,later] <;> omega

theorem covered {d h s p} {z : Plus.Receipt}
    (stop : Cost.Stop (boardAt s p) z.e)
    (paid : Plus.Billing (boardAt s p) z.e z.f z.g z.i z.j z.l z.v)
    (late : 20 ≤ z.e) (ok : beaten d h p z || named d s p false) :
    Covered d s p := by
  rcases (Bool.or_eq_true _ _).mp ok with low|hit
  · exact Or.inl (beaten_sound stop paid late low)
  · right; simpa only [show later p 0 = p by simp [later]] using
      known hit 0 (Or.inr rfl)

theorem known_move {d h s p} {z : Plus.Receipt}
    (stop : Cost.Stop (boardAt s p) z.e)
    (paid : Plus.Billing (boardAt s p) z.e z.f z.g z.i z.j z.l z.v)
    (late : 20 ≤ z.e) (ok : beaten d h p z || named d s p true)
    (bridge : Radius.bridge p (translates s p)) (k : Nat) :
    Covered d s (later p k) := by
  rcases (Bool.or_eq_true _ _).mp ok with low|hit
  · have fixed := bridge_sound bridge
    left
    intro r lo hi f u five bill
    have base := (fixed_board bridge k (by decide : 5 ≤ 5) (by decide)).mp five
    have charge := (fixed_board bridge k lo hi).mp bill
    obtain ⟨w,mem,fee,room,price⟩ :=
      beaten_sound stop paid late low _ lo hi f u base charge
    rw [anchor_step fixed.1 fixed.2.1]
    exact ⟨w,mem,fee,by omega,price⟩
  · exact Or.inr (known hit k (Or.inl rfl))

end Langton.Exclusion.Radius.Joint.Corner
