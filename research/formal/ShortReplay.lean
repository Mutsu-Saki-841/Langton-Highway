import Seven
import DeepGeometry

/-!
Seventeen distinct masks with the same two marked cut records.
The anchors are the starting translations in the 4 by 4 census.
An entry supplies the onset and the full count at that translation.
Its stop time is the preceding instant, immediately before the last
failure of 104-periodicity. All 17 walks finish with precisely the
same head and ink on the open half-plane h < 22 as the short 0x1176
witness. This allows the original infinite continuation to be reused.
-/
namespace Langton.Short
open Replay
open Deep (maskCells maskOffset)

structure Entry where
  mask : Nat
  anchor : Point
  e : Nat
  d : Nat

/-- In increasing mask order, with bit i located at (i % 4, i / 4). -/
def entries : List Entry :=
  [⟨0x1176, (-144,-117), 34095, 12705⟩,
   ⟨0x1437, (-143,-117), 25051, 8064⟩,
   ⟨0x1CE8, (-147,-116), 25943, 8290⟩,
   ⟨0x1CFB, (-147,-116), 25939, 8292⟩,
   ⟨0x453A, (-145,-116), 25047, 7932⟩,
   ⟨0x639C, (-145,-118), 27719, 9385⟩,
   ⟨0x6E3E, (-141,-122), 49799, 20978⟩,
   ⟨0x738C, (-145,-118), 27179, 9065⟩,
   ⟨0x7DEF, (-141,-120), 43939, 18056⟩,
   ⟨0x9602, (-141,-124), 25959, 8437⟩,
   ⟨0x9603, (-141,-124), 25955, 8445⟩,
   ⟨0x9606, (-141,-124), 25951, 8430⟩,
   ⟨0x96CE, (-141,-124), 25947, 8433⟩,
   ⟨0xA3C8, (-143,-122), 33359, 12212⟩,
   ⟨0xE8C1, (-144,-121), 35995, 13611⟩,
   ⟨0xEFFC, (-142,-122), 32339, 11795⟩,
   ⟨0xF273, (-147,-118), 25355, 8094⟩]

theorem size : entries.length = 17 := by rfl

def row (j : Fin 17) := entries[j.val]'(by rw [size]; exact j.isLt)
def E (j : Fin 17) (n : Nat) := (row j).e + 220*n
def D (j : Fin 17) (n : Nat) := (row j).d + 47*n
def stop (j : Fin 17) := (row j).e - 1

def base (j : Fin 17) : State :=
  ⟨origin, fun p => (maskCells (row j).mask (row j).anchor).contains p⟩

def seed (j : Fin 17) (n : Nat) : State := shiftSeed n (base j)

theorem distinct : (entries.map Entry.mask).Nodup := by decide

theorem entry_bounds (j : Fin 17) :
    (row j).mask < 65536 ∧ (row j).e > 0 ∧
    (row j).anchor.1 ≤ -140 ∧ (row j).anchor.2 ≤ -115 := by
  revert j
  decide

theorem seed_mask (j : Fin 17) (n : Nat) (p : Point) :
    (seed j n).tape p = true ↔
      p ∈ maskCells (row j).mask (jumpPoint n (row j).anchor) := by
  change (maskCells _ _).contains (p.1+2*(n:Int), p.2+2*(n:Int)) = true ↔ _
  rw [List.contains_iff_mem]
  cases p
  simp only [maskCells, List.mem_map, maskOffset, jumpPoint, Prod.mk.injEq]
  apply exists_congr
  intro i
  exact and_congr Iff.rfl (by omega)

theorem seed_bit (j : Fin 17) (n : Nat) (p : Point) :
    (seed j n).tape p = true ↔
    ∃ i : Nat, i < 16 ∧ (row j).mask.testBit i = true ∧
      p = maskOffset (jumpPoint n (row j).anchor) i := by
  rw [seed_mask]
  simp only [maskCells, List.mem_map, List.mem_filter, List.mem_range]
  apply exists_congr
  intro i
  rw [and_assoc]
  exact and_congr Iff.rfl (and_congr Iff.rfl eq_comm)

theorem white (j : Fin 17) (p : Point) (hp : height p < 26) :
    (base j).tape p = false := by
  apply Bool.eq_false_iff.mpr
  intro h
  obtain ⟨i,hi,_,rfl⟩ := List.mem_map.mp (List.contains_iff_mem.mp h)
  have hi' := List.mem_range.mp (List.mem_filter.mp hi).1
  obtain ⟨_,_,hx,hy⟩ := entry_bounds j
  simp only [height,maskOffset] at hp
  omega

/- A single pass computes the final board, all three totals and both cut
records. The induction below relates every field to the abstract run for
arbitrary initial memory and any input time. -/
private structure Log where
  board : Packed
  paid : Nat
  steps : Nat
  bad : Nat
  near : List Head
  far : List Head

private def add (c : Int) (xs : List Head) (a b : Head) : List Head :=
  if low c a = low c b then xs else xs ++ [b]

private theorem add_spec (c : Int) (xs : List Head) (a b : Head) :
    add c xs a b = xs ++ crossing c a b := by
  unfold add crossing
  split <;> simp

private def record (r : Log) : Log :=
  let a := r.board.head
  let f := fee illegal (view r.board)
  let inside := low 26 a && !(low 22 a)
  let b := tick r.board
  ⟨b, r.paid + f, r.steps + (if inside then 1 else 0), r.bad + (if inside then f else 0),
    add 22 r.near a b.head, add 26 r.far a b.head⟩

private def scan : Nat → Log → Log
  | 0, r => r
  | t+1, r => scan t (record r)

private theorem scan_spec (t : Nat) (r : Log) :
    let z := scan t r
    let s := view r.board
    view z.board = run t s ∧
    z.paid = r.paid + cost illegal t s ∧
    z.steps = r.steps + stripSteps 22 t s ∧
    z.bad = r.bad + stripCost illegal 22 t s ∧
    z.near = r.near ++ crossings 22 t s ∧
    z.far = r.far ++ crossings 26 t s := by
  induction t generalizing r with
  | zero => simp [scan,run,cost,stripSteps,stripCost,weight,crossings]
  | succ t ih =>
    obtain ⟨a,b,c,d,e,f⟩ := ih (record r)
    dsimp only
    rw [scan,a,b,c,d,e,f,run,cost,crossings,crossings]
    simp only [stripSteps,stripCost,weight,record,add_spec,tick_spec,
      Nat.add_assoc,List.append_assoc]
    repeat' first | assumption | rfl | constructor

private def init (j : Fin 17) : Packed :=
  ⟨origin, Std.HashSet.ofList (maskCells (row j).mask (row j).anchor)⟩

private theorem view_init (j : Fin 17) : view (init j) = base j :=
  congrArg (State.mk origin) (funext fun p =>
    Std.HashSet.contains_ofList (l := maskCells (row j).mask (row j).anchor) (k := p))

private def sample (j : Fin 17) := scan (stop j) ⟨init j,0,0,0,[],[]⟩

private theorem sample_spec (j : Fin 17) :
    let z := sample j
    let s := base j
    view z.board = run (stop j) s ∧
    z.paid = cost illegal (stop j) s ∧
    z.steps = stripSteps 22 (stop j) s ∧
    z.bad = stripCost illegal 22 (stop j) s ∧
    z.near = crossings 22 (stop j) s ∧
    z.far = crossings 26 (stop j) s := by
  simpa only [view_init,sample,Nat.zero_add,List.nil_append] using
    scan_spec (stop j) ⟨init j,0,0,0,[],[]⟩

private def subset (a b : Packed) : Bool :=
  a.ink.toList.all (fun p => decide (22 ≤ height p) || b.ink.contains p)

private theorem subset_spec {a b : Packed} (ha : subset a b = true)
    (p : Point) (hp : height p < 22) (h : (view a).tape p = true) :
    (view b).tape p = true := by
  have i : p ∈ a.ink.toList := by
    rw [← List.contains_iff_mem,Std.HashSet.contains_toList]
    exact h
  have v := List.all_eq_true.mp ha p i
  simpa [view, Int.not_le.mpr hp] using v

private theorem agree {a b : Packed} (h : a.head = b.head)
    (u : subset a b = true) (v : subset b a = true) :
    LeftAgree 22 (view a) (view b) :=
  ⟨h, fun p hp => Bool.eq_iff_iff.mpr ⟨subset_spec u p hp, subset_spec v p hp⟩⟩

private def reference := trace 22 22874 start []

private def valid (j : Fin 17) (r : Log) : Prop :=
  r.paid + 7 = (row j).d ∧ r.steps = 220 ∧ r.bad = 47 ∧
  r.near = reference ∧ r.far = reference.map pushHead ∧
  r.board.head = finish.head ∧ subset r.board finish = true ∧ subset finish r.board = true

private instance (j : Fin 17) (r : Log) : Decidable (valid j r) := by
  unfold valid
  infer_instance

private theorem checked : ∀ j : Fin 17, valid j (sample j) := by native_decide

theorem reference_board : view finish = end1176 := by
  rw [finish,walk_spec,start_spec,replay1176_run]

structure Result (j : Fin 17) : Prop where
  end_state : LeftAgree 22 (run (stop j) (base j)) end1176
  paid : cost illegal (stop j) (base j) + 7 = (row j).d
  steps : stripSteps 22 (stop j) (base j) = 220
  bad : stripCost illegal 22 (stop j) (base j) = 47
  shared : crossings 22 (stop j) (base j) = crossings 22 22874 seed1176
  sync : crossings 26 (stop j) (base j) = (crossings 22 (stop j) (base j)).map pushHead

theorem replay (j : Fin 17) : Result j := by
  obtain ⟨a,b,c,d,e,f⟩ := sample_spec j
  obtain ⟨A,B,C,X,Y,H,P,Q⟩ := checked j
  constructor
  · rw [← a,← reference_board]
    exact agree H P Q
  · rw [← b,A]
  · rw [← c,B]
  · rw [← d,C]
  · rw [← e,X,trace_start]
    rfl
  · rw [← f,← e,X,Y]

end Langton.Short
