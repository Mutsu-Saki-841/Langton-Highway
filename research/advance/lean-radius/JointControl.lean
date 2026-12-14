import JointMeter
import JointNear
import PlusCoverage

/-! Three outcomes. A bounded price, a budget large enough for
    the whole radius, or a certified affine envelope in two variables.
    In the last case all copies retain exactly the original N₅. -/

namespace Langton.Exclusion.Radius.Joint
attribute [local instance] ordinary
open Motif

def Finite (s : State) (p : Site) : Prop :=
  ∀ f, Count 5 s f → (63*radius p ≤ 20*f ∨ ∀ r v, Count r s v → v ≤ 300183)

def Dynamic (s : State) (p : Site) : Prop :=
  ∃ q : Site, ∃ n k a z f : Nat, radius p = radius q + 2*k ∧ support q n f a z ∧
    20 ≤ n ∧ n ≤ cap ∧ Count 5 s f ∧
    ∀ r, 21 ≤ r → ∀ v, Count r s v → v ≤ n + z * (r-20) ∧ v ≤ n + k*a

def Static (s : State) (p : Site) := Finite s p ∧ ∀ r v, Count r s v → v ≤ cap

def Controlled (s : State) (p : Site) := Static s p ∨ Dynamic s p

theorem shorter {s : State} {p : Site} {e : Nat} (std : StandardFrom s e)
    (le : e ≤ 300183) : Finite s p := by
  intro _ _
  right
  intro r v h
  rw [h.eq std]
  exact Nat.le_trans (length_le ..) le

theorem prefix_bound {s : State} {m f : Nat} (h : Count 5 s f) : defects s 5 m ≤ f := by
  obtain ⟨n,endAt⟩ := h
  have more (k : Nat) : defects s 5 m ≤ defects s 5 (m+k) := by
    induction k with
    | zero => exact Nat.le_refl _
    | succ k ih =>
      rw [←Nat.add_assoc,Cost.defects_add]
      omega
  rw [←endAt (m+n) (by omega)]
  exact more n

theorem qualified {s p} (ok : Qualified s p) : Finite s p := by
  rcases ok with ⟨e,low,std⟩|⟨m,high⟩
  · exact shorter std low
  · intro f paid
    exact Or.inl (Nat.le_trans high (Nat.mul_le_mul_left 20 (prefix_bound paid)))

theorem finite_of_bound {s p e f} (std : StandardFrom s e) (cost : Count 5 s f)
    (done : sufficient p e f) : Finite s p := by
  rcases of_decide_eq_true done with early|enough
  · exact shorter std early
  · intro v paid
    rw [count_unique _ _ _ _ paid cost]
    exact Or.inl enough

def Series (s : State) (p : Site) (f : Nat) :=
  ∀ k, Dynamic (Sensor.shiftSeed k s) (later p k) ∧ Count 5 (Sensor.shiftSeed k s) f

theorem ray_bound {p : Site} {s : Shape} {c : Int} {n a f : Nat} {j : Job}
    {tags events : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (bill : Count 5 (seed s) f) (t : Trace c (seed s) n [] j a tags events)
    (done : terminal c j) (agree : j.lowLog = j.highLog) (h : bounds p n a tags.length)
    (g : support p n f (active events (j.hist/1048576)).length
        (active tags (j.hist/1048576)).length) : Series (seed s) p f := by
  obtain ⟨x,y,late,small,_⟩ := of_decide_eq_true h
  have base := (repeated cp init t.marked done agree 0).stop
  rw [Sensor.Seam.zero_seed,Nat.zero_mul,Nat.add_zero] at base
  intro k
  have step := repeated cp init t.marked done agree k
  have count : Count 5 (Sensor.shiftSeed k (seed s)) f := by
    rw [bill.eq base.read.standard,←step.short base (show 1 < 1048576 by decide)
      (show 1 < 1048576 by decide) late (by omega) (by decide : 5 ≤ 21)]
    exact count_at step.stop.read.standard _
  refine ⟨⟨p,n,k,_,_,f,anchor_step x y _,g,late,small,count,?_⟩,count⟩
  · intro r lo v price
    obtain ⟨last,meter⟩ := t.meter cp init done agree k
    obtain ⟨first,second⟩ := refined step last (show 1 < 1048576 by decide) (by omega) lo
    rw [price.eq step.stop.read.standard]
    rw [meter] at second
    exact ⟨first,Nat.le_trans second (Nat.add_le_add_right (no_double ..) _)⟩

theorem scan_sound {p : Site} {s : Shape} {c : Int} {n k a f : Nat} {j : Job}
    {tags events : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (bill : Count 5 (seed s) f) (t : Trace c (seed s) n [] j a tags events)
    (clock : n+k = cap) (done : scan p f c k a tags events j) : Series (seed s) p f := by
  induction k generalizing j n a tags events with
  | zero => contradiction
  | succ k ih =>
    rw [scan] at done
    split at done
    · rename_i good
      simp only [Bool.and_eq_true,beq_iff_eq,show cap-(k+1) = n by omega] at done
      exact ray_bound cp init bill t good done.1.1 done.1.2 done.2
    · obtain ⟨ok,more⟩ := Bool.and_eq_true _ _ |>.mp done
      exact ih (t.next ok rfl) (by omega) more

theorem bridge_sound {p : Site} {s : Shape} {f : Nat} (bill : Count 5 (seed s) f)
    (done : bridge p f s) : Series (seed s) p f := by
  simp only [bridge,Bool.and_eq_true,Bool.or_eq_true,List.any_eq_true] at done
  obtain ⟨fit,normal|⟨c,_,alt⟩⟩ := done
  · unfold primary at normal
    obtain ⟨deeper,checked⟩ := Bool.and_eq_true _ _ |>.mp normal
    cases w : common with
    | none => rw [w] at checked; contradiction
    | some z =>
      obtain ⟨j,a,tags,events⟩ := z
      rw [w] at checked
      have t : Trace 22 (seed s) preSteps s j a tags events := by
        simpa only [Nat.zero_add] using warm (k:=preSteps) deeper (initial 22 s) w
      have hi : deep (22+4) s = true := by
        refine List.all_eq_true.mpr ?_
        intro q hq
        exact decide_eq_true (Int.le_trans (by decide : (22:Int)+4 ≤ 256)
          (of_decide_eq_true (List.all_eq_true.mp deeper q hq)))
      exact scan_sound (by decide) hi bill (t.laid fit) (by decide) checked
  · simp only [alternate,Bool.and_eq_true,decide_eq_true_eq] at alt
    exact scan_sound alt.1.1 alt.1.2 bill ((initial c s).laid fit) (by omega) alt.2

theorem along_sound {s : Shape} {i : Nat} {p : Site} (h : along s i p) (k : Nat) :
    Controlled (boardAt s (later p k)) (later p k) := by
  induction i generalizing p k with
  | zero => contradiction
  | succ i ih =>
    simp only [along,Option.any_eq_true,Bool.and_eq_true,Bool.or_eq_true] at h
    obtain ⟨z,found,early,last|more⟩ := h
    all_goals
      obtain ⟨_,_,bounded,_,std⟩ :=
        Radius.tryBoard_sound (j:=1) Fast.virgin (by decide) (by decide) found
      have cost := count_at std.standard 5
      rw [std.five] at cost
    · right
      rw [boardAt,shift_seed]
      exact (bridge_sound cost last k).1
    · cases k with
      | zero =>
        rw [show later p 0 = p by simp [later]]
        refine Or.inl ⟨finite_of_bound std.standard cost early,?_⟩
        intro r v value
        rw [value.eq std.standard]
        exact Nat.le_trans (length_le ..) bounded
      | succ k => rw [←later_add]; exact ih more k

end Langton.Exclusion.Radius.Joint
