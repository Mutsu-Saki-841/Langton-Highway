import JointCurvesKernel
import JointClasses
import JointWitness

/-! For the five- and six-class witness, synchronize a phase-zero
    cut and the next 103 steps under the same copy number. -/

namespace Langton.Exclusion.Radius.Joint.Curves
open Driver Factor Motif

def Certified : Prop := (∀ i, endTest i = true) ∧ (∀ i, billTest i = true)

theorem into_tail {c s n w} (book : @Driver.Checked full 1 c (seed s) n w)
    (hc : 0 < c) (empty : deep (c+4) s) (join : joined w)
    (stop : onLeft c w.job ∨ onRight c w.job)
    (good : ready w.job.a w.job.x w.job.y w.job.dir) (k : Nat) :
    StandardFrom (Sensor.shiftSeed k (seed s)) (n+k*w.copied.length) := by
  letI := Factor.full
  have path := book.sheet
  have sync := crossed (path.left.symm.trans ((beq_iff_eq.mp join).trans path.right))
  have initial : low c (seed s).head = true := decide_eq_true hc
  have white := deep_white empty (Int.le_refl _)
  have r : Ready (state [] w.job) := by rw [state_nil]; exact ready_sound good _
  have lifted : Ready (Sensor.run (n+k*w.copied.length) (Sensor.shiftSeed k (seed s))) := by
    rcases stop with left|right
    · have ending : low c (Sensor.run n (seed s)).head = true := by
        rw [path.run]; exact decide_eq_true ((of_decide_eq_true (Bool.and_eq_true _ _ |>.mp left).1).1)
      have fin := (Sensor.pump id c n (seed s) initial ending white sync k).1
      rw [path.run,show Sensor.stripSteps c n (seed s) = w.copied.length from book.steps] at fin
      exact transfer_left left fin r
    · have ending : low (c+4) (Sensor.run n (seed s)).head = false := by
        rw [path.run]; exact decide_eq_false (Int.not_lt_of_ge
          ((of_decide_eq_true (Bool.and_eq_true _ _ |>.mp right).1).1))
      have fin := (Sensor.pumpRight id 1 c n (seed s) (by decide) initial ending white sync k).1
      rw [path.run,book.steps,Nat.mul_one] at fin
      exact drop_pull (transfer_right right fin r)
  apply FixedFrom.standard
  apply fixed_of_ready
  have eq := alike (Sensor.shiftSeed k (seed s)) (n+k*w.copied.length)
  unfold Ready at *
  rw [eq.1,eq.2.1,eq.2.2] at lifted
  exact lifted

def time (i : Bool) (k : Nat) := stopTime i + k*steps i

theorem empty (i : Bool) : deep (cut (idx i)+4) (root (idx i)) := by
  cases i <;> decide +kernel

theorem tails (ok : Certified) (i : Bool) (k : Nat) :
    StandardFrom (crowd (idx i) k) (time i k) := by
  letI := Factor.full
  have check := ok.1 i
  simp only [endTest,Option.any_eq_true,Bool.and_eq_true,Bool.or_eq_true,beq_iff_eq] at check
  obtain ⟨w,test,⟨⟨joined,stop⟩,len⟩,good⟩ := check
  have book := execute_sound (s:=root (idx i)) (d:=1) (c:=cut (idx i)) (n:=stopTime i) (z:=w) test
  have tail := into_tail book (dimensions _).2.2.2.2 (empty i) joined stop good k
  rw [crowd,boardAt,shift_seed,time,←len]
  exact tail

structure Measurements (i : Bool) (k : Nat) : Prop where
  last : classAt (crowd (idx i) k) (terminalTag i) (time i k-1)
  bad : defects (crowd (idx i) k) 104 (time i k) = lost i
  final : amount (classAt (crowd (idx i) k) (terminalTag i)) (time i k) = extra i
  classes : ∀ a ∈ ids i, amount (classAt (crowd (idx i) k) a) (time i k) = values i k a

theorem measure (ok : Certified) (i : Bool) (k : Nat) : Measurements i k := by
  letI := Factor.full
  have checked := ok.2 i
  simp only [billTest,Bool.and_eq_true,Option.any_eq_true,Bool.or_eq_true,beq_iff_eq] at checked
  obtain ⟨w,test,⟨⟨⟨⟨⟨⟨⟨⟨join,stop⟩,len⟩,active⟩,serial⟩,base⟩,step⟩,tail⟩,fixed⟩,values_ok⟩ :=
    checked
  have book := execute_sound (s:=root (idx i)) (n:=stopTime i+103) (d:=1) (c:=cut (idx i))
    (z:=w) test
  have pos := (dimensions (idx i)).2.2.2.2
  have sync : stopTime i+103+k*w.copied.length = time i k+103 := by rw [len,time]; omega
  have run (f : Nat → Nat) : Sensor.cost f (time i k+103) (crowd (idx i) k) =
      total f w.full + k*total f w.copied := by
    rw [←sync,crowd,boardAt,shift_seed]
    rcases stop with low|high
    · exact book.left pos (empty i) join low f k
    · simpa only [Nat.mul_one] using book.right (by decide) pos (empty i) join high f k
  have counts (a : Nat) : amount (classAt (crowd (idx i) k) a) (time i k) =
      total (tagBill a) w.full + k*total (tagBill a) w.copied :=
    (tag_exact (s:=crowd (idx i) k) rfl a (time i k)).symm.trans (run (tagBill a))
  constructor
  · have positive : 0 < time i k := by
      have lo : 0 < stopTime i := by cases i <;> decide
      unfold time; omega
    have regEq : reg 104 test104 (crowd (idx i) k) (time i k-1+104) = w.job.hist := by
      rw [show time i k-1+104=time i k+103 by omega,←sync,crowd,boardAt,shift_seed]
      exact end_hist book pos (empty i) join stop k
    rw [classAt,←active_reg _ (show (crowd (idx i) k).head.hist = 1 from rfl),
      Factor.serial,regEq,Bool.and_eq_true,beq_iff_eq]
    exact ⟨active,serial⟩
  · change total (longBill 104) w.full = lost i at base
    change total (longBill 104) w.copied = 0 at step
    have h := run (longBill 104)
    rw [base,step,Nat.mul_zero,Nat.add_zero] at h
    exact (bill_exact (w:=104) (by decide) test104 dictionary104
      (s:=crowd (idx i) k) rfl (by decide : 104 ≤ 104) (time i k)).symm.trans h
  · rw [counts,tail,fixed,Nat.mul_zero,Nat.add_zero]
  · intro a mem
    have h := List.all_eq_true.mp values_ok a mem
    rw [Bool.and_eq_true,beq_iff_eq,beq_iff_eq] at h
    rw [counts,h.1,h.2,values]

end Langton.Exclusion.Radius.Joint.Curves
