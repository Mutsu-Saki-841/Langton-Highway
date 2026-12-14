import CornerKernel
import PlusCoverage

/-! Every successful bridge preserves the entire vector of six
    short-window charges, at every nonnegative translation index. -/

namespace Langton.Exclusion.Radius.Joint.Corner
attribute [local instance] ordinary
open Motif

def Fixed (t : State) (p : Site) : Prop :=
  p.1 ≤ 0 ∧ p.2 ≤ 0 ∧
  ∀ k r v, 5 ≤ r → r ≤ 10 →
    (Count r (Sensor.shiftSeed k t) v ↔ Count r t v)

theorem ray_bound {p : Site} {s : Shape} {c : Int} {n a : Nat} {j : Job}
    {tags : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (t : Tagged c (seed s) n [] j a tags)
    (done : terminal c j) (agree : j.lowLog = j.highLog) (h : bounds p n a tags.length) :
    Fixed (seed s) p := by
  obtain ⟨x,y,late,_⟩ := of_decide_eq_true h
  have base := (repeated cp init t done agree 0).stop
  rw [Sensor.Seam.zero_seed,Nat.zero_mul,Nat.add_zero] at base
  refine ⟨x,y,?_⟩
  intro k r v lo hi
  have step := repeated cp init t done agree k
  have eq := step.short base (show 1 < 1048576 by decide) (show 1 < 1048576 by decide)
      late (show 20 ≤ n+k*a by omega) (show r ≤ 21 by omega)
  constructor
  · intro obs
    rw [obs.eq step.stop.read.standard,eq]
    exact count_at base.read.standard _
  · intro obs
    rw [obs.eq base.read.standard,←eq]
    exact count_at step.stop.read.standard _

theorem scan_sound {p : Site} {s : Shape} {c : Int} {n k a : Nat} {j : Job}
    {tags : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (t : Tagged c (seed s) n [] j a tags)
    (clock : n+k = cap) (done : scan p c k a tags j) : Fixed (seed s) p := by
  induction k generalizing j n a tags with
  | zero => contradiction
  | succ k ih =>
    rw [scan] at done
    split at done
    · rename_i good
      simp only [Bool.and_eq_true,beq_iff_eq,show cap-(k+1) = n by omega] at done
      exact ray_bound cp init t good done.1 done.2
    · obtain ⟨ok,more⟩ := Bool.and_eq_true _ _ |>.mp done
      exact ih (t.next ok rfl) (by omega) more

theorem bridge_sound {p : Site} {s : Shape} (done : bridge p s) : Fixed (seed s) p := by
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
      exact scan_sound (by decide) hi (t.laid fit) (by decide) checked
  · simp only [alternate,Bool.and_eq_true,decide_eq_true_eq] at alt
    exact scan_sound alt.1.1 alt.1.2 ((begin_tagged c s).laid fit) (by omega) alt.2

theorem fixed_board {s p} (test : Radius.bridge p (translates s p))
    (k : Nat) {r u} (lo : 5 ≤ r) (hi : r ≤ 10) :
    Count r (boardAt s (later p k)) u ↔ Count r (boardAt s p) u := by
  rw [boardAt,shift_seed]
  exact (bridge_sound test).2.2 k _ _ lo hi

end Langton.Exclusion.Radius.Joint.Corner
