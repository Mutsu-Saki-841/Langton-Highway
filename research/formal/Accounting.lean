import Translation

/-!
The two projected event lists recover every additive statistic of a marked
departure read. An insertion adds exactly one strip's worth of any statistic
invariant under the diagonal translation.
-/

namespace Langton.Seam

def tally (f : Event → Nat) (xs : List Event) : Nat := (xs.map f).sum

def total (f : Event → Nat) (n : Nat) (s : State) : Nat :=
  weight (fun t => f (event t)) n s

def strip (c : Int) (f : Event → Nat) (n : Nat) (s : State) : Nat :=
  weight (fun t => if low (c+4) t.head && !(low c t.head)
    then f (event t) else 0) n s

private theorem tally_cons (f : Event → Nat) (x : Event) (xs : List Event) :
    tally f (x :: xs) = f x + tally f xs := by simp [tally]

theorem split_total (c : Int) (f : Event → Nat) (n : Nat) (s : State) :
    total f n s = tally f (visits c true n s) + tally f (visits c false n s) := by
  unfold total
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    rw [weight, ih]
    cases h : low c s.head <;> simp [visits, h, tally_cons] <;> omega

theorem split_strip (c : Int) (f : Event → Nat) (n : Nat) (s : State) :
    tally f (visits (c+4) true n s) = tally f (visits c true n s) + strip c f n s := by
  unfold strip
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    rw [weight]
    have recEq := ih (step s)
    simp at recEq
    by_cases h : low c s.head = true
    · simp [visits, h, low_mono h, tally_cons]
      omega
    · cases h' : low (c+4) s.head <;> simp [visits, h, h', tally_cons] <;> omega

theorem invariant_tally (c : Int) (f : Event → Nat)
    (inv : ∀ e, f (pushEvent e) = f e) (n : Nat) (s : State) :
    tally f (visits (c+4) false n (shift s)) = tally f (visits c false n s) := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    have sh : (shift s).head = pushHead s.head := rfl
    rw [visits, visits, sh, low_push, step_shift, event_shift]
    split <;> simp only [tally_cons, inv, ih]

/-- Accounting for one extension. The lower cut of the old walk has the
same left record as the lower cut of the unextended template. -/
theorem insert_total {c : Int} {n m k : Nat} {s t u : State}
    (f : Event → Nat) (inv : ∀ e, f (pushEvent e) = f e)
    (prior : visits (c+4) true m t = visits (c+4) true n s)
    (lhs : visits (c+4) true k u = visits (c+4) true n s)
    (rhs : visits (c+4) false k u = visits (c+4) false m (shift t)) :
    total f k u = total f m t + strip c f n s := by
  have inner : visits c true m t = visits c true n s := by
    rw [inner_visits c m t, inner_visits c n s, prior]
  rw [split_total (c+4) f k u, lhs, rhs, invariant_tally c f inv,
      split_strip, split_total c f m t, inner]
  omega

theorem total_one (n : Nat) (s : State) : total (fun _ => 1) n s = n := by
  unfold total
  induction n generalizing s with
  | zero => rfl
  | succ n ih => rw [weight, ih]; exact Nat.one_add n

def charge (illegal : Nat → Nat) (e : Event) : Nat :=
  if e.1.hist < 512 then 0 else illegal ((2 * e.1.hist + (if e.2 then 1 else 0)) % 1024)

theorem total_fee (illegal : Nat → Nat) (n : Nat) (s : State) :
    total (charge illegal) n s = cost illegal n s := by
  unfold total
  induction n generalizing s with
  | zero => rfl
  | succ n ih => rw [weight, ih, cost]; rfl

theorem insert_steps {c : Int} {n m k : Nat} {s t u : State}
    (prior : visits (c+4) true m t = visits (c+4) true n s)
    (lhs : visits (c+4) true k u = visits (c+4) true n s)
    (rhs : visits (c+4) false k u = visits (c+4) false m (shift t)) :
    k = m + stripSteps c n s := by
  have h := insert_total (fun _ => 1) (fun _ => rfl) prior lhs rhs
  rw [total_one, total_one] at h
  exact h

theorem insert_cost {c : Int} {n m k : Nat} {s t u : State}
    (illegal : Nat → Nat)
    (prior : visits (c+4) true m t = visits (c+4) true n s)
    (lhs : visits (c+4) true k u = visits (c+4) true n s)
    (rhs : visits (c+4) false k u = visits (c+4) false m (shift t)) :
    cost illegal k u = cost illegal m t + stripCost illegal c n s := by
  have h := insert_total (charge illegal) (fun _ => rfl) prior lhs rhs
  rw [total_fee, total_fee] at h
  exact h

end Langton.Seam
