import NinePotentialSum

/-! Transport the 3 by 3 potential to global lattice coordinates.
A quarter turn interchanges the two score tables.  The conserved parity
below accounts for both the heading and the position of the moving ant. -/
namespace Langton.Nine.Global
open Entry Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 5000000

def parity (f : Frame) := (f.offset.1 + f.offset.2 + (f.heading:Int))%2

theorem parity_step (s : State) : parity (Frame.current (step s)) = parity (Frame.current s) := by
  let d := turn s.head.dir (black s)
  have hd : d < 4 := Nat.mod_lt _ (by decide)
  have odd : (d:Int)%2 ≠ (s.head.dir:Int)%2 := by
    simp only [d,turn]
    split <;> omega
  change ((advance s.head.pos d).1 + (advance s.head.pos d).2 + (d:Int))%2 =
    (s.head.pos.1 + s.head.pos.2 + (s.head.dir:Int))%2
  have : d=0 ∨ d=1 ∨ d=2 ∨ d=3 := by omega
  rcases this with h|h|h|h <;> rw [h] <;> simp only [advance] <;> omega

theorem parity_run (s : State) (n : Nat) :
    parity (Frame.current (run n s)) = parity (Frame.current s) := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih => exact (ih (step s)).trans (parity_step s)

def corner (f : Frame) (p : Point) : Point :=
  let z := f.place (p.1+1,p.2+1)
  (z.1-1,z.2-1)

theorem corner_inj (f : Frame) (p q : Point) (h : corner f p = corner f q) : p = q := by
  have e : f.place (p.1+1,p.2+1) = f.place (q.1+1,q.2+1) := by
    apply Prod.ext
    · have := congrArg Prod.fst h; simp only [corner] at this; omega
    · have := congrArg Prod.snd h; simp only [corner] at this; omega
  have u := f.inj _ _ e
  simp only [Prod.mk.injEq] at u
  apply Prod.ext <;> omega

theorem corner_surj (f : Frame) (a : Point) : ∃ p, corner f p = a := by
  let x := a.1 - f.offset.1
  let y := a.2 - f.offset.2
  rcases Frame.cases4 f.heading with h|h|h|h
  · refine ⟨(x,y),?_⟩
    apply Prod.ext <;> simp [corner,Frame.place,h,add,x,y] <;> omega
  · refine ⟨(-y-2,x),?_⟩
    apply Prod.ext <;> simp [corner,Frame.place,h,add,x,y] <;> omega
  · refine ⟨(-x-2,-y-2),?_⟩
    apply Prod.ext <;> simp [corner,Frame.place,h,add,x,y] <;> omega
  · refine ⟨(y,-x-2),?_⟩
    apply Prod.ext <;> simp [corner,Frame.place,h,add,x,y] <;> omega

def view (f : Frame) (B : Tape) : Tape := fun z => B (f.place z)

def twist (f : Frame) (x : Face) : Face :=
  match f.heading%4 with
  | 0 => x
  | 1 => rot x
  | 2 => rot (rot x)
  | _ => rot (rot (rot x))

theorem twist_inj (f : Frame) (a b : Face) : twist f a = twist f b ↔ a = b := by
  refine ⟨fun eq => ?_,congrArg _⟩
  rcases Frame.cases4 f.heading with h|h|h|h <;> simp only [twist,h] at eq
  · exact eq
  · exact congrArg (fun z => rot (rot (rot z))) eq
  · exact congrArg (fun z => rot (rot z)) eq
  · exact congrArg rot eq

theorem frame_sample (f : Frame) (p : Point) (B : Tape) :
    sample B (corner f p) = twist f (sample (view f B) p) := by
  rcases Frame.cases4 f.heading with h|h|h|h <;>
    simp only [twist,h,rot,sample,view,corner,Frame.place,add] <;>
    congr 1 <;> apply congrArg B <;> apply Prod.ext <;> omega

def worldValue (k : Int) (p : Point) (a : Face) : Int :=
  Int.ofNat (if (p.1+p.2+k)%2 = 0 then rawValue a else rawValue (rot a))

theorem frame_value (f : Frame) (p : Point) (x : Face) :
    worldValue (parity f) (corner f p) (twist f x) = value p x := by
  rcases Frame.cases4 f.heading with h|h|h|h <;>
    simp only [worldValue,parity,corner,Frame.place,h,twist,add,value] <;>
    split <;> split <;> first | simp only [rawValue_half] | skip
  all_goals first | rfl | omega

def world (k : Int) (U V W : Tape) (p : Point) : Int :=
  worldValue k p (if sample V p = sample W p then sample V p else sample U p)

theorem local_world (f : Frame) (p : Point) (U V W : Tape) :
    world (parity f) U V W (corner f p) = patch (view f U) (view f V) (view f W) p := by
  simp only [world,patch,frame_sample,twist_inj]
  split <;> apply frame_value

end Langton.Nine.Global
