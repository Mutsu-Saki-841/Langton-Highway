import NineEntryRoad

/-! Identify the exact onset and every bad nine-start in the family.
The last seven bits of the switch already belong to the new road. -/
namespace Langton.Nine
open Entry Windows Guard
set_option maxRecDepth 60000
set_option maxHeartbeats 100000000

abbrev Slide (s : State) (n : Nat) := Complete s (copies standard104 n ++ switch14) 0

variable {s : State} {n i : Nat}

theorem standardHead (h : Recurs s 0) : see 11 s = stdWord 0 11 :=
  (see_std _ _ _).mpr (fun j _ => h j)

theorem Slide.head (a : Slide s n) : see 11 s = stdWord 0 11 := by
  cases n with
  | zero =>
    have w : Block s switch14 := a.1
    rw [← seeTake s 11 switch14.length (by decide),w]
    decide
  | succ n =>
    rw [Slide,copies,List.append_assoc,completeAppend] at a
    rw [← seeTake s 11 standard104.length (by decide),a.1]
    decide

theorem prefixView {u : Word} (a : Block s u)
    (next : see 11 (run u.length s) = stdWord 0 11)
    (hi : i < u.length) {r : Nat} (hr : r ≤ 12) :
    see r (run i s) = ((u++stdWord 0 11).drop i).take r := by
  have start : see 11 (run u.length s) = (stdWord 0 11).take 11 := by rw [next]; decide
  rw [← seeTake _ r 12 hr,alongBridge a start i hi,List.take_take,Nat.min_eq_left hr]

theorem switchStart (h : Complete s switch14 0) : StandardAt s 7 := by
  have cut : switch14.take 7 ++ stdWord 97 7 = switch14 := by decide
  rw [← cut,completeAppend,show (switch14.take 7).length=7 by decide] at h
  obtain ⟨_,w,later⟩ := h
  rw [Block,stdLen,see_std] at w
  rw [stdLen] at later
  refine ⟨97,by decide,?_⟩
  intro j
  by_cases early : j < 7
  · exact w _ early
  · rw [show j=7+(j-7) by omega,read_split,later,
        show 97+(7+(j-7))=0+(j-7)+104 by omega,letter_period]

theorem switchTests : ∀ k : Fin 14,
    window8 (((switch14++stdWord 0 11).drop k).take 8) = true ∧
    gate (((switch14++stdWord 0 11).drop k).take 9) = decide (k.val ≠ 6) := by decide

theorem switchWindows (h : Complete s switch14 0) (i : Nat) :
    atStart (run i s) 8 ∧ (atStart (run i s) 9 ↔ i ≠ 6) := by
  by_cases early : i < 14
  · have small : i < switch14.length := by rwa [show switch14.length=14 by decide]
    rw [← gate8,← gate_iff,prefixView h.1 (standardHead h.2) small (by decide),
        prefixView h.1 (standardHead h.2) small (by decide)]
    obtain ⟨yes,eq⟩ := switchTests ⟨i,early⟩
    have e : gate (((switch14++stdWord 0 11).drop i).take 9) = decide (i ≠ 6) := eq
    rw [e,decide_eq_true_eq]
    exact ⟨yes,Iff.rfl⟩
  · have std := (switchStart h).later (show 7≤i by omega)
    exact ⟨Thirteen.allFactors std 8 0,by
      exact ⟨by intros; omega,fun _ => Thirteen.allFactors std 9 0⟩⟩

theorem beforeSwitch (u : Block s standard104)
    (next : see 11 (run standard104.length s) = stdWord 0 11)
    (hi : i < 104) : atStart (run i s) 9 := by
  have first : see 115 s = stdWord 0 115 := by
    rw [show 115=standard104.length+11 by decide,see_split,u,next]
    decide
  have e := (see_std _ _ _).mp first
  refine ⟨i,hi,?_⟩
  intro j hj
  rw [← read_split]
  simpa only [Nat.zero_add] using (e (i+j) (by omega))

theorem Slide.windows (h : Slide s n) (i : Nat) :
    atStart (run i s) 8 ∧ (atStart (run i s) 9 ↔ i ≠ 104*n+6) := by
  induction n generalizing i s with
  | zero => exact switchWindows h i
  | succ n ih =>
    rw [Slide,copies,List.append_assoc,completeAppend] at h
    by_cases early : i < 104
    · have good := beforeSwitch h.1 (Slide.head h.2) early
      exact ⟨shorter good (by decide),⟨by intros; omega,fun _ => good⟩⟩
    · have next := ih h.2 (i-104)
      rw [← run_split,show standard104.length+(i-104)=i by
        rw [show standard104.length=104 by decide]; omega] at next
      exact ⟨next.1,next.2.trans (by omega)⟩

theorem familyParts (n : Nat) :
    Block (sixteen n) first71 ∧ Slide (run first71.length (sixteen n)) n := by
  have whole := sixteenWord n
  rw [List.append_assoc,completeAppend] at whole
  exact whole

theorem familySites (n i : Nat) :
    atStart (run i (sixteen n)) 8 ∧ (atStart (run i (sixteen n)) 9 ↔
      i ≠ 41 ∧ i ≠ 49 ∧ i ≠ 54 ∧ i ≠ 77+104*n) := by
  obtain ⟨start,tail⟩ := familyParts n
  by_cases early : i < 71
  · have now : i < first71.length := by rwa [fiveData.1]
    have a := prefixView start tail.head now (show 8 ≤ 12 by decide)
    have b := prefixView start tail.head now (show 9 ≤ 12 by decide)
    rw [← gate8,← gate_iff,a,b]
    have nine : gate (smallWindow i 9) = decide (i ≠ 41 ∧ i ≠ 49 ∧ i ≠ 54) :=
      first9 ⟨i,early⟩
    unfold smallWindow at nine
    rw [nine,decide_eq_true_eq]
    exact ⟨first8 ⟨i,early⟩,by omega⟩
  · have later := tail.windows (i-71)
    rw [← run_split,fiveData.1,show 71+(i-71)=i by omega] at later
    exact ⟨later.1,later.2.trans (by omega)⟩

theorem familyExact (n : Nat) : Exact (sixteen n) (78+104*n) := by
  have h := switchStart (((completeAppend _ _ _ _).mp (sixteenWord n)).2)
  unfold StandardAt at h
  rw [← run_split,List.length_append,copiesLen,fiveData.1,show standard104.length=104 by decide,
      show 71+104*n+7=78+104*n by omega] at h
  refine ⟨h,?_⟩
  intro j early yes
  have now := yes.later (show j ≤ 77+104*n by omega)
  have legal := (familySites n (77+104*n)).2.mp (Thirteen.allFactors now 9 0)
  exact legal.2.2.2 rfl

theorem familyEight (n : Nat) :
    (sixteen n).head=origin ∧ Mass (sixteen n) 16 ∧ Quiet (sixteen n) 8 ∧
    Exact (sixteen n) (78+104*n) :=
  ⟨rfl,sixteenMass n,(quietIff _ _).mpr (fun i => (familySites n i).1),familyExact n⟩

theorem unboundedEight (k : Nat) : ∃ t i, t.head=origin ∧ Mass t 16 ∧
    Quiet t 8 ∧ Exact t i ∧ k<i := by
  obtain ⟨p,m,h,e⟩ := familyEight k
  exact ⟨sixteen k,78+104*k,p,m,h,e,by omega⟩

#print axioms familySites
#print axioms familyEight
#print axioms unboundedEight
end Langton.Nine
