import Reach
/-! Quarter turns preserve the exact dynamics, costs and tail condition. -/
set_option autoImplicit false
namespace Langton.Records

def Dir.right (d : Dir) : Dir := d.turn false

theorem Dir.comm (d : Dir) (b : Bool) :
    (d.turn b).right = d.right.turn b := by cases d <;> cases b <;> rfl

theorem Dir.right_inj {d f : Dir} (e : d.right = f.right) : d=f := by
  cases d <;> cases f <;> simp [right,turn] at *

namespace Path
variable (g : Path)
noncomputable section
open Classical

def rotate : Path where
  x := g.y
  y i := -g.x i
  d i := (g.d i).right
  ink t a b := g.ink t (-b) a
  turn i := by rw [g.turn, Dir.comm, Int.neg_neg]
  nextX i := by rw [g.nextY]; cases g.d (i+1) <;> rfl
  nextY i := by
    have e : (g.d (i+1)).right.dy = -(g.d (i+1)).dx := by
      cases g.d (i+1) <;> rfl
    rw [g.nextX, e]
    omega
  update i a b := by
    rw [g.update]
    have e : -b = g.x i ∧ a = g.y i ↔ a = g.y i ∧ b = -g.x i := by omega
    simp only [e]

theorem rotate_read (t : Nat) : g.rotate.read t = g.read t := by
  simp [read,rotate]

theorem rotate_cost (u e : Nat) : g.rotate.cost u e = g.cost u e := by
  have eq : g.rotate.demand u = g.demand u := by
    funext i
    apply propext
    have e' : ∀ j, g.rotate.x j = g.rotate.x i ∧ g.rotate.y j = g.rotate.y i ↔
                    g.x j = g.x i ∧ g.y j = g.y i := by
      intro j
      change g.y j = g.y i ∧ -g.x j = -g.x i ↔ _
      omega
    simp only [demand,g.rotate_read,e']
  unfold cost
  rw [eq]

theorem rotate_tail : g.rotate.tail → g.tail := by
  rintro ⟨t,p,pp,a,b,nz,s⟩
  refine ⟨t,p,pp,-b,a,by omega,?_⟩
  intro j hj
  obtain ⟨x,y,d,r⟩ := s j hj
  rw [g.rotate_read, g.rotate_read] at r
  change g.y (j+p) = g.y j + a at x
  change -g.x (j+p) = -g.x j + b at y
  exact ⟨by omega,x,Dir.right_inj d,r⟩

def boxed (R : Nat) : Prop :=
    g.x 0 ≤ R ∧ -(R:Int) ≤ g.x 0 ∧ g.y 0 ≤ R ∧ -(R:Int) ≤ g.y 0 ∧
    ∀ i j : Int, ((R:Int) < i ∨ i < -(R:Int) ∨ R < j ∨ j < -(R:Int)) → g.ink 0 i j = false

theorem boxed_rot {R : Nat} (c : g.boxed R) : g.rotate.boxed R := by
  obtain ⟨a,b,c,d,e⟩ := c
  refine ⟨c,d,?_,?_,?_⟩
  · change -g.x 0 ≤ (R:Int); omega
  · change -(R:Int) ≤ -g.x 0; omega
  · intro i j h
    exact e (-j) i (by omega)

/-- A low-activity cut within h places before every record beyond the box. -/
def recent (R L h m : Nat) : Prop :=
  ∀ t, t < L → R < g.x t → g.Record t →
       ∃ u, u ≤ t ∧ t-u ≤ h ∧ g.cost u L ≤ m

def tracks (R L h m : Nat) : Prop :=
  g.recent R L h m ∧ g.rotate.recent R L h m ∧
   g.rotate.rotate.recent R L h m ∧ g.rotate.rotate.rotate.recent R L h m

theorem recent_of_all {L R m : Nat}
    (limited : ∀ j, j < L → g.cost j L ≤ m) : g.recent R L 0 m :=
  fun t ht _ _ => ⟨t,by omega,by omega,limited _ ht⟩

theorem tracks_of_all {L R m : Nat}
    (limited : ∀ j, j < L → g.cost j L ≤ m) : g.tracks R L 0 m := by
  refine ⟨g.recent_of_all limited, g.rotate.recent_of_all ?_,
         g.rotate.rotate.recent_of_all ?_,g.rotate.rotate.rotate.recent_of_all ?_⟩ <;>
    intro j hj <;> simp only [rotate_cost] <;> exact limited j hj

def radius (j : Nat) : Nat := max (g.x j).natAbs (g.y j).natAbs

theorem radius_bound {X r h R m L : Nat}
    (px : 0 < X) (pr : 0 < r) (rh : h+1 ≤ r*r)
    (nt : ¬g.tail) (sz : (X*r)^(2^(m+1)) ≤ L)
    (c : g.boxed R) (bud : g.tracks R L h m) :
    ∀ j, j < L → X * (g.radius j - R) ≤ 2 * coeff m * L := by
  intro j hj
  have localBound (f : Path) (nf : ¬f.tail) (fc : f.boxed R) (b : f.recent R L h m) :
      X * (f.x j - R).toNat ≤ 2 * coeff m * L := by
    refine f.coordinate px pr rh nf m L sz R fc.1
         (fun _ _ hi => fc.2.2.2.2 _ _ (Or.inl hi)) b j hj
  have nr := mt g.rotate_tail nt
  have ns := mt g.rotate.rotate_tail nr
  have nd := mt g.rotate.rotate.rotate_tail ns
  have cr := g.boxed_rot c
  have cs := g.rotate.boxed_rot cr
  have cd := g.rotate.rotate.boxed_rot cs
  obtain ⟨a,b,d,e⟩ := bud
  have hE := localBound _ nt c a
  have hN := localBound _ nr cr b
  have hW := localBound _ ns cs d
  have hS := localBound _ nd cd e
  change X * (g.y j - (R:Int)).toNat ≤ _ at hN
  change X * (-g.x j - (R:Int)).toNat ≤ _ at hW
  change X * (-g.y j - (R:Int)).toNat ≤ _ at hS
  have hx : g.radius j - R = (g.x j - (R:Int)).toNat ∨
            g.radius j - R = (g.y j - (R:Int)).toNat ∨
            g.radius j - R = (-g.x j - (R:Int)).toNat ∨
            g.radius j - R = (-g.y j - (R:Int)).toNat := by
    unfold radius
    omega
  rcases hx with hx|hx|hx|hx
  · rw [hx]; exact hE
  · rw [hx]; exact hN
  · rw [hx]; exact hW
  · rw [hx]; exact hS

theorem bounded_activity {X R m L : Nat}
    (px : 0 < X) (nt : ¬g.tail) (sz : X^(2^(m+1)) ≤ L)
    (c : g.boxed R) (bud : ∀ j, j < L → g.cost j L ≤ m) :
    ∀ j, j < L → X * (g.radius j - R) ≤ 2 * ((5+2*m)*2^m) * L := by
  exact g.radius_bound (r:=1) px (by decide) (by decide) nt
           (by rwa [Nat.mul_one]) c (g.tracks_of_all bud)

end
end Path
end Langton.Records
