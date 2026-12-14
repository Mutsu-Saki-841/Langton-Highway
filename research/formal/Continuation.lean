import Seven
import WideBase

/-!
Generic terminal certificate. It works for each of the four diagonal velocities
and both sides of a cut. The tape of the partner run can be completely
arbitrary off the observed side, even infinite. No postulated time limit.
-/
namespace Langton.Cert

open Replay

structure Drift where
  east : Bool
  north : Bool
  deriving DecidableEq, Repr

def tr (d : Drift) (k : Nat) (p : Point) : Point :=
  (if d.east then p.1 + 2*(k:Int) else p.1 - 2*(k:Int),
   if d.north then p.2 + 2*(k:Int) else p.2 - 2*(k:Int))

def back (d : Drift) (p : Point) : Point :=
  (if d.east then p.1 - 2 else p.1 + 2,
   if d.north then p.2 - 2 else p.2 + 2)

def trH (d : Drift) (k : Nat) (a : Head) : Head := {a with pos := tr d k a.pos}

theorem tr_back (d : Drift) (p : Point) : back d (tr d 1 p) = p := by
  rcases d with ⟨e,n⟩
  cases e <;> cases n <;> apply Prod.ext <;> simp [back, tr] <;> omega

theorem tr_zero (d : Drift) (p : Point) : tr d 0 p = p := by simp [tr]

theorem tr_plus (d : Drift) (k : Nat) (p : Point) :
    tr d (k+1) p = tr d k (tr d 1 p) := by
  rcases d with ⟨e,n⟩
  cases e <;> cases n <;> apply Prod.ext <;> simp [tr] <;> omega

theorem tr_inj {d : Drift} {k : Nat} {p q : Point} : tr d k p = tr d k q ↔ p = q := by
  rcases d with ⟨e,n⟩
  cases p; cases q; cases e <;> cases n <;> simp [tr]

theorem tr_step (d : Drift) (k : Nat) (p : Point) (b : Nat) :
    advance (tr d k p) b = tr d k (advance p b) := by
  unfold advance
  split <;> apply Prod.ext <;> simp [tr] <;> split <;> omega

/-- Test the half-line through q in steps of the drift. -/
def ray (d : Drift) (q p : Point) : Bool :=
  decide ((if d.east == d.north then p.1-q.1 = p.2-q.2 else p.1-q.1 = q.2-p.2)
    ∧ (p.2-q.2)%2 = 0 ∧ (if d.north then p.2 ≥ q.2 else p.2 ≤ q.2))

theorem ray_closed (d : Drift) (q p : Point) (h : ray d q p = true) :
    ray d q (tr d 1 p) = true := by
  rcases d with ⟨e,n⟩
  cases e <;> cases n <;> simp [ray,tr] at * <;> omega

def region (d : Drift) (points : List Point) (p : Point) : Bool :=
  points.any (fun q => ray d q p)

theorem region_closed (d : Drift) (points : List Point) (p : Point)
    (hp : region d points p = true) : region d points (tr d 1 p) = true := by
  obtain ⟨q,hq,h⟩ := List.any_eq_true.mp hp
  exact List.any_eq_true.mpr ⟨q,hq,ray_closed _ _ _ h⟩

/-- A finite test for agreement on a possibly infinite region, using both
finite supports. No complementary part of the lattice has to be enumerated. -/
def compareTape (d : Drift) (zone : Point → Bool) (old new : Packed) : Bool :=
  old.ink.toList.all (fun p => !(zone p) || new.ink.contains (tr d 1 p)) &&
  new.ink.toList.all (fun q => !(zone (back d q)) || old.ink.contains (back d q))

theorem compareTape_spec {d : Drift} {zone : Point → Bool} {old new : Packed}
    (ok : compareTape d zone old new = true) (p : Point) (hp : zone p = true) :
    (view new).tape (tr d 1 p) = (view old).tape p := by
  obtain ⟨left,right⟩ := Bool.and_eq_true _ _ |>.mp ok
  change new.ink.contains _ = old.ink.contains _
  have il : old.ink.contains p = true → new.ink.contains (tr d 1 p) = true := by
    intro a
    have b : p ∈ old.ink.toList := by
      rw [← List.contains_iff_mem, Std.HashSet.contains_toList]
      exact a
    simpa [hp] using List.all_eq_true.mp left p b
  have ir : new.ink.contains (tr d 1 p) = true → old.ink.contains p = true := by
    intro a
    have b : tr d 1 p ∈ new.ink.toList := by
      rw [← List.contains_iff_mem, Std.HashSet.contains_toList]
      exact a
    simpa [tr_back,hp] using List.all_eq_true.mp right (tr d 1 p) b
  exact Bool.eq_iff_iff.mpr ⟨ir,il⟩

def Follows (d : Drift) (zone : Point → Bool) (k : Nat) (a b : State) : Prop :=
  a.head = trH d k b.head ∧ ∀ p, zone p = true → a.tape (tr d k p) = b.tape p

namespace Follows
variable {d : Drift} {zone : Point → Bool} {k : Nat} {a b : State}

theorem read (h : Follows d zone k a b) (hb : zone b.head.pos = true) : black a = black b := by
  unfold black
  rw [h.1]
  exact h.2 _ hb

theorem pay (h : Follows d zone k a b) (hb : zone b.head.pos = true) : fee illegal a = fee illegal b := by
  simp only [fee, bit, h.1, h.read hb, trH]

theorem next (h : Follows d zone k a b) (hb : zone b.head.pos = true) :
    Follows d zone k (step a) (step b) := by
  constructor
  · simp only [step, h.1, h.read hb, nextHead, trH, tr_step]
  · intro p hp
    simp only [step, flip, h.1, trH, tr_inj, h.2 p hp, h.2 _ hb]

theorem follow (h : Follows d zone k a b) (n : Nat)
    (stay : ∀ i, i < n → zone (run i b).head.pos = true) :
    Follows d zone k (run n a) (run n b) ∧ cost illegal n a = cost illegal n b := by
  induction n generalizing a b with
  | zero => exact ⟨h, rfl⟩
  | succ n ih =>
    have c : zone b.head.pos = true := stay 0 (Nat.zero_lt_succ n)
    have r := ih (h.next c) (fun i h' => stay (i+1) (Nat.succ_lt_succ h'))
    exact ⟨r.1, by rw [cost, cost, h.pay c, r.2]⟩

theorem compose (h : Follows d zone k a b) {s : State} (t : Follows d zone 1 b s)
    (closed : ∀ p, zone p = true → zone (tr d 1 p) = true) :
    Follows d zone (k+1) a s := by
  constructor
  · rw [h.1, t.1]
    unfold trH
    rw [tr_plus d k]
  · intro p hp
    rw [tr_plus, h.2 _ (closed p hp), t.2 p hp]
end Follows

/-- A short replay starting exactly one update before the asserted onset. -/
structure Data where
  start : Packed
  d : Drift
  phase : Nat
  charge : Nat
  cut : Int
  left : Bool

namespace Data

def side (f : Data) (p : Point) : Bool := decide (height p < f.cut) == f.left
def introState (f : Data) := view f.start
def tile (f : Data) := walk 105 f.start
def state (f : Data) := view f.tile
def out (f : Data) := walk 104 f.tile
def zone (f : Data) : Point → Bool :=
  let inside := region f.d (Tail.touched 104 f.state)
  fun p => f.side p && inside p

def ok (f : Data) : Prop :=
  (if f.left then (f.d.east || f.d.north) else (!f.d.east || !f.d.north)) = true ∧
  (∀ i : Fin 105, f.side (run i.val f.introState).head.pos = true) ∧
  bit f.introState ≠ bit (run 104 f.introState) ∧
  (∀ i : Fin 104, bit (run (1+i.val) f.introState) = letter (f.phase+i.val)) ∧
  cost illegal 105 f.introState = f.charge ∧
  f.out.head = trH f.d 1 f.tile.head ∧
  compareTape f.d f.zone f.tile f.out = true ∧
  (∀ i : Fin 104, f.zone (run i.val f.state).head.pos = true) ∧
  (∀ i : Fin 104, bit (run i.val f.state) = letter (f.phase+i.val)) ∧
  (∀ i : Fin 105, cost illegal i.val f.state = 0)

instance (f : Data) : Decidable f.ok := by unfold ok; infer_instance

theorem state_eq (f : Data) : run 105 f.introState = f.state :=
  (walk_spec 105 f.start).symm

variable {f : Data}

theorem closed (h : f.ok) (p : Point) (hp : f.zone p = true) :
    f.zone (tr f.d 1 p) = true := by
  unfold zone at hp ⊢
  obtain ⟨hleft,hr⟩ := (Bool.and_eq_true _ _).mp hp
  refine (Bool.and_eq_true _ _).mpr ⟨?_, region_closed _ _ _ hr⟩
  have hc := h.1
  cases eq : f.d with
  | mk e n =>
    rw [eq] at hc
    cases hl : f.left <;>
      cases e <;> cases n <;> simp [side, hl, height, tr] at * <;> omega

theorem single (h : f.ok) : Follows f.d f.zone 1 (run 104 f.state) f.state := by
  obtain ⟨_,_,_,_,_,a,b,_⟩ := h
  unfold state
  rw [← walk_spec]
  exact ⟨a,compareTape_spec b⟩

theorem inside (h : f.ok) (i : Nat) (hi : i < 104) :
    f.zone (run i f.state).head.pos = true := by
  obtain ⟨_,_,_,_,_,_,_,a,_⟩ := h
  exact a ⟨i,hi⟩

theorem chip (h : f.ok) (i : Nat) (hi : i ≤ 104) : cost illegal i f.state = 0 := by
  obtain ⟨_,_,_,_,_,_,_,_,_,a⟩ := h
  exact a ⟨i,by omega⟩

theorem forever {a : State} (h : f.ok) (init : Follows f.d f.zone 0 a f.state) (k : Nat) :
    Follows f.d f.zone k (run (104*k) a) f.state ∧ cost illegal (104*k) a = 0 := by
  induction k with
  | zero => exact ⟨init,rfl⟩
  | succ k ih =>
    rw [Nat.mul_succ, Tail.run_add, Tail.cost_add]
    have tile := ih.1.follow 104 (inside h)
    refine ⟨tile.1.compose (single h) (closed h), ?_⟩
    rw [ih.2, tile.2, chip h 104 (by decide)]

theorem after {a : State} (h : f.ok) (init : Follows f.d f.zone 0 a f.state) (t : Nat) :
    bit (run t a) = letter (f.phase+t) ∧ cost illegal t a = 0 := by
  let k := t / 104
  let i := t % 104
  have e : t = 104*k + i := (Nat.div_add_mod t 104).symm
  have hi : i < 104 := Nat.mod_lt _ (by decide)
  have hk := forever h init k
  have r := hk.1.follow i (fun j hj => inside h j (by omega))
  have same : bit (run i (run (104*k) a)) = bit (run i f.state) := by
    simp only [bit, r.1.read (inside h i hi)]
  have ph : letter (f.phase + t) = letter (f.phase + i) := by
    unfold letter
    have eq : (f.phase+t)%104 = (f.phase+i)%104 := by omega
    rw [eq]
  rw [ph, e, Tail.run_add, Tail.cost_add, same, hk.2, r.2, chip h i (by omega)]
  obtain ⟨_,_,_,_,_,_,_,_,b,_⟩ := h
  exact ⟨b ⟨i,hi⟩, rfl⟩

theorem certify {a : State} (h : f.ok) (hd : a.head = f.introState.head)
    (ht : ∀ p, f.side p = true → a.tape p = f.introState.tape p) :
    bit a ≠ bit (run 104 a) ∧
    (∀ t, bit (run (1+t) a) = letter (f.phase+t)) ∧
    (∀ t, cost illegal (105+t) a = f.charge) := by
  have init : Follows f.d f.side 0 a f.introState := by
    constructor
    · simp [hd,trH,tr_zero]
    · intro p hp
      rw [tr_zero,ht p hp]
  have stay : ∀ i, i < 105 → f.side (run i f.introState).head.pos = true :=
    fun i hi => h.2.1 ⟨i,hi⟩
  have atTile := init.follow 105 stay
  rw [state_eq] at atTile
  have nearTile : Follows f.d f.zone 0 (run 105 a) f.state :=
    ⟨atTile.1.1,fun p hp => atTile.1.2 p ((Bool.and_eq_true _ _).mp hp).1⟩
  have tail := after h nearTile
  have agreeFirst (i : Nat) (hi : i < 105) : bit (run i a) = bit (run i f.introState) := by
    have same := (init.follow i (fun j hj => stay j (by omega))).1
    simp only [bit,same.read (stay i hi)]
  obtain ⟨_,_,bad,w,cost',_⟩ := h
  refine ⟨?_,?_,?_⟩
  · have e : bit a = bit f.introState := agreeFirst 0 (by decide)
    rw [e,agreeFirst 104 (by decide)]
    exact bad
  · intro t
    by_cases b : t < 104
    · rw [agreeFirst _ (by omega)]
      exact w ⟨t,b⟩
    · have e : 1+t = 105+(t-104) := by omega
      rw [e, Tail.run_add, (tail (t-104)).1]
      have h' : f.phase+t = (f.phase+(t-104))+104 := by omega
      rw [h',letter_period]
  · intro t
    rw [Tail.cost_add,atTile.2,cost',(tail t).2,Nat.add_zero]
end Data
end Langton.Cert

