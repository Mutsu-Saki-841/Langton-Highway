import JointCoverage
import JointRuns
import JointExampleKernel

/-! Six ordinary witnesses with fixed cost and growing delay.
    Each selected run receives at least 104 starts per copied strip. -/

namespace Langton.Exclusion.Radius.Joint
open Driver Factor Motif

def Witnesses := ∀ i : Fin 6, rootTest i = true

theorem dimensions (i : Fin 6) :
    anchored (decoded (mask i)) ∧ radius (anchor i) ≤ 147 ∧
    (labels i).Nodup ∧ (labels i).length = i.val + 1 ∧ 0 < cut i := by
  revert i
  decide +kernel

theorem ordered (i : Fin 6) :
    cost i = ([199,227,333,522,1419,3823][i.val]?).getD 0 := by
  revert i
  decide +kernel

theorem shifted_bound (p : Site) (k : Nat) : radius (later p k) ≤ radius p + 2*k := by
  simp only [later,radius]
  omega

def crowd (i : Fin 6) (k : Nat) := boardAt (decoded (mask i)) (later (anchor i) k)

theorem places (i : Fin 6) (k : Nat) :
    Placement (147+2*k) (decoded (mask i)) (later (anchor i) k) :=
  ⟨decoded_ok (dimensions i).1,Nat.le_trans (shifted_bound ..)
    (Nat.add_le_add_right (dimensions i).2.1 _)⟩

theorem end_hist {c s n w} (book : @Driver.Checked full 1 c (seed s) n w)
    (hc : 0 < c) (empty : deep (c+4) s) (join : joined w)
    (stop : lowEnd c w ∨ high 1 c w) (k : Nat) :
    reg 104 test104 (Sensor.shiftSeed k (seed s)) (n+k*w.copied.length) = w.job.hist := by
  letI := Factor.full
  have path := book.sheet
  have sync := crossed (path.left.symm.trans ((beq_iff_eq.mp join).trans path.right))
  have initial : low c (seed s).head = true := decide_eq_true hc
  have white := deep_white empty (Int.le_refl _)
  rcases stop with left | right
  · have ending : low c (Sensor.run n (seed s)).head = true := by
      rw [path.run]; exact left
    have fin := (Sensor.pump id c n (seed s) initial ending white sync k).1
    rw [path.run,show Sensor.stripSteps c n (seed s) = w.copied.length from book.steps] at fin
    exact congrArg Head.hist fin.1
  · have ending : low (c+4) (Sensor.run n (seed s)).head = false := by
      rw [path.run]; exact decide_eq_false (Int.not_lt_of_ge (of_decide_eq_true right))
    have fin := (Sensor.pumpRight id 1 c n (seed s) (by decide) initial ending white sync k).1
    rw [path.run,book.steps,Nat.mul_one] at fin
    exact congrArg Head.hist fin.1

theorem crowd_sound (ok : Witnesses) (i : Fin 6) (k : Nat) :
    Count 5 (crowd i k) (cost i) ∧
      ∀ r v, Count r (crowd i k) v → (i.val+1)*min (r-104) (104*k) ≤ v := by
  letI := Factor.full
  have test := ok i
  simp only [rootTest,Bool.and_eq_true,Bool.or_eq_true,Option.any_eq_true,beq_iff_eq] at test
  obtain ⟨⟨⟨empty,z,got,fee⟩,bridge⟩,w,run,⟨join,stop⟩,labels_ok⟩ := test
  rw [crowd,boardAt,shift_seed]
  constructor
  · obtain ⟨_,_,_,_,paid⟩ :=
      Radius.tryBoard_sound (j:=1) Fast.virgin (by decide) (by decide) got
    have f := count_at paid.standard 5
    rw [paid.five,fee] at f
    exact (bridge_sound f bridge k).2
  intro r v obs
  have book := execute_sound (d:=1) (c:=cut i) (n:=clock i+104) (s:=root i) (z:=w) run
  obtain ⟨_,_,distinct,len,pos⟩ := dimensions i
  rw [←len]
  let n := clock i + 1 + k*w.copied.length
  refine profile_lower (n:=n) rfl distinct ?_ obs
  intro a mem
  have tag := List.all_eq_true.mp labels_ok a mem
  rw [Bool.and_eq_true,bne_iff_ne,decide_eq_true_eq] at tag
  constructor
  · unfold serial
    rw [show n-1+104=clock i+104+k*w.copied.length by unfold n; omega]
    exact (congrArg (Factor.marked WSize) (end_hist book pos empty join stop k)) ▸ tag.1
  · have bound : Sensor.cost (tagBill a) (clock i+104+k*w.copied.length)
          (Sensor.shiftSeed k (seed (root i))) =
          total (tagBill a) w.full + k*total (tagBill a) w.copied := by
      rcases stop with h|h
      · exact book.left pos empty join h _ _
      · simpa only [Nat.mul_one] using book.right (by decide) pos empty join h (tagBill a) k
    rw [show clock i+104+k*w.copied.length=n+103 by unfold n; omega,
      tag_exact (s:=Sensor.shiftSeed k (seed (root i))) rfl a n] at bound
    have big := Nat.mul_le_mul_left k tag.2
    rw [Nat.mul_comm k 104] at big
    exact Nat.le_trans big (Nat.le_trans (Nat.le_add_left _ _) (Nat.le_of_eq bound.symm))

theorem free (ok : cheap) : Placement 0 (decoded 0x21EF) (0,0) ∧
    Count 5 (boardAt (decoded 0x21EF) (0,0)) 0 := by
  refine ⟨⟨decoded_ok (by decide),by decide⟩,?_⟩
  simp only [cheap,Option.any_eq_true,beq_iff_eq] at ok
  obtain ⟨z,got,bill⟩ := ok
  obtain ⟨_,_,_,_,paid⟩ :=
    Radius.tryBoard_sound (j:=1) Fast.virgin (by decide) (by decide) got
  have cost := count_at paid.standard 5
  rwa [paid.five,bill] at cost

end Langton.Exclusion.Radius.Joint
