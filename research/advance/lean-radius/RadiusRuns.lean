import RadiusFees

/-! A run label changes on entry into a maximal string of good
    104-windows. Each individual label therefore occupies one interval
    of good starts (possibly empty). -/

namespace Langton.Exclusion.Radius.Factor
open Motif

abbrev full := codec 104 test104
abbrev WSize : Nat := 2^104

def serial (s : State) (i : Nat) := marked WSize (reg 104 test104 s (i+104))

def classAt (s : State) (a i : Nat) : Bool :=
  !missing s 104 i && serial s i == a

theorem active_advance (size : Nat) (test : Nat → Bool) (u : Nat) :
    active size test (advanceRaw size test u) = active size test u := by
  by_cases h : u < size
  · rw [advanceRaw,if_pos h]
  · have le := Nat.le_of_not_gt h
    simp only [active,residue,decide_eq_true (enough test le),decide_eq_true le]

theorem active_reg (s : State) (initial : s.head.hist = 1) (i : Nat) :
    active WSize test104 (reg 104 test104 s (i+104)) = !missing s 104 i := by
  have hi : WSize ≤ reg 104 test104 s (i+104) := by
    have z := (top (w:=104) test104 s initial (i+104)).1
    rw [Nat.min_eq_right (by omega)] at z
    exact z
  rw [active,decide_eq_true hi,Bool.true_and]
  unfold WSize
  rw [word]
  exact membership dictionary104 s i

theorem tag_exact {s : State} (initial : s.head.hist = 1) (a e : Nat) :
    @Sensor.cost full (tagBill a) (e+103) s = amount (classAt s a) e := by
  apply exact (w:=104) (by decide) test104 initial
  · intro u early
    unfold tagBill labelFee active
    simp [Nat.not_le_of_gt early]
  · intro i
    change labelFee WSize test104 a (raw 104 test104 s (i+103)) = _
    rw [labelFee,←active_advance,←reg_step,show i+103+1=i+104 by omega,active_reg _ initial]
    rfl

theorem serial_step (s : State) (initial : s.head.hist = 1) (i : Nat) :
    serial s (i+1) =
      serial s i + if !missing s 104 (i+1) && missing s 104 i then 1 else 0 := by
  let h := reg 104 test104 s (i+104)
  let u := raw 104 test104 s (i+104)
  have high : WSize ≤ h := by
    have z := (top (w:=104) test104 s initial (i+104)).1
    rw [Nat.min_eq_right (by omega)] at z
    exact z
  have half : u/2 = h := raw_half ..
  have used : ¬u < WSize := by omega
  have prev : active WSize test104 h = !missing s 104 i := active_reg _ initial _
  have now : active WSize test104 u = !missing s 104 (i+1) := by
    rw [←active_advance]
    unfold u WSize
    rw [←reg_step,show i+104+1=i+1+104 by omega]
    exact active_reg _ initial _
  rw [serial,show i+1+104=i+104+1 by omega,reg_step]
  change marked WSize (advanceRaw WSize test104 u) = marked WSize h + _
  rw [marked,marked,advanceRaw,if_neg used]
  simp only [half,prev,now,Bool.not_not]
  have small := Nat.mod_lt u (show 0 < WSize by decide)
  rw [Nat.max_eq_right (show 1 ≤ h/WSize by unfold WSize at *; omega)]
  generalize (if !missing s 104 (i+1) && missing s 104 i then 1 else 0 : Nat) = z
  unfold WSize at *
  omega

theorem serial_mono (s : State) (initial : s.head.hist = 1) {i j : Nat} (le : i ≤ j) :
    serial s i ≤ serial s j := by
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le le
  clear le
  induction d with
  | zero => exact Nat.le_refl _
  | succ d ih => rw [←Nat.add_assoc,serial_step _ initial (i+d)]; omega

theorem class_interval (s : State) (initial : s.head.hist = 1) (a : Nat) :
    Interval (classAt s a) := by
  have back (i d : Nat) (p : serial s i = a) (q : classAt s a (i+d)) :
      classAt s a i := by
    induction d with
    | zero => exact q
    | succ d ih =>
      apply ih
      rw [←Nat.add_assoc] at q
      simp only [classAt,Bool.and_eq_true,Bool.not_eq_true',beq_iff_eq] at q ⊢
      have lower := serial_mono s initial (show i ≤ i+d by omega)
      have step := serial_step s initial (i+d)
      cases h : missing s 104 (i+d) <;> simp [q.1,h] at step ⊢ <;> omega
  intro i j k ij jk first last
  have a₁ := serial_mono s initial ij
  have a₂ := serial_mono s initial jk
  have l : serial s i = a := beq_iff_eq.mp (Bool.and_eq_true _ _ |>.mp first).2
  have r : serial s k = a := beq_iff_eq.mp (Bool.and_eq_true _ _ |>.mp last).2
  apply back j (k-j) (by omega)
  rwa [Nat.add_sub_of_le jk]

end Langton.Exclusion.Radius.Factor
