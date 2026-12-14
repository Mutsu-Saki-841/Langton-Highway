import BlankPeriod
import MotifFive

/-!
The standard word is realized by the actual ant on the all-white plane.
Time zero precedes the first read. The finite replay certifies the state
just before the last failure of 104-periodicity. The perpetual continuation
uses the same forward-closed region test as the translated examples.
-/
namespace Langton.Blank
open Replay Cert

def initial : State := ⟨origin,fun _ => false⟩

private def empty : Packed := ⟨origin,∅⟩

private theorem view_empty : view empty = initial := by
  unfold view empty initial
  apply congrArg (State.mk origin)
  funext p
  simp

/-- Height h = -x-y stays nonnegative on this suffix. -/
private def data : Data := ⟨walk 9976 empty,⟨false,false⟩,0,6,0,false⟩

private theorem verified :
    data.check = true ∧
    (tick data.start).head = ⟨(-15,10),3,647⟩ ∧
    data.tile.head = ⟨(-17,8),3,694⟩ ∧
    score (fee illegal) 9986 empty 0 = 4542 ∧
    score (fee Motif.pay) 9986 empty 0 = 199 := by
  native_decide

private theorem intro_eq : run 9976 initial = data.introState := by
  rw [← view_empty,← walk_spec]
  simp only [data,Data.introState]

private theorem continuation :
    bit data.introState ≠ bit (run 104 data.introState) ∧
    (∀ t, bit (run (1+t) data.introState) = letter (0+t)) ∧
    (∀ t, cost illegal (105+t) data.introState = 6) :=
  Data.certify (Data.check_sound data verified.1) rfl (fun _ _ => rfl)

theorem mismatch : bit (run 9976 initial) ≠ bit (run (9976+104) initial) := by
  rw [Tail.run_add 9976 104,intro_eq]
  exact continuation.1

/-- Exact phase zero, for all time, starting at index 9977. -/
theorem reads (t : Nat) : bit (run (9977+t) initial) = letter t := by
  rw [show 9977+t = 9976+(1+t) by omega,Tail.run_add 9976,intro_eq,continuation.2.1,
    Nat.zero_add]

theorem standard : StandardFrom initial 9977 :=
  ⟨0,fun t => by rw [reads,Nat.zero_add]⟩

theorem first : StandardFrom initial 9977 ∧
    ∀ e, StandardFrom initial e → 9977 ≤ e := by
  refine ⟨standard,?_⟩
  intro e h
  apply Classical.byContradiction
  intro he
  exact mismatch (standard_period h 9976 (by omega))

/-- Any positive period of any infinite suffix begins at or after 9977
and is divisible by 104. Conversely every such pair works. -/
theorem periodic_iff (m p : Nat) (hp : 0 < p) :
    (∀ i, m ≤ i → bit (run (i+p) initial) = bit (run i initial)) ↔
    9977 ≤ m ∧ 104 ∣ p := by
  constructor
  · intro h
    have div : 104 ∣ p := by
      apply (period_iff p).mp
      intro t
      have z := h (9977 + (t+104*m)) (by omega)
      rw [Nat.add_assoc 9977,reads,reads] at z
      exact (same_residue _ (t+104*m+p) (by omega)).trans
        (z.trans (same_residue _ _ (by omega)))
    refine ⟨?_,div⟩
    apply Classical.byContradiction
    intro early
    have z := h 9976 (by omega)
    rw [show 9976+p = 9977+(p-1) by omega,reads] at z
    apply mismatch
    rw [← z,show 9976+104 = 9977+103 from rfl,reads]
    exact same_residue _ _ (by omega)
  · rintro ⟨hm,div⟩ i hi
    obtain ⟨t,rfl⟩ := Nat.exists_eq_add_of_le (Nat.le_trans hm hi)
    rw [Nat.add_assoc 9977,reads,reads]
    exact (period_iff p).mpr div t

theorem phases (p : Nat) :
    (∀ t, bit (run (9977+t) initial) = letter (p+t)) ↔ p%104 = 0 := by
  have a := phase_iff 0 p
  simp only [reads,Nat.zero_add] at a ⊢
  exact a.trans eq_comm

theorem entry_head : (run 9977 initial).head = ⟨(-15,10),3,647⟩ := by
  rw [show 9977 = 9976+1 from rfl,Tail.run_add 9976 1,intro_eq]
  change (step (view data.start)).head = _
  rw [← tick_spec]
  exact verified.2.1

theorem next_head : (run (9977+104) initial).head = ⟨(-17,8),3,694⟩ := by
  rw [show 9977+104 = 9976+105 from rfl,Tail.run_add 9976 105,intro_eq,Data.state_eq]
  exact verified.2.2.1

private theorem motion_step (s t : State) (read : bit s = bit t)
    (pos : t.head.pos = pushPoint s.head.pos) (dir : t.head.dir = s.head.dir) :
    (step t).head.pos = pushPoint (step s).head.pos ∧
    (step t).head.dir = (step s).head.dir := by
  have same : black t = black s := by
    cases a : black s <;> cases b : black t <;> simp [bit,a,b] at *
  have slide (q : Point) (d : Nat) :
      advance (pushPoint q) d = pushPoint (advance q d) := by
    unfold advance
    split <;> simp [pushPoint] <;> omega
  simp only [step,nextHead,same,pos,dir,slide,and_self]

/-- Position and orientation translate from the first phase onward.
The history register still contains earlier reads at the initial phase. -/
theorem displacement (i : Nat) (hi : 9977 ≤ i) :
    (run (i+104) initial).head.pos = pushPoint (run i initial).head.pos ∧
    (run (i+104) initial).head.dir = (run i initial).head.dir := by
  obtain ⟨t,rfl⟩ := Nat.exists_eq_add_of_le hi
  clear hi
  induction t with
  | zero =>
    rw [Nat.add_zero,entry_head,next_head]
    decide
  | succ t ih =>
    rw [← Nat.add_assoc 9977 t 1,show 9977+t+1+104 = 9977+t+104+1 by omega,
      Windows.run_last initial (9977+t+104),Windows.run_last initial (9977+t)]
    exact motion_step (run (9977+t) initial) (run (9977+t+104) initial)
      (standard_period standard (9977+t) (by omega)) ih.1 ih.2

theorem milestones (k : Nat) :
    (run (9977+104*k) initial).head.pos = (-15-2*(k:Int),10-2*(k:Int)) ∧
    (run (9977+104*k) initial).head.dir = 3 := by
  induction k with
  | zero => simp [entry_head]
  | succ k ih =>
    have move := displacement (9977+104*k) (by omega)
    rw [Nat.mul_succ,← Nat.add_assoc,move.1,move.2,ih.1,ih.2]
    refine ⟨?_,rfl⟩
    apply Prod.ext <;> simp only [pushPoint] <;> omega

private theorem score_cost (f : Nat → Nat) (m : Nat) :
    score (fee f) m empty 0 = cost f m initial := by
  rw [score_spec,view_empty,Nat.zero_add]
  generalize initial = s
  induction m generalizing s with
  | zero => rfl
  | succ m ih => rw [weight,cost,ih]

/-- The general factor dictionary at length ten agrees with badStarts. -/
theorem defects_ten (s : State) (N : Nat) :
    Motif.defects s 10 N = (badStarts s N).length := by
  have eq : Motif.missing s 10 = fun i => !(dictionary.contains (read10 s i)) := by
    funext i
    rw [Bool.eq_iff_iff,Motif.missing_iff,← read10_mem_iff]
    simp
  rw [Motif.defects,badStarts,eq]

theorem n10 (N : Nat) (h : 9977 ≤ N) : Motif.defects initial 10 N = 4542 := by
  rw [Motif.defects_stable _ _ _ _ standard h,defects_ten,← cost_eq_windows _ _ rfl,
    ← score_cost]
  exact verified.2.2.2.1

theorem n5 (N : Nat) (h : 9977 ≤ N) : Motif.defects initial 5 N = 199 := by
  rw [Motif.defects_stable _ _ _ _ standard h,Motif.five_exact,← Motif.cost_count _ _ rfl,
    ← score_cost]
  exact verified.2.2.2.2

theorem total10 : TotalDefects initial 4542 := by
  refine ⟨9977,fun n h => ?_⟩
  rw [← defects_ten]
  exact n10 n h

theorem total5 : Motif.Total initial 199 := by
  refine ⟨9977,fun n h => ?_⟩
  rw [← Motif.five_exact]
  exact n5 n h

end Langton.Blank
