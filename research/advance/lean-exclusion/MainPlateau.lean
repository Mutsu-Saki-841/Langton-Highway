import Main13
import ExCostClock

/-!
Two exact, finite total counts can certify the earliest standard time.
This theorem requires no entry hypothesis and no catalogue restriction.
-/

namespace Langton.Exclusion.Observation
open Thirteen Cost Motif

/-- The number of defects on an increasing set of window starts is
    eventually constant at c. This is a statement about the full trace. -/
def Counted (s : State) (r c : Nat) : Prop :=
  ∃ N, ∀ n, N ≤ n → defects s r n = c

theorem counted_at {s : State} {r i : Nat} (std : StandardFrom s i) :
    Counted s r (defects s r i) :=
  ⟨i,fun _ hn => defects_stable _ _ _ _ std hn⟩

theorem visible (s : State) (i r : Nat) :
    missing s r i = false ↔ Guard.atStart (run i s) r := by
  rw [Bool.eq_false_iff,Ne,missing_iff,Classical.not_not]
  simp only [Guard.atStart,Guard.legal,Windows.reads,← Windows.run_split]

theorem inside {s : State} {i r q j : Nat} (ok : missing s q i = false) (h : j+r ≤ q) :
    missing s r (i+j) = false := by
  obtain ⟨a,_,good⟩ := (visible s i q).mp ok
  apply (visible ..).mpr
  refine ⟨(a+j)%104,by omega,?_⟩
  intro n hn
  rw [Windows.run_split i j,Windows.reads,← Windows.run_split j n,Guard.turnPhase,
    Nat.add_assoc]
  exact good (j+n) (by omega)

theorem shorter {s : State} {i r q : Nat} (ok : missing s q i = false) (h : r ≤ q) :
    missing s r i = false := inside (j:=0) ok (by omega)

theorem nested (s : State) {r q : Nat} (le : r ≤ q) (n : Nat) :
    defects s r n ≤ defects s q n ∧
    (defects s r n = defects s q n → ∀ i, i < n → missing s r i = missing s q i) := by
  induction n with
  | zero => exact ⟨Nat.le_refl _,by intros; omega⟩
  | succ n ih =>
    have step :
        (if missing s r n then 1 else 0 : Nat) ≤ (if missing s q n then 1 else 0 : Nat) ∧
        ((if missing s r n then 1 else 0 : Nat) = (if missing s q n then 1 else 0 : Nat) →
          missing s r n = missing s q n) := by
      have belongs : missing s q n = false → missing s r n = false := fun h => shorter h le
      cases p : missing s r n <;> cases b : missing s q n <;> simp [p,b] at belongs ⊢
    rw [defects_add,defects_add]
    refine ⟨Nat.add_le_add ih.1 step.1,?_⟩
    intro eq i hi
    have a := ih.1
    have b := step.1
    by_cases early : i < n
    · exact ih.2 (by omega) i early
    · obtain rfl : i = n := by omega
      exact step.2 (by omega)

theorem length_le (s : State) (r n : Nat) : defects s r n ≤ n := by
  simpa only [List.length_range] using
    List.length_filter_le (missing s r) (List.range n)

theorem all_bad {s : State} {r n : Nat} (h : ∀ i, i < n → missing s r i = true) :
    defects s r n = n := by
  rw [defects,List.filter_eq_self.mpr (fun i hi => h i (List.mem_range.mp hi)),List.length_range]

theorem Counted.bound {s : State} {p c : Nat} (h : Counted s p c) (i : Nat) :
    defects s p i ≤ c := by
  obtain ⟨N,stable⟩ := h
  rw [← stable (i+N) (by omega)]
  clear stable
  induction N with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    rw [← Nat.add_assoc,defects_add]
    omega

theorem Counted.early {s : State} {p c : Nat} (h : Counted s p c) {i : Nat}
    (std : StandardFrom s i) : c ≤ i := by
  obtain ⟨N,stable⟩ := h
  rw [← stable (i+N) (by omega),defects_stable s p i _ std (by omega)]
  exact length_le _ _ _

theorem forever {s : State} (finite : FiniteInk s) {q : Nat} (long : 13 ≤ q)
    (i : Nat) (good : ∀ j, missing s q (i+j) = false) : StandardFrom s i := by
  have all : ∀ j, Guard.atStart (run j (run i s)) 13 := by
    intro j
    rw [← Windows.run_split]
    exact (visible ..).mp (shorter (good j) long)
  obtain ⟨p,_,eq⟩ := finiteThirteen _ (finiteRun finite i) all
  exact ⟨p,fun j => by rw [Windows.run_split]; exact eq j⟩

/-- A finite total at length fourteen forces eventual standardity
    even for an initially infinite set of black cells. -/
theorem eventually14 {s : State} {c : Nat} (h : Counted s 14 c) :
    ∃ e, StandardFrom s e := by
  obtain ⟨n,stable⟩ := h
  have good : ∀ j, Guard.atStart (run j (run n s)) 14 := by
    intro j
    have a := stable (n+j+1) (by omega)
    rw [defects_add,stable _ (by omega)] at a
    rw [← Windows.run_split,← visible]
    cases w : missing s 14 (n+j)
    · rfl
    · simp [w] at a
  obtain ⟨p,_,eq⟩ := Guard.fromHere _ good
  exact ⟨n,p,fun j => by rw [Windows.run_split]; exact eq j⟩

theorem no_board {a : Nat → Nat} (strict : ∀ r, 12 ≤ r → a r < a (r+1)) :
    ¬∃ s : State, ∀ r, Counted s r (a r) := by
  rintro ⟨s,full⟩
  obtain ⟨e,ok⟩ := eventually14 (full 14)
  have large (k : Nat) : k ≤ a (12+k) := by
    induction k with
    | zero => omega
    | succ k ih =>
      have := strict (12+k) (by omega)
      rw [← Nat.add_assoc]
      omega
  have := (full (12+(e+1))).early ok
  have := large (e+1)
  omega

theorem plateau {s : State} (finite : FiniteInk s)
    {p q c : Nat} (lt : p < q) (long : 13 ≤ q) :
    (Counted s p c ∧ Counted s q c) ↔ First s c ∧ defects s p c = c := by
  constructor
  · rintro ⟨hp,hq⟩
    have matchAt (i : Nat) : missing s p i = missing s q i := by
      obtain ⟨n,a⟩ := hp
      obtain ⟨m,b⟩ := hq
      exact (nested s (Nat.le_of_lt lt) (i+n+m+1)).2
        ((a _ (by omega)).trans (b _ (by omega)).symm) _ (by omega)
    have permanent (i : Nat) (good : missing s p i = false) : StandardFrom s i := by
      apply forever finite long
      intro j
      induction j with
      | zero => exact (matchAt i).symm.trans good
      | succ j ih =>
        rw [← matchAt,← Nat.add_assoc]
        exact inside ih (by omega)
    have bad (i : Nat) (hi : i < c) : missing s p i = true := by
      cases a : missing s p i with
      | false => have := hp.early (permanent i a); omega
      | true => rfl
    have full : defects s p c = c := all_bad bad
    have good : missing s p c = false := by
      have h := hp.bound (c+1)
      rw [defects_add,full] at h
      cases a : missing s p c
      · rfl
      · simp [a] at h; omega
    exact ⟨⟨permanent c good,fun _ std => hp.early std⟩,full⟩
  · rintro ⟨first,full⟩
    have last := (nested s (Nat.le_of_lt lt) c).1
    have cap := length_le s q c
    have hq : defects s q c = c := by omega
    exact ⟨full ▸ counted_at first.1,hq ▸ counted_at first.1⟩

theorem equal_iff {s : State} (finite : FiniteInk s)
    {p q e : Nat} (lt : p < q) (long : 13 ≤ q) (first : First s e) :
    defects s p e = defects s q e ↔ defects s p e = e := by
  constructor
  · intro same
    have left : Counted s p (defects s p e) := counted_at first.1
    have right : Counted s q (defects s p e) := by rw [same]; exact counted_at first.1
    have a := ((plateau finite lt long).mp ⟨left,right⟩).1
    exact Nat.le_antisymm (a.2 _ first.1) (first.2 _ a.1)
  · intro same
    have := (nested s (Nat.le_of_lt lt) e).1
    have := length_le s q e
    omega

theorem growth {s : State} (finite : FiniteInk s) {e : Nat} (first : First s e)
    {r : Nat} (start : 12 ≤ r) (k : Nat) :
    min e (defects s r e + k) ≤ defects s (r+k) e := by
  induction k with
  | zero => exact Nat.min_le_right _ _
  | succ k ih =>
    have order : r+k < r+(k+1) := by omega
    have := (nested s (Nat.le_of_lt order) e).1
    by_cases step : defects s (r+k) e = defects s (r+(k+1)) e
    · have := (equal_iff finite order (by omega) first).mp step
      omega
    · omega

theorem saturates {s : State} (finite : FiniteInk s) {e : Nat} (first : First s e)
    {r q : Nat} (start : 12 ≤ r) (far : r+(e-defects s r e) ≤ q) :
    defects s q e = e := by
  have a := growth finite first start (e-defects s r e)
  have b := (nested s far e).1
  have := length_le s q e
  omega

theorem one_step : First small 1 := by
  refine ⟨⟨0,?_⟩,?_⟩
  · intro i
    rw [Nat.zero_add]
    exact afterOne i
  · intro n h
    cases n with
    | zero => exact False.elim (failsThirteen ((visible ..).mp (clean small 0 h 13 0 (by decide))))
    | succ n => omega

theorem small_zero {r : Nat} (h : r ≤ 12) (n : Nat) :
    defects small r n = 0 := by
  have eq : missing small r = (fun _ => false) := by
    funext i
    exact (visible ..).mpr (Guard.shorter (passesTwelve i) h)
  simp [defects,eq]

/-- The longer length in a fixed pair must be at least thirteen.
    The counterexample also has origin position and heading. -/
theorem exact_boundary (p q : Nat) (lt : p < q) :
    (∀ s : State, FiniteInk s → ∀ c, Counted s p c → Counted s q c → First s c)
      ↔ 13 ≤ q := by
  refine ⟨?_,fun le _ finite _ a b => ((plateau finite lt le).mp ⟨a,b⟩).1⟩
  intro detect
  apply Nat.le_of_not_gt
  intro short
  have h := detect small smallFinite 0 ⟨0,fun n _ => small_zero (by omega) n⟩
    ⟨0,fun n _ => small_zero (by omega) n⟩
  have := one_step.2 _ h.1
  omega

theorem exact_offset (d : Nat) :
    (∀ s : State, FiniteInk s → ∀ e, First s e → defects s (e+d) e = e) ↔ 12 ≤ d := by
  constructor
  · intro detect
    apply Nat.le_of_not_gt
    intro short
    have := detect small smallFinite 1 one_step
    rw [small_zero (by omega)] at this
    contradiction
  · intro large s finite e first
    exact saturates finite first (r:=12) (by decide) (by omega)

end Langton.Exclusion.Observation
