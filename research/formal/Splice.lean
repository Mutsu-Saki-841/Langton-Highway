import Ant

/-!
An asynchronous proof of the crossing-sequence lemma.

Each of the two walks supplies the steps that start on its assigned side.
The other steps are silently consumed. In the recursive invariant the
inactive walk may already have reached its next transfer, in which case its
present head is prepended to the pending word. No return-time bound, no
restriction on the number of reversals, and no assumption about chronologic
interleaving of visits on the two sides are needed.
-/

namespace Langton.Seam

abbrev Event := Head × Bool

def event (s : State) : Event := (s.head, black s)

/-- List of reads in one half-plane, with their marked departure heads. -/
def visits (c : Int) (z : Bool) : Nat → State → List Event
  | 0, _ => []
  | n + 1, s =>
    if low c s.head = z then event s :: visits c z n (step s)
    else visits c z n (step s)

/-- The output head belongs to the currently active trajectory. -/
def glue (c : Int) (z : Bool) (s t : State) : State :=
  ⟨s.head, fun p => if decide (height p < c) = z then s.tape p else t.tape p⟩

private def finish (c : Int) (z : Bool) (s t : State) : State :=
  if z then glue c true s t else glue c true t s

private def pending (c : Int) (z : Bool) (a : Head) (tail : List Head) : List Head :=
  if low c a = z then tail else a :: tail

private theorem cross_succ {c : Int} {z : Bool} {s : State}
    (h : low c s.head = z) (n : Nat) :
    crossings c (n+1) s =
      pending c z (step s).head (crossings c n (step s)) := by
  simp only [crossings, crossing, h, pending]
  by_cases e : low c (step s).head = z
  · simp [e]
  · simp [e, Ne.symm e]

private theorem read_from {c : Int} {z : Bool} {s : State}
    (h : low c s.head = z) (t : State) : black (glue c z s t) = black s := by
  simp only [low] at h
  simp [black, glue, h]

private theorem active_step {c : Int} {z : Bool} {s : State}
    (h : low c s.head = z) (t : State) :
    step (glue c z s t) = glue c z (step s) t := by
  simp only [step, read_from h]
  simp only [glue]
  congr 1
  funext p
  simp only [low] at h
  by_cases ep : p = s.head.pos
  · subst p
    simp [flip, h]
  · simp [flip, ep]

private theorem silent_step {c : Int} {z : Bool} {t : State}
    (h : low c t.head = z) (s : State) :
    glue c z s t = glue c z s (step t) := by
  simp only [glue, step]
  congr 1
  funext p
  simp only [low] at h
  by_cases ep : p = t.head.pos
  · subst p
    simp [h]
  · simp [flip, ep]

private theorem handoff (c : Int) (z : Bool) {s t : State}
    (h : s.head = t.head) : glue c z s t = glue c (!z) t s := by
  simp only [glue, h]
  congr 1
  funext p
  cases z <;> by_cases ep : height p < c <;> simp [ep]

private theorem end_swap (c : Int) (z : Bool) (s t : State) :
    finish c (!z) t s = finish c z s t := by
  cases z <;> rfl

private theorem skip {c : Int} {z : Bool} {s : State}
    (h : low c s.head = z) (n : Nat) :
    visits c (!z) (n+1) s = visits c (!z) n (step s) := by
  cases z <;> simp [visits, h]

private theorem take_step {c : Int} {z : Bool} {s : State}
    (h : low c s.head = z) (t : State) (n : Nat) :
    visits c z (n+1) (glue c z s t) = event s :: visits c z n (glue c z (step s) t) := by
  have ht : low c (glue c z s t).head = z := h
  have ev : event (glue c z s t) = event s := by
    simp only [event, read_from h]; rfl
  rw [visits, if_pos ht, ev, active_step h]

private theorem zipper (c : Int) (z : Bool) (n m : Nat) (s t : State)
    (hs : low c s.head = z)
    (es : low c (run n s).head = true) (et : low c (run m t).head = true)
    (sync : crossings c n s = pending c z t.head (crossings c m t)) :
    ∃ k, run k (glue c z s t) = finish c z (run n s) (run m t) ∧
         visits c z k (glue c z s t) = visits c z n s ∧
         visits c (!z) k (glue c z s t) = visits c (!z) m t := by
  by_cases discard : low c t.head = z ∧ m ≠ 0
  · -- While both heads are on the active side, discard the inactive step.
    obtain ⟨ht, hm⟩ := discard
    obtain ⟨m, rfl⟩ := Nat.exists_eq_succ_of_ne_zero hm
    rw [pending, if_pos ht, cross_succ ht] at sync
    rw [silent_step ht s, skip ht m]
    exact zipper c z n m s (step t) hs es et sync
  cases n with
  | zero =>
    have ht : low c t.head = z := by
      apply Classical.byContradiction
      intro h
      simp [crossings, pending, h] at sync
    have hm : m = 0 := by
      apply Classical.byContradiction
      intro h
      exact discard ⟨ht, h⟩
    subst m
    have hz : z = true := hs.symm.trans es
    rw [hz]
    exact ⟨0, rfl, rfl, rfl⟩
  | succ n =>
    rw [cross_succ hs n] at sync
    have h0 : low c (glue c z s t).head = z := hs
    by_cases hn : low c (step s).head = z
    · -- The active head remains on its own side.
      rw [pending, if_pos hn] at sync
      obtain ⟨k, endEq, own, other⟩ := zipper c z n m (step s) t hn es et sync
      refine ⟨k+1, ?_, ?_, ?_⟩
      · rw [run, active_step hs, endEq, run]
      · rw [take_step hs, own, visits, if_pos hs]
      · rw [skip h0, active_step hs, other]
    · -- The active head crosses. The pending word forces a matching
      -- transfer and we can exchange the roles of the two trajectories.
      have ht : low c t.head ≠ z := by
        intro h
        have hm : m = 0 := by
          apply Classical.byContradiction
          intro hm
          exact discard ⟨h, hm⟩
        subst m
        simp [pending, hn, h, crossings] at sync
      simp only [pending, if_neg hn, if_neg ht, List.cons.injEq] at sync
      obtain ⟨headEq, rest⟩ := sync
      have newSide : low c t.head = !z := by
        cases z <;> cases h : low c t.head <;> simp_all
      have newSync : crossings c m t =
          pending c (!z) (step s).head (crossings c n (step s)) := by
        rw [pending, headEq, if_pos newSide, rest]
      obtain ⟨k, endEq, other, own⟩ :=
        zipper c (!z) m n t (step s) newSide et es newSync
      rw [end_swap] at endEq
      rw [Bool.not_not] at own
      refine ⟨k+1, ?_, ?_, ?_⟩
      · rw [run, active_step hs, handoff c z headEq, endEq, run]
      · rw [take_step hs, handoff c z headEq, own, visits, if_pos hs]
      · rw [skip h0, active_step hs, handoff c z headEq, other]
termination_by n+m
decreasing_by all_goals omega

/-- Exact left/right projections and terminal memories for a closed walk. -/
theorem splice (c : Int) (n m : Nat) (s t : State)
    (hs : low c s.head = true) (ht : low c t.head = true)
    (es : low c (run n s).head = true) (et : low c (run m t).head = true)
    (sync : crossings c n s = crossings c m t) :
    ∃ k, run k (glue c true s t) = glue c true (run n s) (run m t) ∧
         visits c true k (glue c true s t) = visits c true n s ∧
         visits c false k (glue c true s t) = visits c false m t := by
  apply zipper c true n m s t hs es et
  rw [pending, if_pos ht, sync]

end Langton.Seam
