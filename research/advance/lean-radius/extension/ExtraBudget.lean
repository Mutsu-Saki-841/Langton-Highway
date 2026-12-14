import ExtraCoverage

/-! Sharp switches as state-space statements on the whole union.
    In particular we include the empty support and arbitrary integer
    translations. No claim about the low-budget menu is needed. -/

namespace Langton.Exclusion.Radius.Extension
open Menu

def Point (exact : Bool) (r b : Nat) (t : State) (u : Nat) : Prop :=
  t.head = origin ∧ Domain t ∧
    (∃ f, Plus.Funds exact b f ∧ Count 5 t f) ∧ Count r t u

def Optimum (exact : Bool) (r b v : Nat) : Prop :=
  (∃ t, Point exact r b t v) ∧ ∀ t u, Point exact r b t u → u ≤ v

def Chosen (exact : Bool) (r b : Nat) (t : State) : Prop :=
  ∃ u, Optimum exact r b u ∧ Point exact r b t u

def target (b : Nat) := boardAt (decoded 0x453A) (425-2*(b:Int),454-2*(b:Int))

theorem inject {exact r b s p u} (h : Plus.Point exact r b s p u) :
    Point exact r b (boardAt s p) u := by
  have loc : Placement (radius p) s p := ⟨h.1,Nat.le_refl _⟩
  exact ⟨rfl,Or.inl ⟨p,loc.allowed.2.1⟩,h.2⟩

theorem Optimum.unique {exact r b u v} (a : Optimum exact r b u)
    (d : Optimum exact r b v) : u = v := by
  obtain ⟨s,x⟩ := a.1
  obtain ⟨t,y⟩ := d.1
  exact Nat.le_antisymm (d.2 _ _ x) (a.2 _ _ y)

theorem Coverage.upper (ok : Coverage) (exact : Bool) {r b : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) (late : Plus.changeover exact r ≤ b)
    {t : State} {u : Nat} (h : Point exact r b t u) :
    u ≤ affine r b ∧ (u = affine r b → t = target b) := by
  obtain ⟨upper,key⟩ := ok.base.affine_law exact lo hi late
  rcases ok.split h.1 h.2.1 with strict | ⟨s,hs,p,rfl⟩
  · obtain ⟨f,paid,five⟩ := h.2.2.1
    have lt := Nat.lt_of_lt_of_le (strict.2 r lo hi f u five h.2.2.2) (limit_le late paid)
    exact ⟨Nat.le_of_lt lt,fun bad => False.elim (Nat.ne_of_lt lt bad)⟩
  · have point : Plus.Point exact r b s p u := ⟨hs,h.2.2⟩
    refine ⟨upper.2 _ _ _ point,?_⟩
    intro eq
    obtain ⟨rfl,rfl⟩ := (key s p).mp ⟨_,upper,eq ▸ point⟩
    rfl

theorem Coverage.tail (ok : Coverage) (exact : Bool) {r b : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) (late : Plus.changeover exact r ≤ b) :
    Optimum exact r b (affine r b) ∧
    ∀ t, Chosen exact r b t ↔ t = target b := by
  obtain ⟨square,key⟩ := ok.base.affine_law exact lo hi late
  obtain ⟨v,win,ticket⟩ := (key (decoded 0x453A)
    (425-2*(b:Int),454-2*(b:Int))).mpr ⟨rfl,rfl⟩
  have exactAt : Point exact r b (target b) (affine r b) :=
    (win.unique square) ▸ inject ticket
  have bound : Optimum exact r b (affine r b) :=
    ⟨⟨_,exactAt⟩,fun _ _ h => (ok.upper exact lo hi late h).1⟩
  refine ⟨bound,?_⟩
  intro t
  constructor
  · rintro ⟨u,top,pt⟩
    exact (ok.upper exact lo hi late pt).2 (top.unique bound)
  · rintro rfl
    exact ⟨_,bound,exactAt⟩

theorem Coverage.predecessor (ok : Coverage) (exact : Bool) {r : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) :
    let b := Plus.changeover exact r - 1
    ∃ t u, Point exact r b t u ∧ affine r b < u := by
  let b := Plus.changeover exact r - 1
  obtain ⟨s,p,h⟩ := (ok.base.best exact lo hi b).1
  refine ⟨_,_,inject h,?_⟩
  have bad := ok.base.crosses.cuts lo hi
  cases exact
  · change affine r (atMostStart r - 1) < Plus.ceiling r (atMostStart r - 1)
    rw [←ok.base.crosses.prefix lo hi]
    exact bad.2.1
  · exact bad.1

theorem Coverage.threshold (ok : Coverage) (exact : Bool) {r : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) (B : Nat) :
    (∀ b ≥ B, Optimum exact r b (affine r b)) ↔ Plus.changeover exact r ≤ B := by
  constructor
  · intro eventual
    apply Nat.le_of_not_gt
    intro small
    obtain ⟨t,u,h,over⟩ := ok.predecessor exact lo hi
    exact Nat.not_lt_of_ge ((eventual (Plus.changeover exact r - 1)
      (by omega)).2 t u h) over
  · exact fun late _ high => (ok.tail exact lo hi (Nat.le_trans late high)).1

end Langton.Exclusion.Radius.Extension
