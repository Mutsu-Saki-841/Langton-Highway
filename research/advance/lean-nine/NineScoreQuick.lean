import NineScoreCut

/-! Separate the known and unknown parts of a 3 × 3 mask before enumeration. -/
namespace Langton.Nine.Elim
open Entry
set_option maxRecDepth 100000
set_option maxHeartbeats 100000000

private def push (b : Bool) (n : Nat) := b.toNat + 2*n

private theorem push_merge (a b c : Bool) (x y z : Nat) :
    push (a || (b && c)) (x ||| (y &&& z)) =
      (push a x) ||| ((push b y) &&& (push c z)) := by
  apply Nat.eq_of_testBit_eq
  intro i
  cases i with
  | zero =>
    cases a <;> cases b <;> cases c <;>
      simp [push,Nat.testBit_zero,Nat.add_mul_mod_self_left]
  | succ i =>
    have step (d : Bool) (u : Nat) : (push d u).testBit i.succ = u.testBit i := by
      rw [Nat.testBit_succ,push,Nat.add_mul_div_left _ _ (by decide)]
      cases d <;> simp
    rw [Nat.testBit_or, Nat.testBit_and, step, step, step, step,
        Nat.testBit_or,Nat.testBit_and]

private theorem pack_push (s : Face) : pack s =
    push s.a (push s.b (push s.c (push s.d (push s.e (push s.f (push s.g
      (push s.h (push s.i 0)))))))) := by
  unfold pack push
  omega

private def mix (A B C : Tape) : Tape := fun q => A q || (B q && C q)

def atMask (p : Point) (B : Tape) : Nat :=
  if (p.1+p.2)%2 = 0 then pack (sample B p) else pack (rot (sample B p))

private theorem mask_mix (A B C : Tape) (p : Point) :
    atMask p (mix A B C) = atMask p A ||| (atMask p B &&& atMask p C) := by
  unfold atMask
  split <;> simp only [pack_push,rot,sample,mix]
  all_goals
    repeat' rw [← push_merge]
    rfl

def fastValue (H l : Table) (p : Point) (B : Tape) : Int :=
  let lo := atMask p (view H l (fun _ => false))
  let hi := atMask p (view H l (fun _ => true))
  let w := lo ||| (hi &&& atMask p B)
  Int.ofNat ((scoreWord >>> (12*w)) % 4096)

theorem fastValue_eq (H l : Table) (p : Point) (B : Tape) :
    fastValue H l p B = value p (sample (view H l B) p) := by
  have sameValue : mix (view H l (fun _ => false)) (view H l (fun _ => true)) B =
      view H l B := by
    funext q
    unfold mix view
    cases observed H l q with
    | none => simp
    | some b => cases b <;> simp
  dsimp only [fastValue]
  rw [← mask_mix,sameValue]
  unfold value atMask rawValue
  split <;> rfl

def certain (a b : Option Bool) : Bool :=
  match a,b with
  | some t, some s => t != s
  | _,_ => false

def diffAt (H l r : Table) (p : Point) : Bool :=
  (cells p).any fun q => certain (observed H l q) (observed H r q)

theorem diffAt_ne (H l r : Table) (p : Point) (B : Tape) (h : diffAt H l r p = true) :
    sample (view H l B) p ≠ sample (view H r B) p := by
  intro matchAll
  have rel : Agree (cells p) (view H l B) (view H r B) := by
    simp only [sample,Face.mk.injEq] at matchAll
    simp only [Agree,cells,List.forall_mem_cons,List.not_mem_nil,
        false_implies,implies_true,and_true]
    exact matchAll
  obtain ⟨q,hq,bad⟩ := List.any_eq_true.mp h
  specialize rel q hq
  unfold view at rel
  cases a : observed H l q <;> cases b : observed H r q <;> simp [a,b,certain] at bad rel
  exact bad rel

def fastPatch (H u v w : Table) (p : Point) (B : Tape) : Int :=
  if same H v w p then fastValue H v p B else
  if diffAt H v w p then fastValue H u p B else
  patch (view H u B) (view H v B) (view H w B) p

theorem fastPatch_eq (H u v w : Table) (p : Point) (B : Tape) :
    fastPatch H u v w p B = patch (view H u B) (view H v B) (view H w B) p := by
  unfold fastPatch
  split
  next e => rw [fastValue_eq,patch,if_pos (same_on H v w p B e)]
  next =>
    split
    next e => rw [fastValue_eq,patch,if_neg (diffAt_ne H v w p B e)]
    next => rfl

def fastPiece (k : Cuts) (p : Point) : Factor where
  vars := unknown k.H p
  get B := fastPatch k.H k.L₁ k.L₂ k.H p B - fastPatch k.H k.L₀ k.L₁ k.L₂ p B
  valid B C h := by
    simp only [fastPatch_eq]
    exact (piece k p).valid B C h

theorem fastPiece_eq (k : Cuts) (p : Point) : fastPiece k p = piece k p := by
  unfold fastPiece piece
  simp only [fastPatch_eq]

def fastItems (k : Cuts) (ps : List Point) : List Factor :=
  (ps.filter (fun p => !(same k.H k.L₁ k.L₂ p))).map (fastPiece k)

theorem fastItems_eq (k : Cuts) (ps : List Point) : fastItems k ps = items k ps := by
  unfold fastItems items
  simp only [funext (fastPiece_eq k)]

end Langton.Nine.Elim

