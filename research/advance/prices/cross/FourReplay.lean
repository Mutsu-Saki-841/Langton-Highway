import MotifFive

/-!
Four one-parameter price families.  The only large finite tests needed here
are 42 replays ending just before the common mismatch and four strip tests.
A list of initial black sites is interpreted on the entire integer plane.
-/

namespace Langton.Four
open Replay

abbrev Key := Fin 4

/-- In order A, B, C, X.  The points below are at price 231. -/
def sites (d : Key) : List Point :=
  if d = 0 then [(-40,-12),(-38,-10),(-35,-2)]
  else if d = 1 then [(-54,-24),(-54,-21),(-53,-25),(-51,-25),(-50,-21)]
  else if d = 2 then
    [(-53,-24),(-53,-23),(-52,-25),(-52,-22),(-51,-23),(-50,-26),(-50,-23)]
  else [(-36,-8),(-34,-8),(-37,-7),(-36,-7),(-37,-6),(-35,-6),(-35,-5)]

def first (d : Key) : Nat := if d = 0 ∨ d = 3 then 225 else 218
def mass (d : Key) : Nat := if d = 0 then 3 else if d = 1 then 5 else 7
def delay (d : Key) : Nat := if d = 0 then 37205 else if d = 1 then 36209
  else if d = 2 then 36141 else 37653
def discount (d : Key) : Nat := if d = 0 then 5274 else if d = 1 then 5218
  else if d = 2 then 5154 else 5463

def E (d : Key) (b : Nat) := 220*b - delay d
def stop (d : Key) (b : Nat) := E d b - 1
def D (d : Key) (b : Nat) := 47*b - discount d

def move (b : Nat) (p : Point) : Point :=
  (p.1 - 2*((b:Int)-231), p.2 - 2*((b:Int)-231))
def cells (d : Key) (b : Nat) : List Point := (sites d).map (move b)
def seed (d : Key) (b : Nat) : State := ⟨origin,fun p => (cells d b).contains p⟩

theorem bounds (d : Key) : 218 ≤ first d ∧ first d ≤ 225 ∧
    delay d ≤ 37653 ∧ discount d ≤ 5463 := by
  revert d
  decide

theorem positive (d : Key) (b : Nat) (hb : first d ≤ b) : 0 < E d b := by
  have := bounds d
  unfold E
  omega

theorem geometry (d : Key) (b : Nat) : (cells d b).length = mass d ∧
    (cells d b).Nodup ∧ (∀ p, (seed d b).tape p = true ↔ p ∈ cells d b) := by
  have h : ∀ j : Key, (sites j).length = mass j ∧ (sites j).Nodup := by decide
  refine ⟨by rw [cells,List.length_map,(h d).1], ?_, fun p => List.contains_iff_mem⟩
  apply List.Pairwise.map (move b) _ (h d).2
  intro p q ne eq
  apply ne
  simp only [move,Prod.mk.injEq] at eq
  apply Prod.ext <;> omega

theorem translate (d : Key) (b k : Nat) :
    seed d (b+k) = shiftSeed k (seed d b) := by
  apply congrArg (State.mk origin)
  funext p
  rw [Bool.eq_iff_iff]
  simp only [seed,cells,List.contains_iff_mem,List.mem_map]
  apply exists_congr
  intro q
  apply and_congr_right
  intro _
  simp only [move,Prod.ext_iff]
  omega

private def initial (d : Key) (b : Nat) : Packed :=
  ⟨origin,Std.HashSet.ofList (cells d b)⟩

private theorem init_spec (d : Key) (b : Nat) : view (initial d b) = seed d b :=
  congrArg (State.mk origin) (funext fun p =>
    Std.HashSet.contains_ofList (l := cells d b) (k := p))

private theorem scores (f : Nat → Nat) (n : Nat) (a : Packed) :
    score (fee f) n a 0 = cost f n (view a) := by
  rw [score_spec,Nat.zero_add]
  generalize view a = s
  induction n generalizing s with
  | zero => rfl
  | succ n ih => rw [weight,cost,ih]

/-- The comparison of both supports is essential.  Equal cardinalities,
or testing just the last tile, would not establish equality on a half-plane. -/
private def covers (a z : Packed) : Bool :=
  a.ink.toList.all (fun p => decide (12 ≤ height p) || z.ink.contains p)

private theorem included {a z : Packed} (eq : covers a z = true)
    (p : Point) (hp : height p < 12) (hc : (view a).tape p = true) :
    (view z).tape p = true := by
  have member : p ∈ a.ink.toList := by
    rw [← List.contains_iff_mem,Std.HashSet.contains_toList]
    exact hc
  have h := List.all_eq_true.mp eq p member
  simpa [view, Int.not_le.mpr hp] using h

private theorem agree {a z : Packed} (head : a.head = z.head)
    (c₁ : covers a z = true) (c₂ : covers z a = true) :
    LeftAgree 12 (view a) (view z) :=
  ⟨head,fun p hp => Bool.eq_iff_iff.mpr ⟨included c₁ p hp,included c₂ p hp⟩⟩

private theorem finish_spec : view finish = end1176 := by
  rw [finish,walk_spec,start_spec,replay1176_run]

private def closedTest (d : Key) (b : Nat) : Prop :=
  let n := stop d b
  let a := initial d b
  let z := walk n a
  z.head = finish.head ∧ covers z finish = true ∧ covers finish z = true ∧
    score (fee Motif.pay) n a 0 + 1 = b ∧
    score (fee illegal) n a 0 + 7 = D d b

private instance (d : Key) (b : Nat) : Decidable (closedTest d b) := by
  unfold closedTest
  infer_instance

private theorem tested : ∀ d : Key, ∀ r : Fin 14,
    first d ≤ 218+r.val → closedTest d (218+r.val) := by native_decide

structure Result (d : Key) (b : Nat) : Prop where
  common : LeftAgree 12 (run (stop d b) (seed d b)) end1176
  five : cost Motif.pay (stop d b) (seed d b) + 1 = b
  ten : cost illegal (stop d b) (seed d b) + 7 = D d b

theorem closed (d : Key) (b : Nat) (hb : first d ≤ b) (h : b ≤ 231) :
    Result d b := by
  have := bounds d
  have check : closedTest d b := by
    have sub := tested d ⟨b-218,by omega⟩
    dsimp only at sub
    rw [show 218+(b-218) = b by omega] at sub
    exact sub hb
  obtain ⟨head,c₁,c₂,f,t⟩ := check
  constructor
  · rw [← init_spec,← walk_spec,← finish_spec]
    exact agree head c₁ c₂
  · rw [← init_spec,← scores]
    exact f
  · rw [← init_spec,← scores]
    exact t

private def within (s : State) : Bool := low 26 s.head && !(low 22 s.head)
private def slabTest (d : Key) : Prop :=
  let n := stop d 231
  let a := initial d 231
  let logs := trace 22 n a []
  (cells d 231).all (fun p => decide (26 ≤ height p)) = true ∧
    logs.length = 60 ∧ trace 26 n a [] = logs.map pushHead ∧
    score (fun s => if within s then 1 else 0) n a 0 = 220 ∧
    score (fun s => if within s then fee Motif.pay s else 0) n a 0 = 1 ∧
    score (fun s => if within s then fee illegal s else 0) n a 0 = 47

private instance (d : Key) : Decidable (slabTest d) := by
  unfold slabTest
  infer_instance

structure Slab (d : Key) : Prop where
  white : ∀ p, height p < 26 → (seed d 231).tape p = false
  size : (crossings 22 (stop d 231) (seed d 231)).length = 60
  sync : crossings 26 (stop d 231) (seed d 231) =
      (crossings 22 (stop d 231) (seed d 231)).map pushHead
  steps : stripSteps 22 (stop d 231) (seed d 231) = 220
  five : stripCost Motif.pay 22 (stop d 231) (seed d 231) = 1
  ten : stripCost illegal 22 (stop d 231) (seed d 231) = 47

theorem slab (d : Key) : Slab d := by
  have h : ∀ j : Key, slabTest j := by native_decide
  have facts := h d
  simp only [slabTest,trace_spec,score_spec,init_spec,List.nil_append,Nat.zero_add] at facts
  obtain ⟨white,size,sync,steps,five,ten⟩ := facts
  refine ⟨?_,size,sync,steps,five,ten⟩
  intro p hp
  have absent : p ∉ cells d 231 := by
    intro inList
    have high : 26 ≤ height p := of_decide_eq_true (List.all_eq_true.mp white p inList)
    omega
  change (cells d 231).contains p = false
  simp [absent]

end Langton.Four
