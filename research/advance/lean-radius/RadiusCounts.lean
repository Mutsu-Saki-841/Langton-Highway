import RadiusWords

/-! Finite counts used twice below. A set with no two selected
    indices w apart or farther has size at most w. A convex set of
    selected indices loses exactly d (truncated) when both endpoints
    i and i+d are required to lie in it. -/

namespace Langton.Exclusion.Radius

def amount (p : Nat → Bool) (n : Nat) := ((List.range n).filter p).length

theorem amount_next (p : Nat → Bool) (n : Nat) :
    amount p (n+1) = amount p n + (if p n then 1 else 0) := by
  simp only [amount,List.range_succ,List.filter_append,List.length_append,
    List.filter_cons,List.filter_nil]
  cases p n <;> simp

theorem amount_le (p : Nat → Bool) (n : Nat) : amount p n ≤ n := by
  simpa only [List.length_range] using
    List.length_filter_le p (List.range n)

theorem amount_cover {p a b : Nat → Bool} (h : ∀ i, p i → a i ∨ b i) (n : Nat) :
    amount p n ≤ amount a n + amount b n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    rw [amount_next,amount_next,amount_next]
    have q := h n
    cases ep : p n <;> cases ea : a n <;> cases eb : b n <;>
      simp [ep,ea,eb] at q ⊢ <;> omega

theorem amount_upper {p : Nat → Bool} {a n : Nat}
    (quiet : ∀ i, i < a → p i = false) : amount p n ≤ n-a := by
  induction n with
  | zero => exact Nat.zero_le _
  | succ n ih =>
    rw [amount_next]
    by_cases h : n < a
    · rw [quiet _ h,if_neg (by decide : ¬ false = true)]; omega
    · split <;> omega

theorem amount_lower {p : Nat → Bool} {a n : Nat}
    (active : ∀ i, a ≤ i → i < n → p i = true) : n-a ≤ amount p n := by
  induction n with
  | zero => simp
  | succ n ih =>
    by_cases h : n < a
    · omega
    have prev := ih (fun i u v => active i u (by omega))
    rw [amount_next,active n (by omega) (by omega),if_pos rfl]
    omega

theorem amount_span {p : Nat → Bool} {w : Nat}
    (split : ∀ i j, p i → p j → j < i+w) (n : Nat) : amount p n ≤ w := by
  induction n with
  | zero => exact Nat.zero_le _
  | succ n ih =>
    by_cases h : p n
    · have quiet : ∀ i, i < n+1-w → p i = false := by
        intro i hi
        apply Bool.eq_false_iff.mpr
        intro ok
        have := split i n ok h
        omega
      exact Nat.le_trans (amount_upper quiet) (by omega)
    · rw [amount_next,if_neg h,Nat.add_zero]; exact ih

def Interval (p : Nat → Bool) : Prop :=
  ∀ a b c, a ≤ b → b ≤ c → p a → p c → p b

theorem amount_interval {p : Nat → Bool} (h : Interval p) (d n : Nat) :
    amount (fun i => p i && p (i+d)) (n-d) = amount p n - d := by
  induction n with
  | zero => simp [amount]
  | succ n ih =>
    by_cases small : n < d
    · have := amount_le p (n+1)
      rw [show n+1-d=0 by omega,show amount p (n+1)-d=0 by omega]
      rfl
    rw [show n+1-d=n-d+1 by omega,amount_next,amount_next,ih]
    rw [show n-d+d=n by omega]
    cases en : p n
    · simp
    · cases ea : p (n-d)
      · have quiet : ∀ i, i < n-d+1 → p i = false := by
          intro i hi
          refine Bool.eq_false_iff.mpr ?_
          intro ok
          have := h i (n-d) n (by omega) (by omega) ok en
          rw [ea] at this
          contradiction
        have positive : 0 < d := by
          apply Nat.lt_of_not_ge
          intro bad
          rw [show n-d=n by omega,en] at ea
          contradiction
        have := amount_upper (n:=n) quiet
        simp
        omega
      · have := amount_lower (n:=n) (a:=n-d) (p:=p)
          (fun i u v => h _ _ _ u (by omega) ea en)
        simp
        omega

end Langton.Exclusion.Radius
