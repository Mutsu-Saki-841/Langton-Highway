import ExCostRate
import ExCostTicks

/-! A finite witness for an exact earliest phase. Each test walks to
    time e−1, checks the mismatching predecessor, then compares the
    remaining letters up to a certified copy of phase zero. -/

namespace Langton.Exclusion.Cost

theorem clockBit_eq (p : Nat) : clockBit p = letter p := by
  have check : ∀ i : Fin 104, clockBit i.val = letter i.val := by decide +kernel
  simpa [clockBit,letter] using check ⟨p%104,Nat.mod_lt _ (by decide)⟩

def First (s : State) (e : Nat) : Prop :=
  StandardFrom s e ∧ ∀ n, StandardFrom s n → e ≤ n

theorem first_of_predecessor {s e p}
    (pattern : ∀ i, bit (run (e+1+i) s) = letter (p+i))
    (different : bit (run e s) ≠ letter (p+103)) : First s (e+1) := by
  refine ⟨⟨p,pattern⟩,?_⟩
  intro n good
  apply Nat.le_of_not_gt
  intro bad
  exact different ((standard_period good e (by omega)).trans (pattern 103))

theorem travel_sound {c k j h s n z} (before : Trace c s n [] j)
    (spent : Mark.stripSteps c n s = h) (ok : travel c k j h = some z) :
    Trace c s (n+k) [] z.1 ∧ Mark.stripSteps c (n+k) s = z.2 := by
  induction k generalizing j h n with
  | zero =>
    rw [travel] at ok
    obtain rfl := Option.some.inj ok
    exact ⟨before,spent⟩
  | succ k ih =>
    rw [travel] at ok
    split at ok
    · rename_i can
      rw [show n+k.succ=n+1+k by omega]
      refine ih (before.next can rfl) ?_ ok
      rw [Mark.stripSteps,mark_weight_last,before.run,←spent]
      rfl
    · contradiction

theorem trip_sound {s c n z} (ok : trip s c n = some z) :
    Trace c (seed s) n [] z.1 ∧ Mark.stripSteps c n (seed s) = z.2 := by
  unfold trip at ok
  split at ok
  · rename_i fit
    simpa only [Nat.zero_add] using travel_sound ((trace_zero c s).laid fit) rfl ok
  · contradiction

theorem digit_eq (j : Job) : bit (state [] j) = digit j := by
  simp only [bit,state_read (u:=[]) (s:=j) rfl,digit]

theorem suffix_sound {n p j} (ok : suffix n p j) :
    ∀ i, bit (Mark.run i (state [] j)) = letter (p+i) := by
  induction n generalizing p j with
  | zero =>
    obtain ⟨eq,r⟩ := (Bool.and_eq_true _ _).mp ok
    obtain rfl : p = 104 := beq_iff_eq.mp eq
    have a : Ready (state [] j) := by rw [state_nil]; exact ready_sound r _
    intro i
    rw [mark_read,Nat.add_comm 104 i,letter_period]
    exact Guide.forever a _
  | succ n ih =>
    simp only [suffix,Bool.and_eq_true,beq_iff_eq,clockBit_eq] at ok
    intro i
    cases i with
    | zero => exact (digit_eq j).trans ok.1.2
    | succ i =>
      rw [Mark.run,state_move ok.1.1 (u:=[]) rfl,ih ok.2,show p+1+i=p+i.succ by omega]

theorem onset_sound {s e p} (ok : onsetTest s e p) : First (seed s) e := by
  cases e with
  | zero =>
    unfold onsetTest at ok
    split at ok <;> simp at ok
  | succ e =>
    simp only [onsetTest,Nat.add_sub_cancel] at ok
    split at ok
    · contradiction
    · rename_i j d here
      have path := (trip_sound here).1.run
      simp only [Bool.and_eq_true,Bool.not_eq_true',beq_eq_false_iff_ne,clockBit_eq] at ok
      apply first_of_predecessor (p:=p)
      · intro i
        rw [← mark_read,mark_add,mark_run_last,path]
        exact (by rw [state_move ok.1.1.2 (u:=[]) rfl]; exact suffix_sound ok.2 i)
      · rw [← mark_read,path]
        exact (digit_eq j) ▸ ok.1.2

end Langton.Exclusion.Cost
