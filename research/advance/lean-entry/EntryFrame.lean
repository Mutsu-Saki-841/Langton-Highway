import EntryBasic

/-! Rigid frames for changes of coordinates. Directions are clockwise from
north. The history register is not involved in the physical updates. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000

structure Frame where
  offset : Point
  heading : Nat

namespace Frame

def place (f : Frame) (q : Point) : Point :=
  add f.offset <| match f.heading%4 with
    | 0 => q
    | 1 => (q.2,-q.1)
    | 2 => (-q.1,-q.2)
    | _ => (-q.2,q.1)

def move (f : Frame) (p : Point) : Frame := ⟨f.place p, f.heading⟩

def current (s : State) : Frame := ⟨s.head.pos, s.head.dir⟩

theorem cases4 (d : Nat) : d%4 = 0 ∨ d%4 = 1 ∨ d%4 = 2 ∨ d%4 = 3 := by omega

theorem zero (f : Frame) : f.place (0,0) = f.offset := by
  rcases cases4 f.heading with h|h|h|h <;> simp [place,h,add]

theorem inj (f : Frame) (p q : Point) (e : f.place p = f.place q) : p = q := by
  rcases p with ⟨a,b⟩; rcases q with ⟨x,y⟩
  rcases cases4 f.heading with h|h|h|h <;> simp [place,h,add_cancel] at e ⊢ <;> constructor <;> omega

theorem shift (f : Frame) (p q : Point) :
    (f.move p).place q = f.place (add p q) := by
  rcases cases4 f.heading with h|h|h|h <;>
    apply Prod.ext <;> simp [move,place,h,add] <;> omega

theorem stride (f : Frame) (q : Point) (d : Nat) (hd : d < 4) :
    advance (f.place q) ((d+f.heading)%4) = f.place (advance q d) := by
  have dm : d%4 = d := Nat.mod_eq_of_lt hd
  rw [Nat.add_mod,dm]
  have : d = 0 ∨ d = 1 ∨ d = 2 ∨ d = 3 := by omega
  rcases this with rfl|rfl|rfl|rfl <;> rcases cases4 f.heading with h|h|h|h <;>
    apply Prod.ext <;> simp [place,h,advance,add] <;> omega

end Frame

structure Pose (f : Frame) (s : State) (q : Point) (d : Nat) : Prop where
  small : d < 4
  pos : s.head.pos = f.place q
  heading : s.head.dir % 4 = (d+f.heading)%4

theorem startPose (s : State) : Pose (Frame.current s) s (0,0) 0 :=
  ⟨by decide, (Frame.zero (Frame.current s)).symm, by simp [Frame.current]⟩

def nextPos (q : Point) (d : Nat) (b : Bool) : Point := advance q (turn d b)

def prevPos (q : Point) (d : Nat) : Point := advance q ((d+2)%4)

def unturn (d : Nat) (b : Bool) : Nat := (d + if b then 1 else 3) % 4

theorem nextPose {f : Frame} {s : State} {q : Point} {d : Nat}
    (h : Pose f s q d) :
    Pose f (step s) (nextPos q d (black s)) (turn d (black s)) := by
  have low : turn d (black s) < 4 := Nat.mod_lt _ (by decide)
  have v : turn s.head.dir (black s) = (turn d (black s)+f.heading)%4 := by
    have a := h.heading
    unfold turn
    split <;> omega
  refine ⟨low,?_,?_⟩
  · change advance s.head.pos (turn s.head.dir (black s)) = _
    rw [v,h.pos,f.stride _ _ low]
    rfl
  · change turn s.head.dir (black s)%4 = _
    rw [v,Nat.mod_mod]

theorem undoAdvance (p : Point) (d : Nat) (hd : d < 4) :
    advance (advance p d) ((d+2)%4) = p := by
  have : d = 0 ∨ d = 1 ∨ d = 2 ∨ d = 3 := by omega
  rcases this with rfl|rfl|rfl|rfl <;> apply Prod.ext <;> simp [advance] <;> omega

theorem prevPose {f : Frame} {s : State} {q : Point} {d : Nat}
    (h : Pose f (step s) q d) : Pose f s (prevPos q d) (unturn d (black s)) := by
  have small : turn s.head.dir (black s) < 4 := Nat.mod_lt _ (by decide)
  have old : turn s.head.dir (black s)%4 = (d+f.heading)%4 := h.heading
  refine ⟨Nat.mod_lt _ (by decide),?_,?_⟩
  · rw [prevPos,← f.stride _ _ (Nat.mod_lt _ (by decide)),← h.pos]
    change _ = advance (advance s.head.pos (turn s.head.dir (black s))) _
    rw [show ((d+2)%4+f.heading)%4 = (turn s.head.dir (black s)+2)%4 by omega,
        undoAdvance _ _ small]
  · unfold turn at old
    unfold unturn
    cases b : black s <;> rw [b] at old <;> simp only [Bool.false_eq_true,↓reduceIte] at old ⊢ <;> omega

theorem frameReads (f : Frame) (s t : State)
    (p : Pose f t s.head.pos s.head.dir)
    (a : ∀ q, t.tape (f.place q) = s.tape q) : reads s = reads t := by
  funext i
  induction i generalizing s t with
  | zero => change bit s = bit t; simp [bit,black,p.pos,a]
  | succ i ih =>
    have b : black t = black s := by rw [black,p.pos,a]; rfl
    rw [read_next,read_next]
    apply ih
    · have n := nextPose p
      rw [b] at n
      exact n
    · intro q
      have inj : f.place q = f.place s.head.pos ↔ q = s.head.pos :=
        ⟨f.inj _ _,congrArg f.place⟩
      simp [step,flip,p.pos,inj,a]

abbrev Table := List (Point × Bool)

def probe (q : Point) : Table → Option Bool
  | [] => none
  | (p,b)::ps => if q = p then some b else probe q ps

def trace (z : Point) (d : Nat) : Word → Table
  | [] => []
  | b::w => (z,b) :: trace (nextPos z d b) (turn d b) w

def ending (z : Point) (d : Nat) : Word → Point × Nat
  | [] => (z,d)
  | b::w => ending (nextPos z d b) (turn d b) w

def history (w : Word) := trace (0,0) 0 w

def Fits (f : Frame) (s : State) (p : Table) : Prop :=
  ∀ q b, probe q p = some b → s.tape (f.place q) = b

theorem inspect (w : Word) (s : State) (f : Frame) (z : Point) (d : Nat)
    (atPose : Pose f s z d) (h : Block s w) :
    Fits f s (trace z d w) ∧
    Pose f (run w.length s) (ending z d w).1 (ending z d w).2 ∧
    ∀ q, probe q (trace z d w) = none →
      (run w.length s).tape (f.place q) = s.tape (f.place q) := by
  induction w generalizing s z d with
  | nil => exact ⟨by simp [Fits,trace,probe],atPose,fun _ _ => rfl⟩
  | cons b w ih =>
    obtain ⟨rfl,tail⟩ := (blockCons _ _ _).mp h
    obtain ⟨fit,last,untouched⟩ := ih _ _ _ (nextPose atPose) tail
    have fixed (q : Point) (ne : q ≠ z) : (step s).tape (f.place q) = s.tape (f.place q) := by
      have n : f.place q ≠ f.place z := fun e => ne (f.inj _ _ e)
      simp [step,flip,atPose.pos,n]
    refine ⟨?_,last,?_⟩
    · intro q c e
      simp only [trace,probe] at e
      split at e
      next hz =>
        subst q
        rw [← atPose.pos,← Option.some.inj e]
        rfl
      next hz => exact (fixed q hz).symm.trans (fit _ _ e)
    · intro q e
      simp only [trace,probe] at e
      split at e
      · contradiction
      next hz => exact (untouched _ e).trans (fixed q hz)

theorem historyFits {s : State} {w : Word} (h : Block s w) :
    Fits (Frame.current s) s (history w) := (inspect _ s _ _ _ (startPose s) h).1

end Langton.Entry
