import PlusDirect

/-! A flagged long run need not be legal at every window length.
    The bound below uses up to six recorded labels up to the linear
    cutoff 52ρ, and total elapsed time beyond it. -/

namespace Langton.Exclusion.Radius.Plus
attribute [local instance] ordinary
open Motif

def SafeRay (t : State) (p : Site) : Prop :=
  ∀ k, Room (Sensor.shiftSeed k t) (later p k)

theorem copied_barrier {p : Site} {t : State} {n a k z : Nat}
    (ok : bounds p n a z) (h : guard p n)
    (std : StandardFrom t (n+k*a))
    (cost : ∀ r, 21 ≤ r → defects t r (n+k*a) ≤ n+z*(r-20)) :
    Barrier t (later p k) := by
  obtain ⟨x,y,_,_,speed,_,size,split,_⟩ := of_decide_eq_true ok
  have base := of_decide_eq_true h
  intro r lo u cnt
  rw [cnt.eq std,anchor_step x y]
  by_cases small : r ≤ 52*(radius p + 2*k)
  · rw [Nat.min_eq_left small]
    have le := cost r (by omega)
    rcases split with few | low
    · have upper := Nat.mul_le_mul_right (r-20) few
      omega
    · have upper := Nat.mul_le_mul_right (r-20) size
      omega
  · rw [Nat.min_eq_right (by omega : 52*(radius p + 2*k) ≤ r)]
    have dt := Nat.mul_le_mul_left k speed
    have short := length_le t r (n+k*a)
    omega

theorem ray_bound {p : Site} {s : Shape} {c : Int} {n a : Nat} {j : Job}
    {tags : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (short : Ready (seed s) p) (t : Tagged c (seed s) n [] j a tags)
    (done : terminal c j) (agree : j.lowLog = j.highLog) (h : bounds p n a tags.length)
    (g : guard p n) : SafeRay (seed s) p := by
  have late := (of_decide_eq_true h).2.2.1
  have base := (repeated cp init t done agree 0).stop
  rw [Sensor.Seam.zero_seed,Nat.zero_mul,Nat.add_zero] at base
  intro k
  have step := repeated cp init t done agree k
  refine ⟨?_,copied_barrier h g step.stop.read.standard
    (fun r hr => step.long (show 1 < 1048576 by decide) (by omega) hr)⟩
  intro r lo hi f u five bill
  have prev {w v : Nat} (b : Count w (Sensor.shiftSeed k (seed s)) v) (hw : w ≤ 21) :
      Count w (seed s) v := by
    rw [b.eq step.stop.read.standard,
      step.short base (show 1 < 1048576 by decide) (show 1 < 1048576 by decide)
        late (by omega) hw]
    exact count_at base.read.standard _
  exact short.1 r lo hi f u (prev five (by decide)) (prev bill (by omega))

theorem scan_sound {p : Site} {s : Shape} {c : Int} {n k a : Nat} {j : Job}
    {tags : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (short : Ready (seed s) p) (t : Tagged c (seed s) n [] j a tags)
    (clock : n+k = cap) (done : scan p c k a tags j) : SafeRay (seed s) p := by
  induction k generalizing j n a tags with
  | zero => contradiction
  | succ k ih =>
    rw [scan] at done
    split at done
    · rename_i good
      simp only [Bool.and_eq_true,beq_iff_eq,show cap-(k+1) = n by omega] at done
      exact ray_bound cp init short t good done.1.1 done.1.2 done.2
    · obtain ⟨ok,more⟩ := Bool.and_eq_true _ _ |>.mp done
      exact ih (t.next ok rfl) (by omega) more

theorem bridge_sound {p : Site} {s : Shape} (short : Ready (seed s) p)
    (done : bridge p s) : SafeRay (seed s) p := by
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
    Room (seed (translates s (later p k))) (later p k) := by
  induction i generalizing p k with
  | zero => contradiction
  | succ i ih =>
    simp only [along,Bool.and_eq_true,Bool.or_eq_true] at h
    have d := single_sound h.1
    rcases h.2 with terminal | next
    · rw [shift_seed]
      exact bridge_sound d terminal k
    · cases k with
      | zero => rw [show later p 0 = p by simp [later]]; exact d.room
      | succ k => rw [←later_add]; exact ih next k

end Langton.Exclusion.Radius.Plus
