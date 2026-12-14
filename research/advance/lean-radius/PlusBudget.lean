import PlusCrossing

/-! There is no radius restriction here. The exact-budget and
    at-most-budget maximizers are both characterized, including ties
    before the affine threshold. -/

namespace Langton.Exclusion.Radius.Plus
open Menu

structure Certified : Prop where
  scope : Extended
  families : Families
  bins : AllBins
  crosses : Crossings

def Point (exact : Bool) (r b : Nat) (s : Shape) (p : Site) (u : Nat) : Prop :=
  s ∈ shapes4 ∧ (∃ f, Funds exact b f ∧ Count 5 (boardAt s p) f) ∧
    Count r (boardAt s p) u

def Optimum (exact : Bool) (r b v : Nat) : Prop :=
  (∃ s p, Point exact r b s p v) ∧
    ∀ s p u, Point exact r b s p u → u ≤ v

def Chosen (exact : Bool) (r b : Nat) (s : Shape) (p : Site) : Prop :=
  ∃ v, Optimum exact r b v ∧ Point exact r b s p v

theorem Optimum.unique {exact r b u v} (a : Optimum exact r b u)
    (d : Optimum exact r b v) : u = v := by
  obtain ⟨s,p,x⟩ := a.1
  obtain ⟨t,q,y⟩ := d.1
  exact Nat.le_antisymm (d.2 _ _ _ x) (a.2 _ _ _ y)

theorem proposals (base : ShortChecks) (rates : Families) (bins : AllBins) {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10)
    (f : Nat) :
    (∃ a, a ∈ winners r f) ∧ ∀ a ∈ winners r f, Realized a r f := by
  by_cases small : f < max 285 (exactStart r)
  · exact bins.finite lo hi small
  rw [(high_price (show exactStart r ≤ f by omega)).2]
  refine ⟨⟨_,List.mem_cons_self ..⟩,?_⟩
  intro a h
  rw [List.mem_singleton.mp h]
  exact rates.large base lo hi (by omega)

theorem Certified.realized (ok : Certified) {r : Nat} (lo : 6 ≤ r) (hi : r ≤ 10)
    (f : Nat) :
    (∃ a, a ∈ winners r f) ∧ ∀ a ∈ winners r f, Realized a r f :=
  proposals ok.scope.base.short ok.families ok.bins lo hi f

theorem Certified.best (ok : Certified) (exact : Bool) {r : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) (b : Nat) :
    Optimum exact r b (quote exact r b) := by
  obtain ⟨⟨f,funds,value⟩,bounds⟩ := ok.crosses.optimal exact (b:=b) lo hi
  constructor
  · obtain ⟨⟨a,h⟩,all⟩ := ok.realized lo hi f
    obtain ⟨shape,mass,score⟩ := all a h
    exact ⟨_,_,shape,⟨_,funds,mass⟩,value ▸ score⟩
  · rintro s p u ⟨shape,⟨j,paid,five⟩,price⟩
    have h := permit_iff.mp (ok.scope.offer ok.families shape p r lo hi j u five price)
    have h' := bounds _ paid
    rcases h with lt|⟨eq,_⟩ <;> omega

theorem Certified.all_winners (ok : Certified) (exact : Bool) {r : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) (b : Nat) (s : Shape) (p : Site) :
    Chosen exact r b s p ↔
      ∃ f, Funds exact b f ∧ Menu.best r f = quote exact r b ∧ Matches s p r f := by
  constructor
  · rintro ⟨v,win,shape,⟨f,paid,five⟩,price⟩
    have eq := win.unique (ok.best exact lo hi b)
    have high := (ok.crosses.optimal exact lo hi).2 f paid
    have h := permit_iff.mp (ok.scope.offer ok.families shape p r lo hi f v five price)
    rcases h with lt|⟨same,mem⟩
    · omega
    · exact ⟨f,paid,same.symm.trans eq,mem⟩
  · rintro ⟨f,funds,value,a,h,rfl,rfl⟩
    obtain ⟨shape,mass,score⟩ := (ok.realized lo hi f).2 a h
    exact ⟨_,ok.best exact lo hi b,shape,⟨_,funds,mass⟩,value ▸ score⟩

theorem Certified.affine_law (ok : Certified) (exact : Bool) {r b : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) (late : changeover exact r ≤ b) :
    Optimum exact r b (Menu.affine r b) ∧
    ∀ s p, Chosen exact r b s p ↔
      s = decoded 0x453A ∧ p = (425-2*(b:Int),454-2*(b:Int)) := by
  obtain ⟨start,eq,tight⟩ := ok.crosses.affine_tail exact lo hi late
  refine ⟨eq ▸ ok.best exact lo hi b,?_⟩
  intro s p
  rw [ok.all_winners exact lo hi,←matched_high start]
  constructor
  · rintro ⟨f,low,same,h⟩
    exact tight _ low same ▸ h
  · intro mem
    have funds : Funds exact b b := by cases exact <;> simp [Funds]
    exact ⟨b,funds,(high_price start).1.trans eq.symm,mem⟩

theorem Certified.threshold (ok : Certified) (exact : Bool) {r : Nat}
    (lo : 6 ≤ r) (hi : r ≤ 10) (B : Nat) :
    (∀ b ≥ B, Optimum exact r b (Menu.affine r b)) ↔ changeover exact r ≤ B := by
  rw [←ok.crosses.sharp exact lo hi]
  constructor
  · exact fun eventual b h => (ok.best exact lo hi b).unique (eventual b h)
  · exact fun eventual b h => eventual b h ▸ ok.best exact lo hi b

end Langton.Exclusion.Radius.Plus
