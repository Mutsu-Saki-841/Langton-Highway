import Transfer
import Splice

/-!
One diagonal period moves the height coordinate by four. This file proves
equivariance and shows how the retained left-hand record determines all
crossings of an inner cut.
-/

namespace Langton.Seam

theorem pull_push (p : Point) : pullPoint (pushPoint p) = p := by
  simp [pullPoint, pushPoint]

theorem push_pull (p : Point) : pushPoint (pullPoint p) = p := by
  simp [pullPoint, pushPoint]

theorem low_push (c : Int) (a : Head) :
    low (c+4) (pushHead a) = low c a := by
  have iff : height (pushHead a).pos < c+4 ↔ height a.pos < c := by
    simp only [height, pushHead, pushPoint]
    omega
  simp [low, iff]

theorem low_mono {c : Int} {a : Head} (h : low c a = true) :
    low (c+4) a = true := by
  simp [low] at *
  omega

private theorem advance_push (p : Point) (d : Nat) :
    advance (pushPoint p) d = pushPoint (advance p d) := by
  match d with
  | 0 | 1 | 2 | _ + 3 =>
    simp [advance, pushPoint] <;> omega

private theorem push_next (a : Head) (b : Bool) :
    nextHead (pushHead a) b = pushHead (nextHead a b) := by
  simp only [nextHead, pushHead, advance_push]

theorem black_shift (s : State) : black (shift s) = black s := by
  simp [black, shift, pushHead, pull_push]

theorem step_shift (s : State) : step (shift s) = shift (step s) := by
  simp only [step, black_shift]
  simp only [shift, push_next]
  congr 1
  funext p
  have iff : p = pushPoint s.head.pos ↔ pullPoint p = s.head.pos := by
    constructor
    · rintro rfl
      exact pull_push _
    · intro h
      rw [← h, push_pull]
  simp only [flip, iff, pushHead, pull_push]

theorem run_shift (n : Nat) (s : State) : run n (shift s) = shift (run n s) := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih => rw [run, run, step_shift, ih]

def pushEvent (e : Event) : Event := (pushHead e.1, e.2)

theorem event_shift (s : State) : event (shift s) = pushEvent (event s) := by
  simp only [event, black_shift]
  rfl

theorem cross_shift (c : Int) (n : Nat) (s : State) :
    crossings (c+4) n (shift s) = (crossings c n s).map pushHead := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    rw [crossings, crossings, step_shift, ih, List.map_append]
    have sh (t : State) : (shift t).head = pushHead t.head := rfl
    simp only [crossing, sh, low_push]
    split <;> rfl

private theorem lower_advance (p : Point) (d : Nat) :
    height p ≤ height (advance p d) + 1 := by
  unfold advance
  split <;> simp only [height] <;> omega

private theorem beyond {c : Int} {s : State} (h : low (c+4) s.head = false) :
    crossing c s.head (step s).head = [] := by
  have bound : height s.head.pos ≤ height (step s).head.pos + 1 :=
    lower_advance _ (turn s.head.dir (black s))
  simp [low] at h
  have a : ¬height s.head.pos < c := by omega
  have b : ¬height (step s).head.pos < c := by omega
  simp [crossing, low, a, b]

private def letterAt (c : Int) (e : Event) : List Head :=
  crossing c e.1 (nextHead e.1 e.2)

theorem inner_crossings (c : Int) (n : Nat) (s : State) :
    crossings c n s = (visits (c+4) true n s).flatMap (letterAt c) := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    rw [crossings, ih, visits]
    cases h : low (c+4) s.head with
    | false => simp [beyond h]
    | true =>
      simp only [if_true, List.flatMap_cons]
      rfl

theorem inner_visits (c : Int) (n : Nat) (s : State) :
    visits c true n s =
      (visits (c+4) true n s).filter (fun e => low c e.1) := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    rw [visits, visits, ih]
    by_cases h : low c s.head = true
    · simp [h, low_mono h, event]
    · cases h' : low (c+4) s.head <;> simp [h, event]

theorem join_initial {c : Int} {s : State}
    (empty : ∀ p, height p < c + 4 → s.tape p = false) (k : Nat) :
    glue (c+4) true s (shift (shiftSeed k s)) = shiftSeed (k+1) s := by
  simp only [glue, shift, shiftSeed, pullPoint]
  congr 1
  funext p
  have ex : p.1 + 2 + 2 * (k : Int) = p.1 + 2 * ((k+1 : Nat) : Int) := by omega
  have ey : p.2 + 2 + 2 * (k : Int) = p.2 + 2 * ((k+1 : Nat) : Int) := by omega
  rw [ex, ey]
  split
  · rename_i h
    have hh : height p < c+4 := of_decide_eq_true h
    rw [empty p hh]
    apply Eq.symm
    apply empty
    simp only [height] at *
    omega
  · rfl

theorem zero_seed (s : State) : shiftSeed 0 s = s := by
  simp [shiftSeed]

end Langton.Seam
