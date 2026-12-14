import PlusOffers

/-! Exact and at-most prices. For the latter, compute a running
    maximum only before the sharp switch. -/

namespace Langton.Exclusion.Radius.Plus
open Menu

def Funds (exact : Bool) (b f : Nat) : Prop := if exact then f = b else f ≤ b
def quote (exact : Bool) (r b : Nat) := if exact then best r b else ceiling r b
def changeover (exact : Bool) (r : Nat) := if exact then exactStart r else atMostStart r

theorem running_max (r b : Nat) :
    (∃ f ≤ b, best r f = running r b) ∧ ∀ f ≤ b, best r f ≤ running r b := by
  induction b with
  | zero =>
    refine ⟨⟨0,by decide,rfl⟩,?_⟩
    intro f hf
    rw [show f=0 by omega]; exact Nat.le_refl _
  | succ b ih =>
    obtain ⟨⟨f,hf,attain⟩,upper⟩ := ih
    rw [running]
    constructor
    · by_cases h : best r (b+1) ≤ running r b
      · rw [Nat.max_eq_left h]; exact ⟨f,by omega,attain⟩
      · rw [Nat.max_eq_right (Nat.le_of_not_ge h)]
        exact ⟨_,Nat.le_refl _,rfl⟩
    · intro x hx
      by_cases low : x ≤ b
      · exact Nat.le_trans (upper x low) (Nat.le_max_left _ _)
      · rw [show x=b+1 by omega]; exact Nat.le_max_right _ _

theorem Crossings.cuts (ok : Crossings) {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10) :
    affine r (exactStart r - 1) < best r (exactStart r - 1) ∧
    affine r (atMostStart r - 1) < running r (atMostStart r - 1) ∧
    running r (atMostStart r - 1) < affine r (atMostStart r) := by
  have h := ok ⟨r-6,by omega⟩
  dsimp only at h; rw [Nat.sub_add_cancel lo] at h
  exact of_decide_eq_true h

theorem Crossings.strict (ok : Crossings) {r b : Nat} (lo : 6 ≤ r) (hi : r ≤ 10)
    (late : atMostStart r ≤ b) : ∀ f < b, best r f < affine r b := by
  intro f small
  obtain ⟨_,pos,_,_,order,above⟩ := menu_parameters lo hi
  by_cases early : f < atMostStart r
  · have guard := (running_max r (atMostStart r - 1)).2 f (by omega)
    have cap := (ok.cuts lo hi).2.2
    have rise := Nat.mul_le_mul_left (slope r) late
    unfold affine at cap ⊢
    omega
  · rw [(high_price (show exactStart r ≤ f by omega)).1]
    have h := Nat.mul_lt_mul_of_pos_left small pos
    have h' := Nat.mul_le_mul_left (slope r) (show exactStart r ≤ f by omega)
    unfold affine; omega

theorem Crossings.prefix (ok : Crossings) {r b : Nat} (lo : 6 ≤ r) (hi : r ≤ 10) :
    running r b = ceiling r b := by
  rw [ceiling]
  split
  · rfl
  · rename_i late
    obtain ⟨⟨f,hf,achieves⟩,bound⟩ := running_max r b
    have eq := (high_price (show exactStart r ≤ b from
      Nat.le_trans (menu_parameters lo hi).2.2.2.2.1 (by omega))).1
    have le := bound b (Nat.le_refl _)
    by_cases last : f=b
    · rw [last] at achieves; exact achieves.symm.trans eq
    · have less := ok.strict lo hi (by omega : atMostStart r ≤ b) f (by omega)
      omega

theorem Crossings.optimal (ok : Crossings) (exact : Bool) {r b : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) :
    (∃ f, Funds exact b f ∧ best r f = quote exact r b) ∧
    ∀ f, Funds exact b f → best r f ≤ quote exact r b := by
  cases exact
  · have h := running_max r b
    rw [ok.prefix lo hi] at h
    exact h
  · exact ⟨⟨b,rfl,rfl⟩,fun _ e => Nat.le_of_eq (congrArg (best r) e)⟩

theorem Crossings.affine_tail (ok : Crossings) (exact : Bool) {r b : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) (late : changeover exact r ≤ b) :
    exactStart r ≤ b ∧ quote exact r b = affine r b ∧
    ∀ f, Funds exact b f → best r f = quote exact r b → f = b := by
  cases exact
  · have high : atMostStart r ≤ b := late
    have eq : quote false r b = affine r b := if_neg (Nat.not_lt.mpr high)
    refine ⟨Nat.le_trans (menu_parameters lo hi).2.2.2.2.1 high,eq,?_⟩
    intro f paid same
    have h : f ≤ b := paid
    by_cases h' : f < b
    · have := ok.strict lo hi high f h'; omega
    · omega
  · exact ⟨late,(high_price late).1,fun _ paid _ => paid⟩

theorem Crossings.sharp (ok : Crossings) (exact : Bool) {r : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) (B : Nat) :
    (∀ b ≥ B, quote exact r b = affine r b) ↔ changeover exact r ≤ B := by
  constructor
  · intro eventual
    have h := ok.cuts lo hi
    apply Nat.le_of_not_gt
    intro less
    have bad := eventual (changeover exact r - 1) (by omega)
    cases exact
    · change ceiling r (atMostStart r - 1) = _ at bad
      rw [←ok.prefix lo hi] at bad
      exact Nat.ne_of_lt h.2.1 bad.symm
    · exact Nat.ne_of_lt h.1 bad.symm
  · exact fun late _ size => (ok.affine_tail exact lo hi (Nat.le_trans late size)).2.1

end Langton.Exclusion.Radius.Plus
