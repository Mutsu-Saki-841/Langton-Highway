import EntryRoots

/-! Kernel evaluation of the three finite reverse trees. Little-endian
indices here are local to the fast nine-bit membership filter. Soundness
needs only the checked inclusion of the 104 standard instances. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 60000
set_option exponentiation.threshold 512
set_option maxHeartbeats 160000000

def Twelve (s : State) : Prop := ∀ i, atStart (run i s) 12

def accept12 (u : Word) : Bool := (List.range 104).any fun p => stdWord p 12 == u

theorem gate12 (s : State) : accept12 (see 12 s) = true ↔ atStart s 12 := by
  simp only [accept12,List.any_eq_true,List.mem_range,beq_iff_eq,atStart,legal]
  exact exists_congr fun p => and_congr_right fun _ => eq_comm.trans (see_std s p 12)

theorem spine11 {s : State} {b : Bool} {n : Nat} (h : Spine s b n) :
    see 11 s = (tile b).take 11 := by
  cases n with
  | zero =>
    rw [(see_std s (phaseAt b) 11).mpr (fun i _ => spineZero h i)]
    cases b <;> decide
  | succ n =>
    have e := (spineStep h).1
    rw [← seeTake s 11 (tile b).length (by rw [tileLength]; decide),e]

def index9 : Word → Nat
  | [] => 0
  | b::s => (if b then 1 else 0) + 2*index9 s

def mask9 : Nat := 1005203086793022508207649762709670526493058179489746806242398797070152097952785830225195488725804430757632713791243368368968565918210780654417018880

def accept9 (u : Word) : Bool :=
  (mask9 / (2^index9 u)) % 2 == 1

theorem passes : ∀ p : Fin 104, accept9 (stdWord p 9) = true := by decide

theorem accept_window {s : State} (h : atStart s 9) : accept9 (see 9 s) = true := by
  obtain ⟨p,hp,w⟩ := h
  rw [(see_std s p 9).mpr w]
  exact passes ⟨p,hp⟩

structure Cursor where
  pos : Point
  dir : Nat
  front : Word
  patch : Table
  score : Nat

def root (k : Kind) : Cursor := ⟨(0,0),0,[],k.table,k.low⟩

def Cursor.prev (r : Cursor) := prevPos r.pos r.dir

def Cursor.before (r : Cursor) (b : Bool) : Cursor :=
  ⟨r.prev,unturn r.dir b,b::r.front,(r.prev,b)::r.patch,
     account r.score b (probe r.prev r.patch)⟩

def permits (k : Kind) (r : Cursor) (b : Bool) : Bool :=
  (!(k.locked && r.front.isEmpty) || b) &&
  accept9 (b :: (r.front ++ tile k.east).take 8) &&
  !(probe r.prev r.patch == some b)

def testNode (k : Kind) (r : Cursor) : Prop :=
  let a := k.high+r.score
  accept12 ((r.front ++ tile k.east).take 12) = true ∧
  11 ≤ a+2*k.minimum ∧ r.front.length ≤ latest a ∧
  (r.front.length = latest a → k = .a ∧
    ((a=9 ∧ r.front=C) ∨ (a=10 ∧ r.front=Q) ∨
     (a=11 ∧ r.front=C++A) ∨ (a=12 ∧ r.front=Q++A)))

instance (k : Kind) (r : Cursor) : Decidable (testNode k r) := by
  unfold testNode
  infer_instance

def close (k : Kind) (r : Cursor) : Bool :=
  (r.front.take (r.front.length-24) ++ tile k.east) == r.front

def check (k : Kind) : Nat → Cursor → Bool
  | 0, r => close k r
  | n+1, r =>
    decide (testNode k r) &&
    (!permits k r false ||
     (decide (heightAt k.east r.prev ≤ 1) && check k n (r.before false))) &&
    (!permits k r true ||
     (decide (heightAt k.east r.prev ≤ 1) && check k n (r.before true)))

theorem treeZ : check .z 24 (root .z) = true := by decide
theorem treeA : check .a 47 (root .a) = true := by decide
theorem treeD : check .d 48 (root .d) = true := by decide

theorem checked (k : Kind) : check k k.depth (root k) = true := by
  cases k
  · exact treeZ
  · exact treeA
  · exact treeD

theorem stopping {k : Kind} {n : Nat} {r : Cursor} (h : check k (n+1) r = true) :
    testNode k r := by
  rw [check,Bool.and_eq_true,Bool.and_eq_true] at h
  exact of_decide_eq_true h.1.1

theorem passing {k : Kind} {n : Nat} {r : Cursor} {b : Bool}
    (h : check k (n+1) r = true) (ok : permits k r b = true) :
    heightAt k.east r.prev ≤ 1 ∧ check k n (r.before b) = true := by
  rw [check,Bool.and_eq_true,Bool.and_eq_true] at h
  cases b with
  | false => simpa [ok] using h.1.2
  | true => simpa [ok] using h.2

#print axioms treeZ
#print axioms treeA
#print axioms treeD
end Langton.Entry
