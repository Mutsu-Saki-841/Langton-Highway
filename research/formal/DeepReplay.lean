import Replay
import WideBase

/-!
Simultaneous finite certificates for the 0x4238 five-cell family.
The ten induction bases stop immediately before the final mismatch. For
residue seven the induction starts at translate seventeen. An extra finite
execution checks translate seven itself.
-/
namespace Langton.Deep
open Replay

/-- Offsets (3,0), (0,1), (1,1), (1,2), (2,3) at (-146,-117). -/
def initialCells : List Point :=
  [(-143,-117), (-146,-116), (-145,-116), (-145,-115), (-144,-114)]

def seed (n : Nat) : State :=
  shiftSeed n ⟨origin, fun p => initialCells.contains p⟩

def index (j : Fin 10) : Nat := if j.val = 7 then 17 else j.val
def base (j : Fin 10) : State := seed (index j)

def stop (j : Fin 10) : Nat :=
  [142387,125480,141338,128775,125319,143615,137775,156223,138971,180587][j.val]?.getD 0

def spent (j : Fin 10) : Nat :=
  [61809,52272,61027,53676,51526,61074,58312,65802,58182,81863][j.val]?.getD 0

def stop7 : Nat := 149311
def spent7 : Nat := 64478

theorem seed_shift (n k : Nat) : shiftSeed k (seed n) = seed (n+k) := by
  unfold seed shiftSeed
  congr 1
  funext p
  apply congrArg (List.contains initialCells)
  apply Prod.ext <;> simp <;> omega

private def first (n : Nat) : Packed :=
  ⟨origin, Std.HashSet.ofList (initialCells.map (jumpPoint n))⟩

private theorem view_first (n : Nat) : view (first n) = seed n := by
  unfold first view seed shiftSeed
  apply congrArg (State.mk origin)
  funext p
  rw [Bool.eq_iff_iff]
  simp only [Std.HashSet.contains_ofList, List.contains_iff_mem, List.mem_map]
  constructor
  · rintro ⟨z, hz, rfl⟩
    simpa [jumpPoint] using hz
  · intro h
    exact ⟨_, h, by simp [jumpPoint]⟩

theorem white_seed (n : Nat) (p : Point) (hp : height p < 105) :
    (seed n).tape p = false := by
  have h : ∀ z ∈ initialCells, 105 ≤ height z := by simp [initialCells, height]
  change initialCells.contains (p.1 + 2*(n:Int), p.2 + 2*(n:Int)) = false
  apply Bool.eq_false_iff.mpr
  intro he
  have hx := h _ (List.contains_iff_mem.mp he)
  simp only [height] at hp hx
  omega

theorem white (j : Fin 10) (p : Point) (hp : height p < 105) :
    (base j).tape p = false := white_seed _ _ hp

theorem left_start (j : Fin 10) : low 65 (base j).head = true := by rfl

/- The accumulator computes all projections in a single forward traversal.
The proof relates each field to its mathematical definition for every tape
and every finite traversal length. -/
private structure Log where
  state : Packed
  paid : Nat
  steps : Nat
  bad : Nat
  left : List Head
  right : List Head

private def logAt (c : Int) (xs : List Head) (a b : Head) : List Head :=
  if low c a = low c b then xs else xs ++ [b]

private theorem logAt_eq (c : Int) (xs : List Head) (a b : Head) :
    logAt c xs a b = xs ++ crossing c a b := by
  unfold logAt crossing
  split <;> simp

private def record (r : Log) : Log :=
  let a := r.state.head
  let f := fee illegal (view r.state)
  let inside := low 105 a && !(low 65 a)
  let b := tick r.state
  ⟨b, r.paid + f, r.steps + (if inside then 1 else 0), r.bad + (if inside then f else 0),
    logAt 65 r.left a b.head, logAt 105 r.right a b.head⟩

private def collect : Nat → Log → Log
  | 0, r => r
  | k+1, r => collect k (record r)

private structure Correct (n : Nat) (r t : Log) : Prop where
  finish : view t.state = run n (view r.state)
  paid : t.paid = r.paid + cost illegal n (view r.state)
  steps : t.steps = r.steps + wideSteps 10 65 n (view r.state)
  bad : t.bad = r.bad + wideCost illegal 10 65 n (view r.state)
  left : t.left = r.left ++ crossings 65 n (view r.state)
  right : t.right = r.right ++ crossings 105 n (view r.state)

private theorem correct (n : Nat) (r : Log) : Correct n r (collect n r) := by
  induction n generalizing r with
  | zero => constructor <;> simp [collect, run, cost, wideSteps, wideCost, weight, crossings]
  | succ n ih =>
    have hyp := ih (record r)
    rw [collect]
    constructor
    · rw [hyp.finish, run]
      exact congrArg (run n) (tick_spec r.state)
    · rw [hyp.paid, cost]
      simp only [record, tick_spec, Nat.add_assoc]
    · rw [hyp.steps, wideSteps, wideSteps, weight]
      simp only [record, tick_spec, Nat.add_assoc]
      rfl
    · rw [hyp.bad, wideCost, wideCost, weight]
      simp only [record, tick_spec, Nat.add_assoc]
      rfl
    · rw [hyp.left, crossings]
      simp only [record, logAt_eq, tick_spec, List.append_assoc]
      rfl
    · rw [hyp.right, crossings]
      simp only [record, logAt_eq, tick_spec, List.append_assoc]
      rfl

private def sample (n t : Nat) : Log := collect t ⟨first n, 0, 0, 0, [], []⟩

private structure Result (n t : Nat) (a : Log) : Prop where
  finish : run t (seed n) = view a.state
  paid : cost illegal t (seed n) = a.paid
  steps : wideSteps 10 65 t (seed n) = a.steps
  bad : wideCost illegal 10 65 t (seed n) = a.bad
  left : crossings 65 t (seed n) = a.left
  right : crossings 105 t (seed n) = a.right

private theorem sample_spec (n t : Nat) : Result n t (sample n t) := by
  have z := correct t ⟨first n, 0, 0, 0, [], []⟩
  constructor
  · simpa only [sample, view_first] using z.finish.symm
  · simpa only [sample, view_first, Nat.zero_add] using z.paid.symm
  · simpa only [sample, view_first, Nat.zero_add] using z.steps.symm
  · simpa only [sample, view_first, Nat.zero_add] using z.bad.symm
  · simpa only [sample, view_first, List.nil_append] using z.left.symm
  · simpa only [sample, view_first, List.nil_append] using z.right.symm

/-- A closed array for sharing the ten computed terminal tapes. -/
private def table : Array Log := Array.ofFn (fun j : Fin 10 => sample (index j) (stop j))
private def row (j : Fin 10) : Log :=
  table[j.val]'(by rw [table, Array.size_ofFn]; exact j.isLt)

private theorem row_spec (j : Fin 10) : Result (index j) (stop j) (row j) := by
  simp only [row, table, Array.getElem_ofFn, Fin.eta]
  exact sample_spec _ _

def finalBoard (j : Fin 10) : Packed := (row j).state
def final7 : Packed := (sample 7 stop7).state

private theorem checked : ∀ j : Fin 10,
    (row j).paid = spent j ∧
    (row j).steps = 6912 ∧
    (row j).bad = 1324 ∧
    (row j).right = (row j).left.map (jumpHead 10) ∧
    (row j).left.length = 145 ∧
    low 105 (row j).state.head = false := by
  native_decide

theorem run_eq (j : Fin 10) :
    run (stop j) (base j) = view (finalBoard j) := (row_spec j).finish

theorem cost_eq (j : Fin 10) :
    cost illegal (stop j) (base j) = spent j :=
  (row_spec j).paid.trans (checked j).1

theorem steps_eq (j : Fin 10) :
    wideSteps 10 65 (stop j) (base j) = 6912 :=
  (row_spec j).steps.trans (checked j).2.1

theorem bad_eq (j : Fin 10) :
    wideCost illegal 10 65 (stop j) (base j) = 1324 :=
  (row_spec j).bad.trans (checked j).2.2.1

theorem cross_eq (j : Fin 10) : crossings 105 (stop j) (base j) =
    (crossings 65 (stop j) (base j)).map (jumpHead 10) := by
  unfold base
  rw [(row_spec j).right, (row_spec j).left, (checked j).2.2.2.1]

theorem cross_count (j : Fin 10) : (crossings 65 (stop j) (base j)).length = 145 := by
  unfold base
  rw [(row_spec j).left, (checked j).2.2.2.2.1]

theorem right_end (j : Fin 10) :
    low 105 (run (stop j) (base j)).head = false := by
  rw [run_eq]
  exact (checked j).2.2.2.2.2

theorem run_7 : run stop7 (seed 7) = view final7 := (sample_spec 7 stop7).finish

theorem cost_7 : cost illegal stop7 (seed 7) = spent7 := by
  rw [(sample_spec 7 stop7).paid]
  native_decide

end Langton.Deep
