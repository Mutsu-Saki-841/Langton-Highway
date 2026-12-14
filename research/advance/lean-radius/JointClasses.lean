import JointRuns

/-! A partition at a finite cut inside the permanent word. The last
    observed good run is protected forever. Every other run of length
    h among the good 104-windows loses min(d,h) starts at width 104+d. -/

namespace Langton.Exclusion.Radius.Joint
open Factor Motif

def other (s : State) (xs : List Nat) (d i : Nat) : Bool :=
  !missing s (104+d) i && decide (serial s i ∉ xs)

def leftOver (xs : List Nat) (m : Nat → Nat) (d : Nat) :=
  (xs.map (fun a => m a - d)).sum

theorem other_cons {s : State} {a d : Nat} {xs : List Nat} (fresh : a ∉ xs) (n : Nat) :
    amount (other s xs d) n =
      amount (other s (a::xs) d) n + amount (piece s a d) n := by
  have step (i : Nat) : (if other s xs d i then 1 else 0 : Nat) =
      (if other s (a::xs) d i then 1 else 0) + (if piece s a d i then 1 else 0) := by
    by_cases eq : serial s i = a
    · cases g : missing s (104+d) i <;> simp [other,piece,eq,g,fresh]
    · simp [other,piece,eq]
  induction n with
  | zero => rfl
  | succ n ih => rw [amount_next,amount_next,amount_next,ih,step]; omega

theorem partition_runs {s : State} (initial : s.head.hist = 1) {n : Nat}
    {xs : List Nat} (few : xs.Nodup) (late : serial s (n-1) ∉ xs)
    {m : Nat → Nat} (size : ∀ a ∈ xs, amount (classAt s a) n = m a) (d : Nat) :
    defects s (104+d) n + amount (other s xs d) n + leftOver xs m d = n := by
  induction xs with
  | nil =>
    have all (k : Nat) : defects s (104+d) k + amount (other s [] d) k = k := by
      induction k with
      | zero => rfl
      | succ k ih =>
        rw [Cost.defects_add,amount_next]
        cases g : missing s (104+d) k <;> simp [other,g] <;> omega
    exact all n
  | cons a xs ih =>
    have nodup := List.nodup_cons.mp few
    rw [List.mem_cons,not_or] at late
    have pre := ih nodup.2 late.2 (fun _ h => size _ (List.mem_cons_of_mem _ h))
    rw [other_cons nodup.1,done_run initial late.1,size a (by simp)] at pre
    simp only [leftOver,List.map_cons,List.sum_cons] at pre ⊢
    omega

theorem shrink (s : State) (xs : List Nat) (d n : Nat) :
    amount (other s xs d) n ≤ amount (other s xs 0) n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    rw [amount_next,amount_next]
    have h : other s xs d n → other s xs 0 n := by
      simp only [other,Bool.and_eq_true,Bool.not_eq_true']
      exact fun z => ⟨consecutive.mp z.1 0 (by omega),z.2⟩
    by_cases e : other s xs d n
    · rw [if_pos e,if_pos (h e)]; omega
    · rw [if_neg e]; omega

theorem protected_run {s : State} (initial : s.head.hist = 1) {a n : Nat}
    (std : StandardFrom s n) (last : classAt s a (n-1)) {xs : List Nat} (late : a ∉ xs)
    (d : Nat) :
    amount (classAt s a) n ≤ amount (other s xs d) n := by
  have step (i : Nat) (lo : i < n) (good : classAt s a i) : other s xs d i := by
    rw [other,Bool.and_eq_true,Bool.not_eq_true',decide_eq_true_eq]
    refine ⟨consecutive.mpr ?_,?_⟩
    · intro j hj
      by_cases before : i+j < n
      · have keep := class_interval s initial a i (i+j) (n-1) (by omega) (by omega) good last
        simpa only [Bool.not_eq_true'] using ((Bool.and_eq_true _ _).mp keep).1
      exact clean _ _ std 104 _ (by omega)
    · have eq := beq_iff_eq.mp ((Bool.and_eq_true _ _).mp good).2
      rwa [eq]
  have bound (k : Nat) (le : k ≤ n) : amount (classAt s a) k ≤ amount (other s xs d) k := by
    induction k with
    | zero => exact Nat.le_refl _
    | succ k ih =>
      have lower := ih (by omega)
      rw [amount_next,amount_next]
      by_cases e : classAt s a k
      · rw [if_pos e,if_pos (step k (by omega) e)]; omega
      · rw [if_neg e]; omega
  exact bound _ (Nat.le_refl _)

theorem exact_runs {s : State} (initial : s.head.hist = 1) {n a : Nat}
    (std : StandardFrom s n) (last : classAt s a (n-1))
    {xs : List Nat} (few : xs.Nodup) (late : a ∉ xs) {m : Nat → Nat}
    (size : ∀ t ∈ xs, amount (classAt s t) n = m t)
    (whole : defects s 104 n + amount (classAt s a) n + leftOver xs m 0 = n)
    (d : Nat) :
    defects s (104+d) n + amount (classAt s a) n + leftOver xs m d = n := by
  have out : serial s (n-1) ∉ xs := by
    rwa [beq_iff_eq.mp ((Bool.and_eq_true _ _).mp last).2]
  have start := partition_runs initial few out size 0
  have stop := partition_runs initial few out size d
  have lower := protected_run initial std last late d
  have upper := shrink s xs d n
  rw [Nat.add_zero] at start
  omega

end Langton.Exclusion.Radius.Joint
