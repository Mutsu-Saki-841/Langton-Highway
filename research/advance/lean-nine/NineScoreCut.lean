import NineScoreBits
import NineAnchorFast

/-! Four snapshots in the frame at the initial marker. Unvisited colours
are shared inputs, one Boolean variable for each lattice point. -/
namespace Langton.Nine.Elim
open Entry
set_option maxRecDepth 50000
set_option maxHeartbeats 100000000

def cells (p : Point) : List Point :=
  [(p.1+0,p.2+0), (p.1+0,p.2+1), (p.1+0,p.2+2),
   (p.1+1,p.2+0), (p.1+1,p.2+1), (p.1+1,p.2+2),
   (p.1+2,p.2+0), (p.1+2,p.2+1), (p.1+2,p.2+2)]

theorem sample_on (p : Point) (B C : Tape) (h : Agree (cells p) B C) :
    sample B p = sample C p := by
  simp only [sample,Face.mk.injEq]
  repeat' first | apply And.intro | apply h _ (by simp [cells])

def observed (H l : Table) (q : Point) : Option Bool :=
  match cache l.reverse q with
  | some b => some (!b)
  | none => cache H q

def view (H l : Table) (B : Tape) (q : Point) : Bool :=
  (observed H l q).getD (B q)

theorem view_eq (H l : Table) (B : Tape)
    (fit : ∀ q b, probe q H = some b → B q = b) : view H l B = stamp l B := by
  funext q
  unfold view observed stamp
  rw [cache_sound,cache_sound]
  cases probe q l.reverse with
  | some b => rfl
  | none =>
    cases h : probe q H with
    | some b => exact (fit q b h).symm
    | none => rfl

def unknown (H : Table) (p : Point) := (cells p).filter (fun q => (cache H q).isNone)

theorem view_on (H l : Table) (p : Point) (B C : Tape)
    (h : Agree (unknown H p) B C) :
    sample (view H l B) p = sample (view H l C) p := by
  apply sample_on
  intro q hq
  unfold view observed
  cases cache l.reverse q with
  | some b => rfl
  | none =>
    cases e : cache H q with
    | some b => rfl
    | none =>
      exact h q (List.mem_filter.mpr ⟨hq,by rw [e]; rfl⟩)

def same (H l r : Table) (p : Point) : Bool :=
  (cells p).all fun q => observed H l q == observed H r q

theorem same_on (H l r : Table) (p : Point) (B : Tape) (h : same H l r p = true) :
    sample (view H l B) p = sample (view H r B) p := by
  apply sample_on
  intro q hq
  unfold view
  rw [beq_iff_eq.mp (List.all_eq_true.mp h q hq)]

structure Cuts where
  L₀ : Table
  L₁ : Table
  L₂ : Table
  H : Table

def cuts (x y z : Token) : Cuts :=
  ⟨history mark,history (mark ++ tok x),history (mark ++ tok x ++ tok y),
    history (mark ++ tok x ++ tok y ++ tok z)⟩

def piece (k : Cuts) (p : Point) : Factor where
  vars := unknown k.H p
  get B :=
    patch (view k.H k.L₁ B) (view k.H k.L₂ B) (view k.H k.H B) p -
      patch (view k.H k.L₀ B) (view k.H k.L₁ B) (view k.H k.L₂ B) p
  valid B C h := by
    unfold patch
    rw [view_on _ k.L₀ _ _ _ h,view_on _ k.L₁ _ _ _ h,view_on _ k.L₂ _ _ _ h,
        view_on _ k.H _ _ _ h]

def items (k : Cuts) (ps : List Point) : List Factor :=
  (ps.filter (fun p => !(same k.H k.L₁ k.L₂ p))).map (piece k)

theorem drop_unchanged (k : Cuts) (ps : List Point) (B : Tape) :
    total (items k ps) B = total (ps.map (piece k)) B := by
  induction ps with
  | nil => rfl
  | cons p ps ih =>
    cases e : same k.H k.L₁ k.L₂ p with
    | false =>
      simp [items,total,List.filter,e] at *
      exact ih
    | true =>
      have zero : (piece k p).get B = 0 := by
        change patch _ _ _ _ - patch _ _ _ _ = 0
        unfold patch
        rw [same_on k.H _ _ _ B e]
        simp
      simp [items,total,List.filter,e,zero] at *
      exact ih

def edgeTest (x y z : Token) (cert : List Message) : Bool :=
  let k := cuts x y z
  Elim.cert (rank9 y z - rank9 x y - 1) cert (items k (fastAnchors k.H))

theorem edgeSound (x y z : Token) (cert : List Message)
    (verified : edgeTest x y z cert = true) (B : Tape)
    (fit : ∀ q b, probe q (history (mark ++ tok x ++ tok y ++ tok z)) = some b → B q = b) :
    EdgeClaim x y z B := by
  let k := cuts x y z
  have q := cert_sound (rank9 y z - rank9 x y - 1) cert (items k (fastAnchors k.H)) verified B
  rw [fastAnchors_eq,drop_unchanged] at q
  simp only [total,List.map_map,Function.comp_def,piece,view_eq k.H _ B fit] at q
  unfold EdgeClaim
  dsimp only
  have finish (a b : Int) (hle : a ≤ b - 1) : a + 1 ≤ b := by omega
  exact finish _ _ q

end Langton.Nine.Elim
