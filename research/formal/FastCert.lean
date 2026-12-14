import Continuation
import DeepReplay

set_option maxHeartbeats 4000000

namespace Langton.Cert.Data

/-- Materialize the list of 104 sites once. This is definitionally the same
check as Data.ok, but caching the region makes evaluation much cheaper. -/
@[noinline] def quick (f : Data) (points : List Point) : Prop :=
  let within := fun p => f.side p && region f.d points p
  (if f.left then (f.d.east || f.d.north) else (!f.d.east || !f.d.north)) = true ∧
  (∀ i : Fin 105, f.side (run i.val f.introState).head.pos = true) ∧
  bit f.introState ≠ bit (run 104 f.introState) ∧
  (∀ i : Fin 104, bit (run (1+i.val) f.introState) = letter (f.phase+i.val)) ∧
  cost illegal 105 f.introState = f.charge ∧
  f.out.head = trH f.d 1 f.tile.head ∧
  compareTape f.d within f.tile f.out = true ∧
  (∀ i : Fin 104, within (run i.val f.state).head.pos = true) ∧
  (∀ i : Fin 104, bit (run i.val f.state) = letter (f.phase+i.val)) ∧
  (∀ i : Fin 105, cost illegal i.val f.state = 0)

@[noinline] def qDec (f : Data) (points : List Point) : Decidable (quick f points) := by
  unfold quick
  infer_instance

@[noinline] def check (f : Data) : Bool :=
  @decide _ (qDec f (Tail.touched 104 f.state))

theorem check_sound (f : Data) (e : check f = true) : f.ok := by
  unfold check at e
  exact of_decide_eq_true e

end Langton.Cert.Data

namespace Langton.Deep
open Replay Cert

def phase (j : Fin 10) : Nat :=
  if j.val = 2 then 25 else if j.val = 6 ∨ j.val = 9 then 24 else 0

def extra (j : Fin 10) : Nat := [5,5,2,6,6,5,10,6,6,10][j.val]?.getD 0

def data (j : Fin 10) : Data :=
  ⟨finalBoard j, ⟨decide (j.val ≠ 1),false⟩, phase j, extra j, 105, false⟩

def data7 : Data := ⟨final7, ⟨true,false⟩, 0, 6, 65, false⟩

theorem certified : ∀ j, (data j).ok := by
  have e : ∀ j, (data j).check = true := by native_decide
  exact fun j => Data.check_sound _ (e j)
theorem certified7 : data7.ok := by apply Data.check_sound; native_decide

end Langton.Deep

