import ExNear
import ExRayKernel

/-! Each accepted scan is a certificate in the abstract marked dynamics.
    The shared prefix is replayed with arbitrary extra ink at height ≥ 256. -/

namespace Langton.Exclusion

def pack (h : Head) : Signal := (h.pos.1,h.pos.2,h.dir,h.hist)
def unpack (m : Signal) : Head := ⟨(m.1,m.2.1),m.2.2.1,m.2.2.2⟩
def leftSignals (l : List Head) := (l.map pushHead).reverse.map pack
def rightSignals (l : List Head) := l.reverse.map pack

theorem signals_sync {l r : List Head} (eq : leftSignals l = rightSignals r) :
    r = l.map pushHead := by
  have e := congrArg (List.map unpack) eq
  unfold leftSignals rightSignals at e
  have z : unpack ∘ pack = id := rfl
  rw [List.map_map,List.map_map,z,List.map_id,List.map_id] at e
  exact List.reverse_inj.mp e.symm

def pos (s : Job) : Site := (s.x,s.y)
def state (u : Shape) (s : Job) : State :=
  ⟨⟨pos s,s.dir,s.hist⟩,fun p => u.contains p || board s.a p⟩

theorem state_nil (s : Job) : state [] s = view s.x s.y s.dir s.hist s.a := by
  simp [state,view,pos]

theorem state_lay {u : Shape} (h : fits u) {s : Job} (sz : s.a.size = width*width) :
    state [] (lay u s) = state u s := by
  rw [state_nil]
  apply congrArg (State.mk _)
  funext p
  exact board_add sz h p

theorem state_start (u : Shape) : state u start = seed u := by
  unfold state start seed
  simp only [blank_view,Bool.or_false]
  rfl

theorem state_read {u : Shape} {s : Job} (h : u.contains (pos s) = false) :
    black (state u s) = lookup s.a s.x s.y := by
  show (u.contains (pos s) || board s.a (pos s)) = _
  rw [h,Bool.false_or]
  rfl

theorem state_move {c : Int} {u : Shape} {s : Job} (h : permitted c s)
    (clear : u.contains (pos s) = false) :
    Mark.step (state u s) = state u (tick c s) := by
  obtain ⟨addr,_⟩ := Bool.and_eq_true _ _ |>.mp h
  change valid s.a s.x s.y = true at addr
  have head : (Mark.step (state u s)).head = (state u (tick c s)).head := by
    simp only [Mark.step,Mark.nextHead,state_read clear]
    unfold state tick pos
    rw [moved]
    rfl
  rw [show Mark.step (state u s) =
      ⟨(state u (tick c s)).head,(Mark.step (state u s)).tape⟩ from
      congrArg (fun a => State.mk a (Mark.step (state u s)).tape) head]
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

theorem tick_size (c : Int) (s : Job) : (tick c s).a.size = s.a.size := size_write ..

theorem zero_fee {c : Int} {u : Shape} {s : Job} (h : permitted c s)
    (clear : u.contains (pos s) = false) :
    (if low (c+4) (state u s).head && !(low c (state u s).head) then
      Mark.fee pay21 (state u s) else 0) = 0 := by
  split
  · rename_i inside
    have r : level (pos s) < c+4 ∧ c ≤ level (pos s) := by
      simp only [low,Bool.and_eq_true,Bool.not_eq_true',decide_eq_true_eq,decide_eq_false_iff_not,
        Int.not_lt] at inside
      exact inside
    simp only [permitted,Bool.and_eq_true,Bool.or_eq_true,decide_eq_true_eq] at h
    have q : table21.contains (2 * s.hist + if lookup s.a s.x s.y then 1 else 0) = true :=
      h.2.resolve_left (by unfold pos level at r; omega)
    simp only [Mark.fee,bit,state_read clear]
    exact if_pos q
  · rfl

theorem mark_cross_last (c : Int) (n : Nat) (s : State) :
    Mark.crossings c (n+1) s =
      Mark.crossings c n s ++ crossing c (Mark.run n s).head (Mark.step (Mark.run n s)).head := by
  induction n generalizing s with
  | zero => simp [Mark.crossings,Mark.run]
  | succ n ih => rw [Mark.crossings,ih]; simp only [Mark.crossings,Mark.run,List.append_assoc]

theorem mark_weight_last (f : State → Nat) (n : Nat) (s : State) :
    Mark.weight f (n+1) s = Mark.weight f n s + f (Mark.run n s) := by
  induction n generalizing s with
  | zero => simp [Mark.weight,Mark.run]
  | succ n ih => rw [Mark.weight,ih]; simp only [Mark.weight,Mark.run,Nat.add_assoc]

theorem mark_run_last (s : State) (n : Nat) : Mark.run (n+1) s = Mark.step (Mark.run n s) :=
  mark_add n 1 s

theorem left_log (c : Int) (s : Job) (u : Shape) (l : List Head)
    (a : s.lowLog = leftSignals l) :
    (tick c s).lowLog = leftSignals
      (l ++ crossing c (state u s).head (state u (tick c s)).head) := by
  have cr : crossing c (state u s).head (state u (tick c s)).head =
      if touches c (level (pos s)) (level (pos (tick c s))) then
        [(state u (tick c s)).head] else [] := by
    simp only [crossing,touches,bne_iff_ne,ne_eq,ite_not]
    rfl
  rw [cr]
  have ticked : (tick c s).lowLog =
      if touches c (level (pos s)) (level (pos (tick c s))) then
        pack (pushHead (state u (tick c s)).head) :: s.lowLog else s.lowLog := rfl
  rw [ticked,a]
  split <;> simp [leftSignals]

theorem right_log (c : Int) (s : Job) (u : Shape) (l : List Head)
    (a : s.highLog = rightSignals l) :
    (tick c s).highLog = rightSignals
      (l ++ crossing (c+4) (state u s).head (state u (tick c s)).head) := by
  have cr : crossing (c+4) (state u s).head (state u (tick c s)).head =
      if touches (c+4) (level (pos s)) (level (pos (tick c s))) then
        [(state u (tick c s)).head] else [] := by
    simp only [crossing,touches,bne_iff_ne,ne_eq,ite_not]
    rfl
  rw [cr]
  have ticked : (tick c s).highLog =
      if touches (c+4) (level (pos s)) (level (pos (tick c s))) then
        pack (state u (tick c s)).head :: s.highLog else s.highLog := rfl
  rw [ticked,a]
  split <;> simp [rightSignals]

structure Trace (c : Int) (base : State) (n : Nat) (u : Shape) (s : Job) : Prop where
  run : Mark.run n base = state u s
  left : s.lowLog = leftSignals (Mark.crossings c n base)
  right : s.highLog = rightSignals (Mark.crossings (c+4) n base)
  free : Mark.stripCost pay21 c n base = 0
  size : s.a.size = width*width

theorem trace_zero (c : Int) (u : Shape) : Trace c (seed u) 0 u start :=
  ⟨(state_start u).symm,rfl,rfl,rfl,blank_size⟩

theorem Trace.laid {c base n u s} (t : Trace c base n u s) (fit : fits u) :
    Trace c base n [] (lay u s) := by
  refine ⟨t.run.trans (state_lay fit t.size).symm,t.left,t.right,t.free,?_⟩
  exact (size_black u s.a).trans t.size

theorem Trace.next {c base n u s} (t : Trace c base n u s)
    (h : permitted c s) (clear : u.contains (pos s) = false) :
    Trace c base (n+1) u (tick c s) := by
  have moved := state_move h clear
  refine ⟨?_,?_,?_,?_,(tick_size ..).trans t.size⟩
  · rw [mark_run_last,t.run,moved]
  · rw [mark_cross_last,t.run,moved]; exact left_log _ _ _ _ t.left
  · rw [mark_cross_last,t.run,moved]; exact right_log _ _ _ _ t.right
  · unfold Mark.stripCost
    rw [mark_weight_last,t.run,zero_fee h clear,Nat.add_zero]
    exact t.free

theorem prepare_trace {u : Shape} (deepEnough : deep 256 u) {s t : Job} {n k : Nat}
    (progress : Trace 22 (seed u) n u s) (result : pre k s = some t) :
    Trace 22 (seed u) (n+k) u t := by
  induction k generalizing s n with
  | zero => rw [pre,Option.some.injEq] at result; subst s; exact progress
  | succ k ih =>
    rw [pre] at result
    split at result
    · rename_i h
      obtain ⟨low,ok⟩ := Bool.and_eq_true _ _ |>.mp h
      have clear : u.contains (pos s) = false := by
        apply Bool.eq_false_iff.mpr
        intro used
        have h₁ := of_decide_eq_true low
        have h₂ := of_decide_eq_true
          (List.all_eq_true.mp deepEnough _ (List.contains_iff_mem.mp used))
        exact Int.not_le_of_gt h₁ h₂
      rw [show n+k.succ = n+1+k by omega]
      exact ih (progress.next ok clear) result
    · contradiction

end Langton.Exclusion
