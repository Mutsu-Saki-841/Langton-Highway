import RadiusUniform

/-! A geometric upper envelope for every unflagged ray. The affine
    time comparison starts at q = 35. The bound for a long window
    depends on at most six synchronized labels. -/

namespace Langton.Exclusion.Radius
attribute [local instance] ordinary
open Motif

def Shield (p : Site) (e : Nat) : Prop :=
  ∀ q : Nat, 35 ≤ q → radius p ≤ 183+20*q → e < 180588+6912*q

def Profile (s : State) (e : Nat) : Prop :=
  ∃ n z : Nat, n ≤ cap ∧ z ≤ 6 ∧ (z ≤ 4 ∨ n ≤ 203000) ∧
    (z ≤ 5 ∨ n ≤ 178000) ∧ ∀ r, 21 ≤ r → defects s r e ≤ n+z*(r-20)

def Ordinary (s : State) (p : Site) : Prop :=
  ∃ e, StandardFrom s e ∧ Shield p e ∧ Small s e ∧ Profile s e

def Rays (s : State) (p : Site) : Prop :=
  ∀ k, Ordinary (Sensor.shiftSeed k s) (later p k)

theorem Direct.implies {s} (d : Direct s) (p : Site) : Ordinary s p := by
  obtain ⟨e,bound,std,small⟩ := d
  refine ⟨e,std,?_,small,e,0,bound,by decide,Or.inl (by decide),Or.inl (by decide),?_⟩
  · intro q h _
    unfold cap at bound
    omega
  · intro r _
    simpa using length_le s r e

theorem anchor_step {p : Site} (x : p.1 ≤ 0) (y : p.2 ≤ 0) (k : Nat) :
    radius (later p k) = radius p + 2*k := by
  unfold radius later
  dsimp only
  omega

theorem shield_of_bounds {p : Site} {e a z : Nat} (h : bounds p e a z) (k : Nat) :
    Shield (later p k) (e+k*a) := by
  obtain ⟨x,y,_,_,low,first,_⟩ := of_decide_eq_true h
  intro q hq hp
  rw [anchor_step x y] at hp
  have hi := Nat.mul_le_mul_right a
    (show radius p + 2*k ≤ 883 + 20*(q-35) by omega)
  have margin := Nat.mul_le_mul_left (20*(q-35)) low
  rw [Nat.add_mul,Nat.add_mul,Nat.mul_assoc 2] at hi
  omega

theorem ray_bound {p : Site} {s : Shape} {c : Int} {n a : Nat} {j : Job}
    {tags : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (short : Direct (seed s)) (t : Tagged c (seed s) n [] j a tags)
    (done : terminal c j) (agree : j.lowLog = j.highLog) (h : bounds p n a tags.length) :
    Rays (seed s) p := by
  obtain ⟨_,_,late,small,_,_,u,v,w⟩ := of_decide_eq_true h
  have base := (repeated cp init t done agree 0).stop
  rw [Sensor.Seam.zero_seed,Nat.zero_mul,Nat.add_zero] at base
  intro k
  have step := repeated cp init t done agree k
  refine ⟨n+k*a,step.stop.read.standard,shield_of_bounds h k,?_,n,tags.length,small,u,v,w,?_⟩
  · obtain ⟨e,_,std,exactAt⟩ := short
    intro r lo hi
    rw [step.short base (show 1 < 1048576 by decide) (show 1 < 1048576 by decide)
         late (by omega) hi,stable base.read.standard std]
    exact exactAt r lo hi
  · intro r hr
    exact step.long (show 1 < 1048576 by decide) (by omega) hr

theorem scan_sound {p : Site} {s : Shape} {c : Int} {n k a : Nat} {j : Job}
    {tags : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (short : Direct (seed s)) (t : Tagged c (seed s) n [] j a tags)
    (clock : n+k = cap) (done : scan p c k a tags j) : Rays (seed s) p := by
  induction k generalizing j n a tags with
  | zero => contradiction
  | succ k ih =>
    rw [scan] at done
    split at done
    · rename_i good
      simp only [Bool.and_eq_true,beq_iff_eq,show cap-(k+1) = n by omega] at done
      exact ray_bound cp init short t good done.1 done.2
    · obtain ⟨ok,more⟩ := Bool.and_eq_true _ _ |>.mp done
      exact ih (t.next ok rfl) (by omega) more

theorem bridge_sound {p : Site} {s : Shape} (short : Direct (seed s))
    (done : bridge p s) : Rays (seed s) p := by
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
    Ordinary (seed (translates s (later p k))) (later p k) := by
  induction i generalizing p k with
  | zero => contradiction
  | succ i ih =>
    simp only [along,Bool.and_eq_true,Bool.or_eq_true] at h
    have d := single_sound h.1
    rcases h.2 with terminal | next
    · rw [shift_seed]
      exact bridge_sound d terminal k
    · cases k with
      | zero => rw [show later p 0 = p by simp [later]]; exact d.implies _
      | succ k => rw [←later_add]; exact ih next k

end Langton.Exclusion.Radius
