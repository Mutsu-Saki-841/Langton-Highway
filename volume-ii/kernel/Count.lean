import Std
/-! Elementary counting on finite time intervals. All sums are natural. -/
set_option autoImplicit false
namespace Langton.Records

noncomputable section
open Classical

/- Half-open intervals, given by start and length. -/
def hits (a n : Nat) (P : Nat → Prop) : Nat :=
  ((List.range' a n).filter fun t => decide (P t)).length

variable {a b n q : Nat} {P Q : Nat → Prop}

theorem hits_zero (a : Nat) (P : Nat → Prop) : hits a 0 P = 0 := by
  simp [hits]

theorem hits_plus (a n r : Nat) (P : Nat → Prop) :
    hits a (n+r) P = hits a n P + hits (a+n) r P := by
  unfold hits
  rw [← List.range'_append_1, List.filter_append, List.length_append]

theorem hits_succ (a n : Nat) (P : Nat → Prop) :
    hits a (n+1) P = hits a n P + if P (a+n) then 1 else 0 := by
  rw [hits_plus]
  by_cases p : P (a+n) <;> simp [p, hits, List.range'_succ]

theorem hits_le (p : ∀ t, a ≤ t → t < a+n → P t → Q t) :
    hits a n P ≤ hits a n Q := by
  induction n with
  | zero => simp [hits_zero]
  | succ n ih =>
    have h := ih fun t ht lt => p t ht (by omega)
    have h' := p (a+n) (by omega) (by omega)
    rw [hits_succ, hits_succ]
    by_cases e : P (a+n)
    · rw [if_pos e, if_pos (h' e)]
      omega
    · rw [if_neg e]
      omega

theorem hits_grow (h : n ≤ q) : hits a n P ≤ hits a q P := by
  rw [show q = n + (q-n) by omega, hits_plus]
  omega

theorem hits_empty (p : ∀ t, a ≤ t → t < a+n → ¬P t) :
    hits a n P = 0 := by
  induction n with
  | zero => exact hits_zero .. 
  | succ n ih =>
    rw [hits_succ, if_neg (p _ (by omega) (by omega)), ih (fun t h l => p t h (by omega))]

theorem hits_unique
    (h : ∀ t u, a ≤ t → t < u → u < a+n → P t → P u → False) :
    hits a n P ≤ 1 := by
  induction n with
  | zero => simp [hits_zero]
  | succ n ih =>
    rw [hits_succ]
    by_cases e : P (a+n)
    · have prev : hits a n P = 0 :=
        hits_empty fun t ht lt pt => h _ _ ht lt (by omega) pt e
      rw [prev, if_pos e]; decide
    · rw [if_neg e, Nat.add_zero]
      exact ih fun t u ht tu hu => h t u ht tu (by omega)

theorem hits_union {U : Nat → Prop}
    (h : ∀ t, a ≤ t → t < a+n → P t → Q t ∨ U t) :
    hits a n P ≤ hits a n Q + hits a n U := by
  induction n with
  | zero => simp [hits_zero]
  | succ n ih =>
    have a1 := ih fun t ht lt => h t ht (by omega)
    have a2 := h (a+n) (by omega) (by omega)
    rw [hits_succ, hits_succ, hits_succ]
    by_cases p : P (a+n)
    · rcases a2 p with q | u
      · rw [if_pos p, if_pos q]; omega
      · rw [if_pos p, if_pos u]; omega
    · rw [if_neg p]; omega

theorem hits_cover {α : Type} (cs : List α) (R : α → Nat → Prop)
    (cover : ∀ t, a ≤ t → t < a+n → P t → ∃ c ∈ cs, R c t)
    (bound : ∀ c, c ∈ cs → hits a n (R c) ≤ q) :
    hits a n P ≤ cs.length * q := by
  induction cs generalizing P with
  | nil =>
    rw [hits_empty (P:=P) (a:=a) (n:=n)]
    · omega
    · intro t ht lt pt
      obtain ⟨_, hc, _⟩ := cover t ht lt pt
      contradiction
  | cons c cs ih =>
    let P' := fun t => ∃ d ∈ cs, R d t
    have hl := bound c (by simp)
    have hr := ih (P:=P') (fun _ _ _ h => h)
             (fun d hd => bound d (List.mem_cons_of_mem _ hd))
    have h : hits a n P ≤ hits a n (R c) + hits a n P' := by
      apply hits_union
      intro t ht lt pt
      obtain ⟨d, hd, e⟩ := cover t ht lt pt
      rcases List.mem_cons.mp hd with h | h
      · subst d; exact Or.inl e
      · exact Or.inr ⟨d,h,e⟩
    rw [List.length_cons, Nat.succ_mul]
    omega

theorem hits_blocks (size count bound multiplier : Nat) (hc : n ≤ count * size)
    (measure : ∀ i, i < count →
      multiplier * hits (a+i*size) size P ≤ bound) :
    multiplier * hits a n P ≤ count * bound := by
  apply Nat.le_trans (Nat.mul_le_mul_left multiplier (hits_grow hc))
  clear hc
  induction count with
  | zero => simp [hits_zero]
  | succ k ih =>
    have h := ih (fun i hi => measure _ (by omega))
    have last := measure k (by omega)
    rw [Nat.succ_mul, Nat.succ_mul, hits_plus, Nat.mul_add]
    omega

theorem find_last (a n : Nat) (P : Nat → Prop) (k : Nat)
    (eq : hits a n P = k+1) :
    ∃ i, a ≤ i ∧ i < a+n ∧ P i ∧ hits a (i-a) P = k ∧
        ∀ j, i < j → j < a+n → ¬P j := by
  induction n with
  | zero => simp [hits_zero] at eq
  | succ n ih =>
    rw [hits_succ] at eq
    by_cases h : P (a+n)
    · rw [if_pos h] at eq
      refine ⟨a+n, by omega, by omega, h, ?_, fun j hj hj' => by omega⟩
      rw [show a+n-a=n by omega]
      omega
    · rw [if_neg h, Nat.add_zero] at eq
      obtain ⟨i,l,r,p,v,z⟩ := ih eq
      refine ⟨i,l,by omega,p,v,?_⟩
      intro j hj hj'
      by_cases jn : j = a+n
      · rwa [jn]
      · exact z _ hj (by omega)

end
end Langton.Records
