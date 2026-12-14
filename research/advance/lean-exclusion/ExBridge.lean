import ExKernel
import ExPump
import MotifCore
import BlankPeriod

/-! Representation and simulation lemmas for the signed-coordinate checker. -/

namespace Langton.Exclusion

/-- Same all-white state as Blank.initial. This name avoids the full
    positive-example dependency chain for the connected threshold. -/
def allWhite : State := ⟨origin,fun _ => false⟩

def board (a : ByteArray) : Tape := fun p => lookup a p.1 p.2
def view (x y : Int) (d h : Nat) (a : ByteArray) : State :=
  ⟨⟨(x,y),d,h⟩,board a⟩
def seed (s : Shape) : State := ⟨origin,fun p => s.contains p⟩

theorem fit_addr {x y u v : Int} (a : fitting x y) (b : fitting u v) :
    location x y = location u v ↔ x = u ∧ y = v := by
  simp only [fitting,decide_eq_true_eq] at a b
  unfold location
  omega

theorem size_write (a : ByteArray) (x y : Int) (b : Bool) :
    (write a x y b).size = a.size := by
  cases a
  unfold write
  split <;> simp [ByteArray.set,ByteArray.size]

theorem get_write {a : ByteArray} {x y : Int} (h : valid a x y) (b : Bool) (p : Point) :
    board (write a x y b) p =
      if p = (x,y) then b else board a p := by
  obtain ⟨u,v⟩ := p
  simp only [valid,Bool.and_eq_true,decide_eq_true_eq] at h
  cases a
  by_cases hp : (u,v) = (x,y)
  · cases Prod.mk.inj hp with
    | intro h₁ h₂ =>
      subst u v
      simp only [ByteArray.size] at h
      cases b <;> simp [board,lookup,h.1,h.2,write,ByteArray.set,ByteArray.size,ByteArray.get]
  · by_cases hf : fitting u v = true
    · have hn : location u v ≠ location x y :=
        fun q => hp (Prod.ext ((fit_addr hf h.1).mp q).1 ((fit_addr hf h.1).mp q).2)
      simp only [ByteArray.size] at h
      simp [board,lookup,hf,write,h.2,hp,ByteArray.set,ByteArray.size,ByteArray.get]
      split <;> simp [Array.getElem_set,Ne.symm hn] <;> rfl
    · simp [board,lookup,hf,hp]

theorem size_black (l : List Site) (a : ByteArray) :
    (addBlack l a).size = a.size := by
  induction l generalizing a with
  | nil => rfl
  | cons p l ih => simp [addBlack,ih,size_write]

theorem site_valid {a : ByteArray} (sz : a.size = width*width)
    {x y : Int} (h : fitting x y) : valid a x y := by
  simp only [valid,h,Bool.true_and,decide_eq_true_eq,sz,width,location]
  simp only [fitting,decide_eq_true_eq] at h
  omega

theorem board_add {a : ByteArray} (sz : a.size = width*width)
    {l : List Site} (h : fits l) (p : Point) :
    board (addBlack l a) p = (l.contains p || board a p) := by
  induction l generalizing a with
  | nil => simp [addBlack]
  | cons q l ih =>
    simp only [fits,List.all_cons,Bool.and_eq_true] at h
    rw [addBlack,ih ((size_write ..).trans sz) h.2,get_write (site_valid sz h.1)]
    by_cases eq : p = q
    · simp [eq]
    · simp [eq]

theorem blank_view : board blankBytes = fun _ => false := by
  funext p
  unfold board lookup blankBytes
  split
  · split
    · simp [ByteArray.get]
    · rfl
  · rfl

theorem blank_size : blankBytes.size = width*width := by simp [blankBytes,ByteArray.size]

theorem seeded {s : Shape} (ok : fits s) :
    view 0 0 0 1 (addBlack s blankBytes) = seed s := by
  apply congrArg (State.mk origin)
  funext p
  rw [board_add blank_size ok,blank_view]
  simp

theorem moved (x y : Int) (d : Nat) :
    (mx x d, my y d) = advance (x,y) d := by
  match d with
  | 0 | 1 | 2 | n+3 => simp [mx,my,advance] <;> omega

theorem step_view {a : ByteArray} {x y : Int} (h : valid a x y) (d hist : Nat) :
    let b := lookup a x y
    let q := rotate d b
    view (mx x q) (my y q) q (storeBit hist b) (write a x y (!b)) =
      Mark.step (view x y d hist a) := by
  dsimp
  unfold view
  rw [moved]
  apply congrArg (State.mk _)
  funext p
  exact get_write h _ p

/-- Only the history register changes when using the 20-bit observer. -/
def Same (s t : State) : Prop :=
  s.head.pos = t.head.pos ∧ s.head.dir = t.head.dir ∧ s.tape = t.tape

theorem Same.read {s t : State} (h : Same s t) : black s = black t := by
  rw [black,black,h.1,h.2.2]

theorem Same.step {s t : State} (h : Same s t) : Same (Mark.step s) (Langton.step t) := by
  simp only [Same,Mark.step,Mark.nextHead,Langton.step,nextHead,h.read,h.1,h.2.1,h.2.2,and_self]

theorem same_run (s : State) (n : Nat) : Same (Mark.run n s) (run n s) := by
  have aux (s t : State) (h : Same s t) (k : Nat) : Same (Mark.run k s) (run k t) := by
    induction k generalizing s t with
    | zero => exact h
    | succ k ih => exact ih _ _ h.step
  exact aux s s ⟨rfl,rfl,rfl⟩ n

theorem mark_read (n : Nat) (s : State) :
    bit (Mark.run n s) = bit (run n s) := by simp only [bit,(same_run s n).read]

theorem mark_add (n m : Nat) (s : State) :
    Mark.run (n+m) s = Mark.run m (Mark.run n s) := by
  induction n generalizing s with
  | zero => simp [Mark.run]
  | succ n ih => rw [Nat.succ_add,Mark.run,Mark.run,ih]

end Langton.Exclusion
