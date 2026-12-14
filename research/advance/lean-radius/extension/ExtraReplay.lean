import ExtraKernel
import PlusBudget

/-! Eager charging for the first location on a ray is followed by a
    geometric strip replay. For each location further down the ray, the
    same two counts determine the strict comparison. -/

namespace Langton.Exclusion.Radius.Extension
attribute [local instance] ordinary
open Fast Motif

def Strict (t : State) : Prop :=
  (∃ n, StandardFrom t n) ∧
  ∀ r, 6 ≤ r → r ≤ 10 → ∀ f u, Count 5 t f → Count r t u → u < limit r f

theorem test_ok {t : State} {z : Plus.Receipt} (stopped : Cost.Stop t z.e)
    (fees : Plus.Billing t z.e z.f z.g z.i z.j z.l z.v)
    (done : test z) : Strict t := by
  simp only [test,Bool.and_eq_true,List.all_eq_true,decide_eq_true_eq] at done
  refine ⟨⟨_,stopped.read.standard⟩,?_⟩
  intro r lo hi f u a b
  rw [a.eq stopped.read.standard,b.eq stopped.read.standard,
    Plus.receipt (z:=z) stopped fees done.1 (by decide : 5 ≤ 5) (by decide),
    Plus.receipt (z:=z) stopped fees done.1 (by omega : 5 ≤ r) hi]
  apply done.2
  simp only [List.mem_cons,List.not_mem_nil]
  omega

theorem single_sound {s : Shape} (ok : single s) : Strict (seed s) := by
  simp only [single,Option.any_eq_true] at ok
  obtain ⟨z,found,test⟩ := ok
  obtain ⟨_,stop,paid⟩ := Plus.tryBoard_sound (j:=1) virgin (by decide) (by decide) found
  exact test_ok (z:=z) stop paid test

theorem batch_sound {s : Shape} {ps : List Site} {j : Nat} {a : ByteArray}
    (safe : Safe a (j-1)) (low : 1 ≤ j) (high : j ≤ 255)
    (done : batch s ps j a) : ∀ p ∈ ps, Strict (boardAt s p) := by
  induction ps generalizing j a with
  | nil => simp
  | cons p ps ih =>
    rw [batch] at done
    split at done
    · contradiction
    · rename_i z found
      obtain ⟨next,stop,fees⟩ := Plus.tryBoard_sound safe low high found
      obtain ⟨ok,rest⟩ := (Bool.and_eq_true _ _).mp done
      intro q hq
      rcases List.mem_cons.mp hq with rfl | hq
      · exact test_ok (z:=z) stop fees ok
      · split at rest
        · exact ih (j:=1) virgin (by decide) (by decide) rest q hq
        · exact ih (j:=j+1) next (by omega) (by omega) rest q hq

theorem near_sound {s : Shape} (done : near s) :
    ∀ p ∈ direct s, Strict (boardAt s p) :=
  batch_sound (j:=1) virgin (by decide) (by decide) done

def SafeRay (t : State) : Prop := ∀ k, Strict (Sensor.shiftSeed k t)

theorem ray_bound {s : Shape} {c : Int} {n a : Nat} {j : Job}
    {tags : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (short : Strict (seed s)) (t : Tagged c (seed s) n [] j a tags)
    (done : terminal c j) (agree : j.lowLog = j.highLog) (late : 20 ≤ n) :
    SafeRay (seed s) := by
  have base := (repeated cp init t done agree 0).stop
  rw [Sensor.Seam.zero_seed,Nat.zero_mul,Nat.add_zero] at base
  intro k
  have step := repeated cp init t done agree k
  refine ⟨⟨_,step.stop.read.standard⟩,?_⟩
  intro r lo hi f u five bill
  have prev {w v : Nat} (b : Count w (Sensor.shiftSeed k (seed s)) v) (hw : w ≤ 21) :
      Count w (seed s) v := by
    rw [b.eq step.stop.read.standard,
      step.short base (show 1 < 1048576 by decide) (show 1 < 1048576 by decide)
        late (by omega) hw]
    exact count_at base.read.standard _
  exact short.2 r lo hi f u (prev five (by decide)) (prev bill (by omega))

theorem scan_sound {s : Shape} {c : Int} {n k a : Nat} {j : Job}
    {tags : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (short : Strict (seed s)) (t : Tagged c (seed s) n [] j a tags)
    (clock : n+k = cap) (done : scan c k j) : SafeRay (seed s) := by
  induction k generalizing j n a tags with
  | zero => contradiction
  | succ k ih =>
    rw [scan] at done
    split at done
    · rename_i good
      simp only [Bool.and_eq_true,beq_iff_eq,show cap-(k+1) = n by omega,
                 decide_eq_true_eq] at done
      exact ray_bound cp init short t good done.1 done.2
    · obtain ⟨ok,more⟩ := Bool.and_eq_true _ _ |>.mp done
      exact ih (t.next ok rfl) (by omega) more

theorem bridge_sound {s : Shape} (short : Strict (seed s))
    (done : bridge s) : SafeRay (seed s) := by
  simp only [bridge,Bool.and_eq_true,Bool.or_eq_true,List.any_eq_true] at done
  obtain ⟨fit,normal|⟨c,_,alt⟩⟩ := done
  · unfold primary at normal
    obtain ⟨deeper,checked⟩ := Bool.and_eq_true _ _ |>.mp normal
    cases w : common with
    | none => rw [w] at checked; contradiction
    | some z =>
      obtain ⟨j,a,tags⟩ := z
      rw [w] at checked
      have t : Tagged 22 (seed s) preSteps s j a tags := by
        simpa only [Nat.zero_add] using
          prepared (k:=preSteps) deeper (begin_tagged 22 s) w
      have hi : deep (22+4) s = true := by
        refine List.all_eq_true.mpr ?_
        intro q hq
        exact decide_eq_true (Int.le_trans (by decide : (22:Int)+4 ≤ 256)
          (of_decide_eq_true (List.all_eq_true.mp deeper q hq)))
      exact scan_sound (by decide) hi short (t.laid fit) (by decide) checked
  · simp only [alternate,Bool.and_eq_true,decide_eq_true_eq] at alt
    exact scan_sound alt.1.1 alt.1.2 short ((begin_tagged c s).laid fit) (by omega) alt.2

theorem along_sound {s : Shape} {i : Nat} {p : Site} (h : along s i p) (k : Nat) :
    Strict (boardAt s (later p k)) := by
  induction i generalizing p k with
  | zero => contradiction
  | succ i ih =>
    simp only [along,Bool.and_eq_true,Bool.or_eq_true] at h
    have d := single_sound h.1
    rcases h.2 with terminal | next
    · rw [boardAt,shift_seed]
      exact bridge_sound d terminal k
    · cases k with
      | zero => rw [show later p 0 = p by simp [later]]; exact d
      | succ k => rw [←later_add]; exact ih next k

end Langton.Exclusion.Radius.Extension
