import RadiusResults

/-! Lower counts from distinct completed finite runs. Neither the
    permanent onset nor the number of subsequent runs is needed. -/

namespace Langton.Exclusion.Radius.Joint
open Factor Motif

theorem done_run {s : State} (initial : s.head.hist = 1) {a n : Nat}
    (last : serial s (n-1) ≠ a) (d : Nat) :
    amount (piece s a d) n = amount (classAt s a) n - d := by
  have stay (k : Nat) (hn : k ≤ n) (late : n-d ≤ k) :
      amount (piece s a d) k = amount (piece s a d) (n-d) := by
    induction k with
    | zero => rw [Nat.eq_zero_of_le_zero late]
    | succ k ih =>
      by_cases endPoint : k+1=n-d
      · rw [endPoint]
      · have no : ¬piece s a d k := by
          intro present
          have ends := Bool.and_eq_true _ _ |>.mp ((endpoints s initial a d k).trans present)
          have mid := class_interval s initial a k (n-1) (k+d)
            (by omega) (by omega) ends.1 ends.2
          exact last (beq_iff_eq.mp ((Bool.and_eq_true _ _).mp mid).2)
        rw [amount_next,if_neg no,Nat.add_zero,ih (by omega) (by omega)]
  rw [stay n (by omega) (by omega),← amount_interval (class_interval s initial a)]
  exact congrArg (fun p => amount p (n-d)) (funext fun i => (endpoints s initial a d i).symm)

def spent (s : State) (a d i : Nat) : Bool := classAt s a i && missing s (104+d) i

theorem spent_lower {s : State} (initial : s.head.hist = 1) {a n : Nat}
    (last : serial s (n-1) ≠ a) (d : Nat) :
    min d (amount (classAt s a) n) ≤ amount (spent s a d) n := by
  have subs : ∀ i, classAt s a i → spent s a d i ∨ piece s a d i := by
    intro i h
    cases e : missing s (104+d) i
    · unfold piece
      rw [e,Bool.not_false,Bool.true_and]
      exact Or.inr ((Bool.and_eq_true _ _).mp h).2
    · exact Or.inl (by simp [spent,h,e])
  have z := amount_cover subs n
  rw [done_run initial last] at z
  omega

def chosen (s : State) (xs : List Nat) (d i : Nat) : Bool :=
  !missing s 104 i && missing s (104+d) i && decide (serial s i ∈ xs)

theorem spent_add (s : State) {a : Nat} {xs : List Nat} (fresh : a ∉ xs) (d n : Nat) :
    amount (chosen s (a::xs) d) n = amount (spent s a d) n + amount (chosen s xs d) n := by
  have step (i : Nat) : (if chosen s (a::xs) d i then 1 else 0 : Nat) =
      (if spent s a d i then 1 else 0) + (if chosen s xs d i then 1 else 0) := by
    by_cases h : serial s i = a
    · cases c : missing s 104 i <;> cases f : missing s (104+d) i <;>
        simp [chosen,spent,classAt,c,f,h,fresh]
    · simp [chosen,spent,classAt,h]
  induction n with
  | zero => rfl
  | succ n ih => rw [amount_next,amount_next,amount_next,ih,step]; omega

theorem spent_many {s : State} (initial : s.head.hist = 1) {xs : List Nat}
    (disjoint : xs.Nodup) {n m : Nat}
    (h : ∀ a ∈ xs, serial s (n-1) ≠ a ∧ m ≤ amount (classAt s a) n) (d : Nat) :
    xs.length*min d m ≤ amount (chosen s xs d) n := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    have nodup := List.nodup_cons.mp disjoint
    have first := h a (by simp)
    have fst := spent_lower initial first.1 d
    have tail := ih nodup.2 (fun b hb => h b (List.mem_cons_of_mem _ hb))
    rw [List.length_cons,Nat.add_mul,Nat.one_mul,spent_add _ nodup.1]
    omega

theorem spent_limit (s : State) (xs : List Nat) (d n : Nat) :
    amount (chosen s xs d) n ≤ defects s (104+d) n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    rw [amount_next,Cost.defects_add]
    cases e : missing s (104+d) n <;> simp [chosen,e] <;> first | omega | split <;> omega

theorem observed {s : State} {r v n : Nat} (c : Count r s v) : defects s r n ≤ v := by
  obtain ⟨m,h⟩ := c
  have step (k : Nat) : defects s r n ≤ defects s r (n+k) := by
    induction k with
    | zero => exact Nat.le_refl _
    | succ k ih => rw [←Nat.add_assoc,Cost.defects_add]; omega
  rw [←h (n+m) (by omega)]
  exact step _

theorem profile_lower {s : State} (initial : s.head.hist = 1) {xs : List Nat}
    (disjoint : xs.Nodup) {n m : Nat}
    (h : ∀ a ∈ xs, serial s (n-1) ≠ a ∧ m ≤ amount (classAt s a) n)
    {r v : Nat} (c : Count r s v) : xs.length * min (r-104) m ≤ v := by
  by_cases hi : 104 ≤ r
  · have b := Nat.le_trans (spent_many initial disjoint h (r-104)) (spent_limit ..)
    rw [show 104+(r-104)=r by omega] at b
    exact Nat.le_trans b (observed c)
  · rw [show r-104=0 by omega,Nat.min_eq_left (by omega),Nat.mul_zero]; omega

end Langton.Exclusion.Radius.Joint
