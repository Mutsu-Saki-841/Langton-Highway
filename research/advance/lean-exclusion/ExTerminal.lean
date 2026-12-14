import ExBridge

/-! A four-heading, 22-ray certificate for an entire infinite highway. -/

namespace Langton.Exclusion

def colour (r : Lane) : Nat → Bool
  | 0 => r.2.1
  | 1 => r.2.2
  | _ + 2 => false

def Ready (s : State) : Prop :=
  s.head.dir < 4 ∧ ∀ r ∈ lanes s.head.dir, ∀ n,
    s.tape (plus s.head.pos (rayPos s.head.dir r.1 n)) = colour r n

theorem ray_zero (d : Nat) (p : Site) : rayPos d p 0 = p := by simp [rayPos]

theorem ray_next (d : Nat) (p : Site) (n : Nat) :
    rayPos d p (n+1) = plus (rayPos d p n) (vel d) := by
  simp [rayPos,plus,vel,Int.mul_add,Int.add_assoc]

theorem clear_sound {a : ByteArray} {x y : Int} {d fuel : Nat}
    (h : clearLane a (vx d) (vy d) fuel x y) (n : Nat) :
    board a (rayPos d (x,y) n) = false := by
  induction fuel generalizing x y n with
  | zero => contradiction
  | succ fuel ih =>
    rw [clearLane,Bool.or_eq_true] at h
    rcases h with esc | next
    · have outside : fitting (x + vx d * n) (y + vy d * n) = false := by
        have v : vx d = 2 ∨ vx d = -2 := by unfold vx; split <;> simp
        rcases v with e | e <;> simp [fitting,escaped,e] at esc ⊢ <;> omega
      unfold board rayPos
      simp only [lookup,outside,Bool.false_eq_true,if_false]
    · simp only [Bool.and_eq_true,Bool.not_eq_true'] at next
      cases n with
      | zero => rw [ray_zero]; exact next.1
      | succ n =>
        have a := ih next.2 n
        rw [show rayPos d (x,y) (n+1) = rayPos d (x+vx d,y+vy d) n by
          simp [rayPos,Int.mul_add]; omega]
        exact a

theorem ready_sound {a : ByteArray} {x y : Int} {d : Nat}
    (ok : ready a x y d) (hist : Nat) : Ready (view x y d hist a) := by
  simp only [ready,Bool.and_eq_true,decide_eq_true_eq,List.all_eq_true] at ok
  refine ⟨ok.1,?_⟩
  intro r hr n
  have e := ok.2 r hr
  simp only [laneOk,Bool.and_eq_true,beq_iff_eq] at e
  change board a (plus (x,y) (rayPos d r.1 n)) = colour r n
  match n with
  | 0 => rw [ray_zero]; exact e.1.1
  | 1 => rw [ray_next,ray_zero]; simpa [plus,vel,board,colour,Int.add_assoc] using e.1.2
  | k+2 =>
    rw [show plus (x,y) (rayPos d r.1 (k+2)) =
          rayPos d (x+r.1.1+vx d+vx d,y+r.1.2+vy d+vy d) k by
        rw [ray_next,ray_next]; apply Prod.ext <;> simp [rayPos,plus,vel] <;> omega]
    exact clear_sound e.2 k

namespace Guide

/-- A transparent list-based ant for a single period. No hash operations
    enter the kernel evaluation of the four reference profiles. -/
structure Tile where
  head : Head
  ink : List Site

def value (a : Tile) : State := ⟨a.head,fun q => a.ink.contains q⟩

def update (p : Site) (ink : List Site) :=
  if ink.contains p then ink.filter (· != p) else p :: ink

def advanceTile (a : Tile) : Tile :=
  ⟨nextHead a.head (a.ink.contains a.head.pos),update a.head.pos a.ink⟩

def walk : Nat → Tile → Tile
  | 0, a => a
  | n+1, a => advanceTile (walk n a)

theorem advance_correct (a : Tile) : value (advanceTile a) = step (value a) := by
  apply congrArg (State.mk (nextHead a.head (a.ink.contains a.head.pos)))
  funext p
  by_cases eq : p = a.head.pos
  · subst p
    by_cases h : a.head.pos ∈ a.ink <;> simp [advanceTile,update,flip,value,h]
  · by_cases h : a.head.pos ∈ a.ink <;>
      simp [advanceTile,update,flip,value,eq,h]

theorem walk_spec (n : Nat) (a : Tile) : value (walk n a) = run n (value a) := by
  induction n with
  | zero => rfl
  | succ n ih => rw [walk,advance_correct,ih,Windows.run_last]


def cells (d : Nat) : List Site :=
  (lanes d).flatMap fun r =>
    (if r.2.1 then [r.1] else []) ++ (if r.2.2 then [plus r.1 (vel d)] else [])

def ref (d : Nat) : Tile := ⟨⟨(0,0),d,1⟩, cells d⟩

def sample (d i : Nat) : State := value (walk i (ref d))

def Past (d : Nat) (r : Lane) (p : Site) : Prop :=
  if vx d = 2 then p.1 < r.1.1 + 16 else r.1.1 - 16 < p.1

/-- For each of the 104 departures, a hint of the form 8 × lane + offset.
    Both the selected lane and the claimed position are checked. -/
def index : Nat → List Nat
  | 0 => [72,16,64,56,8,128,136,56,8,16,64,80,88,144,152,168,88,144,64,80,72,16,64,80,88,144,
          152,81,89,160,152,81,73,17,136,56,73,17,65,81,73,17,136,49,9,129,137,57,9,129,1,49,
          9,129,137,50,10,18,137,50,41,33,2,50,41,129,137,50,41,33,112,96,25,33,112,120,24,32,
          1,49,40,128,136,49,40,32,1,120,24,104,112,120,24,32,1,49,40,128,0,48,8,16,64,56]
  | 1 => [32,8,72,80,16,96,112,80,16,8,72,64,88,144,160,152,88,144,72,64,32,8,72,64,88,144,
          160,65,89,168,160,65,33,9,112,80,33,9,73,65,33,9,112,25,17,97,113,81,17,97,1,25,
          17,97,113,26,18,10,113,26,41,49,2,26,41,97,113,26,41,49,128,136,57,49,128,120,56,48,
          1,25,40,96,112,25,40,48,1,120,56,104,128,120,56,48,1,25,40,96,0,24,16,8,72,80]
  | 2 => [40,8,48,56,16,136,128,56,16,8,48,32,24,120,112,96,24,120,48,32,40,8,48,32,24,120,
          112,33,25,104,112,33,41,9,128,56,41,9,49,33,41,9,128,65,17,137,129,57,17,137,1,65,
          17,137,129,66,18,10,129,66,73,81,2,66,73,137,129,66,73,81,152,168,89,81,152,144,88,80,
          1,65,72,136,128,65,72,80,1,144,88,160,152,144,88,80,1,65,72,136,0,64,16,8,48,56]
  | 3 => [80,16,40,32,8,168,152,32,8,16,40,48,24,120,104,112,24,120,40,48,80,16,40,48,24,120,
          104,49,25,96,104,49,81,17,152,32,81,17,41,49,81,17,152,89,9,169,153,33,9,169,1,89,
          9,169,153,90,10,18,153,90,73,65,2,90,73,169,153,90,73,65,136,128,57,65,136,144,56,64,
          1,89,72,168,152,89,72,64,1,144,56,160,136,144,56,64,1,89,72,168,0,88,8,16,40,32]
  | _ => []

def located (d i : Nat) (p : Site) : Bool :=
  let t := (index d)[i]?.getD 0
  match (lanes d)[t/8]? with
  | none => false
  | some r => p == rayPos d r.1 (t%8)

theorem located_sound {d i : Nat} {p : Site} (h : located d i p) :
    ∃ r ∈ lanes d, ∃ k : Fin 8, p = rayPos d r.1 k.val := by
  let t := (index d)[i]?.getD 0
  unfold located at h
  dsimp only at h
  split at h
  · contradiction
  · rename_i r hr
    exact ⟨r,List.mem_of_getElem? hr,⟨t%8,Nat.mod_lt _ (by decide)⟩,beq_iff_eq.mp h⟩

def Verified (d : Nat) : Prop :=
  (∀ i : Fin 104, bit (sample d i.val) = letter i.val ∧
    located d i.val (sample d i.val).head.pos) ∧
  (sample d 104).head.pos = vel d ∧ (sample d 104).head.dir = d ∧
  (∀ r ∈ lanes d, ∀ k : Fin 8,
    (sample d 0).tape (rayPos d r.1 k.val) = colour r k.val ∧
    (sample d 104).tape (rayPos d r.1 (k.val+1)) = colour r k.val) ∧
  (∀ r ∈ lanes d, ∀ p ∈ (ref d).ink, Past d r p) ∧
  (∀ r ∈ lanes d, ∀ p ∈ (walk 104 (ref d)).ink, Past d r p)

set_option maxHeartbeats 6000000 in
private theorem checked0 : Verified 0 := by
  unfold Verified Past
  decide +kernel

set_option maxHeartbeats 6000000 in
private theorem checked1 : Verified 1 := by
  unfold Verified Past
  decide +kernel

set_option maxHeartbeats 6000000 in
private theorem checked2 : Verified 2 := by
  unfold Verified Past
  decide +kernel

set_option maxHeartbeats 6000000 in
private theorem checked3 : Verified 3 := by
  unfold Verified Past
  decide +kernel

theorem verified (d : Nat) (hd : d < 4) : Verified d := by
  have branches : d = 0 ∨ d = 1 ∨ d = 2 ∨ d = 3 := by omega
  rcases branches with rfl | rfl | rfl | rfl
  · exact checked0
  · exact checked1
  · exact checked2
  · exact checked3

theorem miss {d : Nat} {r : Lane} {a : Tile}
    (h : ∀ p ∈ a.ink, Past d r p) (n : Nat) (hn : 8 ≤ n) :
    (value a).tape (rayPos d r.1 n) = false := by
  apply Bool.eq_false_iff.mpr
  intro hm
  have m : rayPos d r.1 n ∈ a.ink := by
    rw [← List.contains_iff_mem]
    exact hm
  have z := h _ m
  simp only [Past,rayPos,vx] at z
  cases e : (d == 1 || d == 2) <;> simp [e] at z <;> omega

theorem colours {d : Nat} (h : Verified d) (r : Lane) (hr : r ∈ lanes d) (n : Nat) :
    (sample d 0).tape (rayPos d r.1 n) = colour r n ∧
    (sample d 104).tape (rayPos d r.1 (n+1)) = colour r n := by
  by_cases hn : n < 8
  · exact h.2.2.2.1 r hr ⟨n,hn⟩
  have e : colour r n = false := by
    match n with
    | 0 | 1 => omega
    | n+2 => rfl
  rw [e]
  exact ⟨miss (h.2.2.2.2.1 r hr) n (by omega),
    miss (h.2.2.2.2.2 r hr) (n+1) (by omega)⟩

def Aligned (d : Nat) (z : Site) (s t : State) : Prop :=
  s.head.pos = plus z t.head.pos ∧ s.head.dir = t.head.dir ∧
  ∀ r ∈ lanes d, ∀ n, s.tape (plus z (rayPos d r.1 n)) = t.tape (rayPos d r.1 n)

theorem plus_inj (z p q : Site) : plus z p = plus z q ↔ p = q := by
  cases p; cases q
  simp [plus]

theorem plus_move (z p : Site) (d : Nat) :
    advance (plus z p) d = plus z (advance p d) := by
  unfold advance
  split <;> apply Prod.ext <;> simp [plus] <;> omega

theorem compare {s : State} {d i : Nat} {z : Site} (h : Verified d)
    (a : Aligned d z s (sample d i)) (hi : i < 104) :
    bit s = letter i ∧ Aligned d z (step s) (sample d (i+1)) := by
  obtain ⟨c,ok⟩ := h.1 ⟨i,hi⟩
  obtain ⟨r,hr,k,hk⟩ := located_sound ok
  have b : black s = black (sample d i) := by
    rw [black,black,a.1,show (sample d i).head.pos = rayPos d r.1 k.val from hk]
    exact a.2.2 _ hr _
  have eq : sample d (i+1) = step (sample d i) := by
    rw [sample,sample,walk_spec,walk_spec,Windows.run_last]
  refine ⟨?_,?_⟩
  · exact (show bit s = bit (sample d i) by simp only [bit,b]).trans c
  rw [eq]
  refine ⟨?_,?_,?_⟩
  · simp only [step,nextHead,b,a.1,a.2.1,plus_move]
  · simp only [step,nextHead,b,a.2.1]
  · intro q hq n
    have same : s.tape s.head.pos = (sample d i).tape (sample d i).head.pos := b
    simp only [step,flip,same,a.2.2 _ hq n]
    simp only [a.1,plus_inj]

theorem follow {s : State} (hs : Ready s) (i : Nat) (hi : i ≤ 104) :
    Aligned s.head.dir s.head.pos (run i s) (sample s.head.dir i) := by
  induction i with
  | zero =>
    refine ⟨?_,rfl,?_⟩
    · change s.head.pos = plus s.head.pos (0,0)
      simp [plus]
    · intro r hr n
      exact (hs.2 _ hr n).trans (colours (verified _ hs.1) _ hr n).1.symm
  | succ i ih =>
    rw [Windows.run_last]
    exact (compare (verified _ hs.1) (ih (by omega)) hi).2

theorem again {s : State} (hs : Ready s) : Ready (run 104 s) := by
  have h := verified _ hs.1
  have a := follow hs 104 (by decide)
  have x := a.1.trans (congrArg (plus s.head.pos) h.2.1)
  have d := a.2.1.trans h.2.2.1
  unfold Ready
  rw [d,x]
  refine ⟨hs.1,?_⟩
  intro r hr n
  have eq : plus (plus s.head.pos (vel s.head.dir)) (rayPos s.head.dir r.1 n) =
      plus s.head.pos (rayPos s.head.dir r.1 (n+1)) := by
    rw [ray_next]
    apply Prod.ext <;> simp only [plus] <;> omega
  rw [eq,a.2.2 _ hr]
  exact (colours h _ hr n).2

theorem forever {s : State} (hs : Ready s) (n : Nat) : bit (run n s) = letter n := by
  induction n using Nat.strongRecOn generalizing s with
  | ind n ih =>
    by_cases h : n < 104
    · exact (compare (verified _ hs.1) (follow hs n (by omega)) h).1
    rw [show n = 104+(n-104) by omega,Windows.run_split,
      ih (n-104) (by omega) (again hs),Nat.add_comm 104,letter_period]

end Guide

end Langton.Exclusion
