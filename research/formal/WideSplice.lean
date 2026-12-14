import WideTransfer

/-!
An open trajectory reduces to the proven closed splice. Split at its last
departure from the low side. The last two crossing letters agree, so the
remaining high-side suffix can be copied with the locality theorem.
-/

namespace Langton.Seam

private theorem run_cat (i j : Nat) (s : State) :
    run (i+j) s = run j (run i s) := by
  induction i generalizing s with
  | zero => rw [Nat.zero_add]; rfl
  | succ i ih => rw [Nat.succ_add, run, ih]; rfl

private theorem run_cut (i j : Nat) (s : State) :
    run (i+1+j) s = run j (step (run i s)) := by
  rw [run_cat, run_cat]
  rfl

private theorem visits_cat (c : Int) (z : Bool) (i j : Nat) (s : State) :
    visits c z (i+j) s = visits c z i s ++ visits c z j (run i s) := by
  induction i generalizing s with
  | zero => rw [Nat.zero_add]; rfl
  | succ i ih =>
    rw [Nat.succ_add, visits, ih, visits, run]
    split <;> rfl

private theorem visits_cut (c : Int) (z : Bool) (i j : Nat) (s : State) :
    visits c z (i+1+j) s =
      visits c z i s ++ (if low c (run i s).head = z then [event (run i s)] else [])
        ++ visits c z j (step (run i s)) := by
  rw [visits_cat, visits_cat, run_cat i 1]
  simp [visits, run]

private theorem crossings_cat (c : Int) (i j : Nat) (s : State) :
    crossings c (i+j) s = crossings c i s ++ crossings c j (run i s) := by
  induction i generalizing s with
  | zero => rw [Nat.zero_add]; rfl
  | succ i ih =>
    rw [Nat.succ_add, crossings, ih, crossings, run, List.append_assoc]

private theorem last_low (c : Int) (s : State) (n : Nat) (h : low c s.head = true) :
    ∃ i, i ≤ n ∧ low c (run i s).head = true ∧
      ∀ j, i < j → j ≤ n → low c (run j s).head = false := by
  induction n with
  | zero => exact ⟨0, Nat.le_refl _, h, fun j a b => by omega⟩
  | succ n ih =>
    cases e : low c (run (n+1) s).head with
    | true => exact ⟨n+1, Nat.le_refl _, e, fun j a b => by omega⟩
    | false =>
      obtain ⟨i, hi, hit, last⟩ := ih
      refine ⟨i, by omega, hit, ?_⟩
      intro j a b
      by_cases hj : j = n+1
      · rw [hj, e]
      · exact last j a (by omega)

private theorem split_last (c : Int) (n : Nat) (s : State)
    (h : low c s.head = true) (e : low c (run n s).head = false) :
    ∃ i j, n = i+1+j ∧ low c (run i s).head = true ∧
      ∀ r, r ≤ j → low c (run r (step (run i s))).head = false := by
  obtain ⟨i, a, b, d⟩ := last_low c s n h
  have ne : i ≠ n := by
    intro eq
    rw [eq, e] at b
    contradiction
  refine ⟨i, n-(i+1), by omega, b, ?_⟩
  intro r hr
  rw [← run_cut]
  exact d _ (by omega) (by omega)

private theorem quiet (c : Int) (n : Nat) (s : State)
    (stay : ∀ i, i ≤ n → low c (run i s).head = false) :
    crossings c n s = [] ∧ visits c true n s = [] := by
  induction n generalizing s with
  | zero => exact ⟨rfl,rfl⟩
  | succ n ih =>
    have hs : low c s.head = false := stay 0 (by omega)
    have hn : low c (step s).head = false := stay 1 (by omega)
    obtain ⟨a,b⟩ := ih (step s) (fun i hi => stay (i+1) (by omega))
    simp [crossings, crossing, a, visits, hs, hn, b]

private theorem expressions {c : Int} {i j : Nat} {s : State}
    (near : low c (run i s).head = true)
    (far : ∀ r, r ≤ j → low c (run r (step (run i s))).head = false) :
    crossings c (i+1+j) s = crossings c i s ++ [(step (run i s)).head] ∧
    visits c true (i+1+j) s = visits c true i s ++ [event (run i s)] ∧
    visits c false (i+1+j) s = visits c false i s ++ visits c false j (step (run i s)) := by
  have far0 : low c (step (run i s)).head = false := far 0 (by omega)
  obtain ⟨none, nil⟩ := quiet c j (step (run i s)) far
  refine ⟨?_, ?_, ?_⟩
  · rw [crossings_cat, crossings_cat, run_cat i 1]
    simp [crossings, crossing, run, none, near, far0]
  · rw [visits_cut]; simp [near, nil]
  · rw [visits_cut]; simp [near]

private theorem cross_once {c : Int} {a b : State}
    (ha : low c a.head = true) (hb : low c b.head = true)
    (eq : (step a).head = (step b).head) :
    RightAgree c (step (glue c true a b)) (step b) ∧
    event (glue c true a b) = event a := by
  have ah : height a.head.pos < c := of_decide_eq_true ha
  have bh : height b.head.pos < c := of_decide_eq_true hb
  have read : black (glue c true a b) = black a := by simp [black,glue,ah]
  refine ⟨⟨?_, ?_⟩, ?_⟩
  · simp only [step, read]
    exact eq
  · intro p hp
    have na : p ≠ a.head.pos := by intro e; rw [e] at hp; omega
    have nb : p ≠ b.head.pos := by intro e; rw [e] at hp; omega
    have high : ¬height p < c := by omega
    simp [step, glue, flip, na, nb, high]
  · simp only [event, read]; rfl

/-- The right-terminating case, derived from the closed case. -/
theorem splice_right (c : Int) (n m : Nat) (s t : State)
    (hs : low c s.head = true) (ht : low c t.head = true)
    (es : low c (run n s).head = false) (et : low c (run m t).head = false)
    (sync : crossings c n s = crossings c m t) :
    ∃ k, RightAgree c (run k (glue c true s t)) (run m t) ∧
         visits c true k (glue c true s t) = visits c true n s ∧
         visits c false k (glue c true s t) = visits c false m t := by
  obtain ⟨i, j, rfl, na, fa⟩ := split_last c n s hs es
  obtain ⟨u, v, rfl, nb, fb⟩ := split_last c m t ht et
  obtain ⟨aCross, aLow, _⟩ := expressions na fa
  obtain ⟨bCross, _, bHigh⟩ := expressions nb fb
  rw [aCross,bCross] at sync
  have len := congrArg List.length sync
  simp at len
  obtain ⟨pre, changeHead⟩ := List.append_inj sync len
  simp at changeHead
  obtain ⟨k, join, own, other⟩ := splice c i u s t hs ht na nb pre
  obtain ⟨agree, ev⟩ := cross_once na nb changeHead
  obtain ⟨tail, _, nil, copy⟩ := agree.suffix (fun _ => 0) v
    (fun r hr => fb r (Nat.le_of_lt hr))
  have source : low c (glue c true (run i s) (run u t)).head = true := na
  refine ⟨k+1+v, ?_, ?_, ?_⟩
  · rw [run_cut, join, run_cut]
    exact tail
  · rw [visits_cut, join, source, own, ev, nil, aLow]
    simp
  · rw [visits_cut, join, source, other, copy, bHigh]
    simp

end Langton.Seam
