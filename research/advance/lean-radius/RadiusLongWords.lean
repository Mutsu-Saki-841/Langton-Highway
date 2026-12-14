import RadiusRuns

/-! A good length-(104+d) word contains d+1 consecutive good
    104-windows. Conversely overlap of the good windows fixes a common
    phase. Before the earliest permanent entry E, no such string of
    starts reaches index E. -/

namespace Langton.Exclusion.Radius.Factor
open Motif

theorem consecutive {s : State} {i d : Nat} :
    missing s (104+d) i = false ↔ ∀ j, j ≤ d → missing s 104 (i+j) = false := by
  constructor
  · intro ok j le
    exact subword ok (by omega)
  · intro h
    have pieces : ∀ j, j ≤ d+83 → missing s 21 (i+j) = false := by
      intro j le
      have z := h (min j d) (by omega)
      rw [show i+j=i+min j d+(j-min j d) by omega]
      exact subword z (by omega)
    obtain ⟨a,ha,word⟩ := recover _ pieces
    exact (present ..).mpr ⟨a,ha,fun j le => word _ (by omega)⟩

theorem endpoints (s : State) (initial : s.head.hist = 1) (a d i : Nat) :
    (classAt s a i && classAt s a (i+d)) =
      (!missing s (104+d) i && serial s i == a) := by
  rw [Bool.eq_iff_iff,Bool.and_eq_true,Bool.and_eq_true,Bool.not_eq_true',beq_iff_eq]
  constructor
  · rintro ⟨left,right⟩
    have cert := class_interval _ initial a
    refine ⟨consecutive.mpr (fun j le => ?_),beq_iff_eq.mp (Bool.and_eq_true _ _ |>.mp left).2⟩
    have inside := cert _ (i+j) _ (by omega) (by omega) left right
    simpa only [Bool.not_eq_true'] using (Bool.and_eq_true _ _ |>.mp inside).1
  · rintro ⟨ok,first⟩
    have runs := consecutive.mp ok
    have eq (j : Nat) (hj : j ≤ d) : serial s (i+j) = a := by
      induction j with
      | zero => exact first
      | succ j ih =>
        rw [←Nat.add_assoc,serial_step _ initial (i+j),ih (by omega),runs j (by omega)]
        simp
    simp only [classAt,Bool.and_eq_true,Bool.not_eq_true',beq_iff_eq]
    exact ⟨⟨runs 0 (by omega),first⟩,runs d (by omega),eq d (by omega)⟩

theorem ending {s : State} {e : Nat} (start : StandardFrom s e)
    (least : ∀ i, StandardFrom s i → e ≤ i) (positive : 0 < e) :
    missing s 104 (e-1) = true := by
  rw [missing_iff]
  rintro ⟨a,_,matchA⟩
  obtain ⟨b,matchB⟩ := start
  have equal : ∀ j, letter (b+j) = letter (a+1+j) := by
    apply phase20
    intro j hj
    rw [←matchB,Nat.add_assoc,←matchA (1+j) (by omega),
      show e-1+(1+j)=e+j by omega]
  have earlier : StandardFrom s (e-1) := by
    refine ⟨a,?_⟩
    intro j
    cases j with
    | zero => exact matchA 0 (by decide)
    | succ j =>
      rw [show e-1+j.succ=e+j by omega,matchB,equal,show a+1+j=a+j.succ by omega]
  have := least _ earlier
  omega

theorem ending_bound {s : State} {e : Nat} (start : StandardFrom s e)
    (least : ∀ i, StandardFrom s i → e ≤ i) {i d : Nat} (hi : i < e)
    (ok : missing s (104+d) i = false) : i < e-d := by
  apply Nat.lt_of_not_ge
  intro tooLate
  have enters := ending start least (by omega)
  have covers := consecutive.mp ok (e-1-i) (by omega)
  rw [show i+(e-1-i)=e-1 by omega,enters] at covers
  contradiction

def piece (s : State) (a d i : Nat) : Bool :=
  !missing s (104+d) i && serial s i == a

theorem piece_count {s : State} {e : Nat} (initial : s.head.hist = 1)
    (start : StandardFrom s e) (least : ∀ i, StandardFrom s i → e ≤ i) (a d : Nat) :
    amount (piece s a d) e = amount (classAt s a) e - d := by
  have eq : amount (piece s a d) e = amount (piece s a d) (e-d) := by
    have stay (n : Nat) (hn : n ≤ e) (late : e-d ≤ n) :
        amount (piece s a d) n = amount (piece s a d) (e-d) := by
      induction n with
      | zero => rw [Nat.eq_zero_of_le_zero late]
      | succ n ih =>
        by_cases exactEnd : n+1=e-d
        · rw [exactEnd]
        · have no : ¬piece s a d n := by
            intro ok
            have g : missing s (104+d) n = false :=
              by simpa only [Bool.not_eq_true'] using (Bool.and_eq_true _ _ |>.mp ok).1
            have := ending_bound start least (by omega) g
            omega
          rw [amount_next,if_neg no,Nat.add_zero,ih (by omega) (by omega)]
    exact stay _ (by omega) (by omega)
  rw [eq,← amount_interval (class_interval s initial a)]
  exact congrArg (fun p => amount p (e-d)) (funext fun i => (endpoints s initial a d i).symm)

end Langton.Exclusion.Radius.Factor
