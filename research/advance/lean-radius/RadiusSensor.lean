import RadiusDriver
import RadiusPump
import RadiusDirect

/-! The auxiliary register has no effect on the lattice. This file
    connects the executable crossing logs to the parametric pump. -/

namespace Langton.Exclusion.Radius
open Driver

def lhs (d : Nat) (l : List Head) :=
  (l.map (Sensor.jumpHead d)).reverse.map pack

theorem crossed {d : Nat} {l r : List Head} (eq : lhs d l = rightSignals r) :
    r = l.map (Sensor.jumpHead d) := by
  have e := congrArg (List.map unpack) eq
  unfold lhs rightSignals at e
  have z : unpack ∘ pack = id := rfl
  rw [List.map_map,List.map_map,z,List.map_id,List.map_id] at e
  exact List.reverse_inj.mp e.symm

variable [Codec]

theorem alike (s : State) (n : Nat) : Same (Sensor.run n s) (Mark.run n s) := by
  have aux (s t : State) (h : Same s t) (k : Nat) :
      Same (Sensor.run k s) (Mark.run k t) := by
    induction k generalizing s t with
    | zero => exact h
    | succ k ih =>
      apply ih (Sensor.step s) (Mark.step t)
      simp only [Same,Sensor.step,Sensor.nextHead,Mark.step,Mark.nextHead,h.read,
        h.1,h.2.1,h.2.2,and_self]
  exact aux s s ⟨rfl,rfl,rfl⟩ n

theorem equal_reads (s : State) (n : Nat) :
    bit (Sensor.run n s) = bit (run n s) := by
  rw [← mark_read]
  simp only [bit,(alike s n).read]

theorem last_run (s : State) (n : Nat) :
    Sensor.run (n+1) s = Sensor.step (Sensor.run n s) := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih => exact ih (Sensor.step s)

theorem last_fee (f : Nat → Nat) (s : State) (n : Nat) :
    Sensor.cost f (n+1) s = Sensor.cost f n s + Sensor.fee f (Sensor.run n s) := by
  induction n generalizing s with
  | zero => simp [Sensor.run,Sensor.cost]
  | succ n ih =>
    rw [Sensor.cost,ih,Sensor.cost,Sensor.run,Nat.add_assoc]

theorem last_cross (c : Int) (n : Nat) (s : State) :
    Sensor.crossings c (n+1) s =
      Sensor.crossings c n s ++ crossing c (Sensor.run n s).head (Sensor.step (Sensor.run n s)).head := by
  induction n generalizing s with
  | zero => simp [Sensor.crossings,Sensor.run]
  | succ n ih => rw [Sensor.crossings,ih]; simp only [Sensor.crossings,Sensor.run,List.append_assoc]

theorem last_weight (f : State → Nat) (n : Nat) (s : State) :
    Sensor.weight f (n+1) s = Sensor.weight f n s + f (Sensor.run n s) := by
  induction n generalizing s with
  | zero => simp [Sensor.weight,Sensor.run]
  | succ n ih => rw [Sensor.weight,ih]; simp only [Sensor.weight,Sensor.run,Nat.add_assoc]

theorem update {c : Int} {d : Nat} {u : Shape} {s : Job} (addr : valid s.a s.x s.y)
    (clear : u.contains (pos s) = false) :
    Sensor.step (state u s) = state u (move Codec.update d c s) := by
  have head : (Sensor.step (state u s)).head = (state u (move Codec.update d c s)).head := by
    simp only [Sensor.step,Sensor.nextHead,state_read clear]
    unfold state move pos
    rw [moved]
    rfl
  rw [show Sensor.step (state u s) =
      ⟨(state u (move Codec.update d c s)).head,(Sensor.step (state u s)).tape⟩ from
      congrArg (fun a => State.mk a (Sensor.step (state u s)).tape) head]
  apply congrArg (State.mk _)
  funext p
  let b := lookup s.a s.x s.y
  change (if p = pos s then !(u.contains (pos s) || board s.a (pos s))
    else u.contains p || board s.a p) =
    (u.contains p || board (write s.a s.x s.y (!b)) p)
  rw [get_write addr]
  by_cases hp : p = pos s
  · have he : p = (s.x,s.y) := hp
    rw [if_pos hp,if_pos he,hp,clear,Bool.false_or,Bool.false_or]
    rfl
  · have he : p ≠ (s.x,s.y) := hp
    rw [if_neg hp,if_neg he]

theorem move_size (d : Nat) (c : Int) (s : Job) : (move Codec.update d c s).a.size = s.a.size := size_write ..

theorem lhs_log (d : Nat) (c : Int) (s : Job) (u : Shape) (l : List Head)
    (a : s.lowLog = lhs d l) :
    (move Codec.update d c s).lowLog = lhs d
      (l ++ crossing c (state u s).head (state u (move Codec.update d c s)).head) := by
  have cr : crossing c (state u s).head (state u (move Codec.update d c s)).head =
      if touches c (level (pos s)) (level (pos (move Codec.update d c s))) then
        [(state u (move Codec.update d c s)).head] else [] := by
    simp only [crossing,touches,bne_iff_ne,ne_eq,ite_not]
    rfl
  rw [cr]
  have ticked : (move Codec.update d c s).lowLog =
      if touches c (level (pos s)) (level (pos (move Codec.update d c s))) then
        pack (Sensor.jumpHead d (state u (move Codec.update d c s)).head) :: s.lowLog else s.lowLog := rfl
  rw [ticked,a]
  split <;> simp [lhs]

theorem rhs_log (d : Nat) (c : Int) (s : Job) (u : Shape) (l : List Head)
    (a : s.highLog = rightSignals l) :
    (move Codec.update d c s).highLog = rightSignals
      (l ++ crossing (c+4*d) (state u s).head (state u (move Codec.update d c s)).head) := by
  have cr : crossing (c+4*d) (state u s).head (state u (move Codec.update d c s)).head =
      if touches (c+4*d) (level (pos s)) (level (pos (move Codec.update d c s))) then
        [(state u (move Codec.update d c s)).head] else [] := by
    simp only [crossing,touches,bne_iff_ne,ne_eq,ite_not]
    rfl
  rw [cr]
  have ticked : (move Codec.update d c s).highLog =
      if touches (c+4*d) (level (pos s)) (level (pos (move Codec.update d c s))) then
        pack (state u (move Codec.update d c s)).head :: s.highLog else s.highLog := rfl
  rw [ticked,a]
  split <;> simp [rightSignals]

structure Sheet (d : Nat) (c : Int) (s : State) (n : Nat) (u : Shape) (j : Job) : Prop where
  run : Sensor.run n s = state u j
  left : j.lowLog = lhs d (Sensor.crossings c n s)
  right : j.highLog = rightSignals (Sensor.crossings (c+4*d) n s)
  size : j.a.size = width*width

theorem sheet_zero (d : Nat) (c : Int) (u : Shape) : Sheet d c (seed u) 0 u start :=
  ⟨(state_start u).symm,rfl,rfl,blank_size⟩

theorem Sheet.laid {d c s n u j} (t : Sheet d c s n u j) (fit : fits u) :
    Sheet d c s n [] (lay u j) := by
  refine ⟨t.run.trans (state_lay fit t.size).symm,t.left,t.right,?_⟩
  exact (size_black u j.a).trans t.size

theorem Sheet.next {d c s n u j} (t : Sheet d c s n u j)
    (addr : valid j.a j.x j.y) (clear : u.contains (pos j) = false) :
    Sheet d c s (n+1) u (move Codec.update d c j) := by
  have moved := update (d:=d) (c:=c) addr clear
  refine ⟨?_,?_,?_,(move_size ..).trans t.size⟩
  · rw [last_run,t.run,moved]
  · rw [last_cross,t.run,moved]; exact lhs_log _ _ _ _ _ t.left
  · rw [last_cross,t.run,moved]; exact rhs_log _ _ _ _ _ t.right

end Langton.Exclusion.Radius
