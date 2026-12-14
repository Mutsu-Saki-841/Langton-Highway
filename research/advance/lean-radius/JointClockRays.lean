import JointPrologue
import JointTime

/-! Remote roots have already paid at least 199 defects before the
    first contact. This pays for one channel of the radius term even
    for a trajectory that does not use all available channels. -/

namespace Langton.Exclusion.Radius.Joint.Clock

abbrev error : Nat := 1260*293743

def Below (s : State) (p : Site) : Prop :=
  ∀ e f, Onset s e → Count 5 s f → 1260*e < error + ceiling f (radius p)

theorem speed_bound {q : Site} {f a z e n k : Nat} (far : 136 ≤ radius q)
    (paid : 199 ≤ f) (sound : support q n f a z)
    (le : e ≤ n+k*a) :
    1260*e < error + ceiling f (radius q+2*k) := by
  obtain ⟨_,_,speed,early|⟨_,slow,root,cost⟩⟩ := of_decide_eq_true sound
  all_goals
    have budget := ceiling_delay f (radius q+2*k)
    rw [Nat.mul_add (slots f),Nat.mul_left_comm (slots f) 2] at budget
    unfold error
  · have notZero := mt (slots_zero f).mp (by omega)
    have one := Nat.mul_le_mul_right (radius q) (show 1 ≤ slots f by omega)
    rw [Nat.one_mul] at one
    have h := Nat.mul_le_mul_left k speed
    rw [Nat.mul_left_comm,Nat.mul_comm k (slots f)] at h
    omega
  · have h := Nat.mul_le_mul_left k slow
    rw [Nat.mul_left_comm k 2,Nat.mul_left_comm k 104,Nat.mul_comm k (slots f)] at h
    have budget2 := ceiling_long f (radius q+2*k)
    unfold y at budget2
    omega

theorem far_size {p : Site} (far : 272 ≤ level p) : 136 ≤ radius p := by
  unfold level at far; unfold radius; omega

theorem boundary_far {s : Shape} {p : Site} (mem : p ∈ boundary s) : 272 ≤ level p := by
  rw [boundary,mem_distinct] at mem
  obtain ⟨q,_,rfl⟩ := List.mem_map.mp mem
  unfold normalize frontier level
  dsimp
  omega

theorem covered_cost {p : Site} {f e} (large : 136 ≤ radius p) (charge : 199 ≤ f)
    (short : e ≤ 300183 ∨ 63*radius p ≤ 20*f) (upper : e ≤ cap) :
    1260*e < error + ceiling f (radius p) := by
  have h := ceiling_long f (radius p)
  unfold y at h
  unfold error
  unfold cap at upper
  omega

def Series (t : State) (p : Site) (f : Nat) :=
  ∀ k e, Onset (Sensor.shiftSeed k t) e → 1260*e < error + ceiling f (radius (later p k))

attribute [local instance] ordinary

theorem ray_bound {p : Site} {s : Shape} {c : Int} {n a f : Nat} {j : Job}
    {tags events : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (far : 136 ≤ radius p) (paid : 199 ≤ f) (t : Trace c (seed s) n [] j a tags events)
    (done : terminal c j) (agree : j.lowLog = j.highLog) (h : bounds p n a tags.length)
    (g : support p n f (active events (j.hist/1048576)).length
        (active tags (j.hist/1048576)).length) : Series (seed s) p f := by
  obtain ⟨x,y,late,_⟩ := of_decide_eq_true h
  intro k e time
  have step := repeated cp init t.marked done agree k
  obtain ⟨last,meter⟩ := t.meter cp init done agree k
  have actual := full_count time (Nat.le_refl _)
  have paidTime := (refined (r:=e+104) step last (show 1 < 1048576 by decide)
    (by omega) (by omega)).2
  rw [←actual.eq step.stop.read.standard,meter] at paidTime
  rw [anchor_step x y]
  exact speed_bound far paid g (Nat.le_trans paidTime (Nat.add_le_add_right (no_double ..) _))

theorem scan_sound {p : Site} {s : Shape} {c : Int} {n k a f : Nat} {j : Job}
    {tags events : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (far : 136 ≤ radius p) (paid : 199 ≤ f) (t : Trace c (seed s) n [] j a tags events)
    (clock : n+k = cap) (done : scan p f c k a tags events j) : Series (seed s) p f := by
  induction k generalizing j n a tags events with
  | zero => contradiction
  | succ k ih =>
    rw [scan] at done
    split at done
    · rename_i good
      simp only [Bool.and_eq_true,beq_iff_eq,show cap-(k+1) = n by omega] at done
      exact ray_bound cp init far paid t good done.1.1 done.1.2 done.2
    · obtain ⟨ok,more⟩ := Bool.and_eq_true _ _ |>.mp done
      exact ih (t.next ok rfl) (by omega) more

theorem bridge_sound {p : Site} {s : Shape} {f : Nat} (far : 136 ≤ radius p) (paid : 199 ≤ f)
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
      exact scan_sound (by decide) hi far paid (t.laid fit) (by decide) checked
  · simp only [alternate,Bool.and_eq_true,decide_eq_true_eq] at alt
    exact scan_sound alt.1.1 alt.1.2 far paid ((initial c s).laid fit) (by omega) alt.2


theorem along_sound (start : disks) {s : Shape} (shape : s ∈ shapes4)
    {i : Nat} {p : Site} (far : 272 ≤ level p) (h : along s i p) (k : Nat) :
    Below (boardAt s (later p k)) (later p k) := by
  induction i generalizing p k with
  | zero => change false = true at h; cases h
  | succ i ih =>
    simp only [along,Option.any_eq_true,Bool.and_eq_true,Bool.or_eq_true] at h
    obtain ⟨z,found,early,finish⟩ := h
    obtain ⟨_,_,bounded,_,std⟩ :=
      Radius.tryBoard_sound (j:=1) Fast.virgin (by decide) (by decide) found
    have bill := count_at std.standard 5
    rw [std.five] at bill
    have size := far_size far
    have price := (distant_price (p:=p) start shape bill).2 (by omega)
    rcases finish with done|more
    · intro e f time charged
      rw [boardAt,shift_seed] at time charged
      have eq := count_unique 5 _ _ _ charged ((Joint.bridge_sound bill done k).2)
      rw [eq]
      exact bridge_sound size price done k e time
    · cases k with
      | zero =>
        rw [show later p 0 = p by simp [later]]
        intro e f time charged
        have eq := count_unique 5 _ _ _ charged bill
        rw [eq]
        have le := time.2 _ std.standard
        have cond := of_decide_eq_true early
        exact covered_cost size price (by omega) (Nat.le_trans le bounded)
      | succ k =>
        rw [←later_add]
        exact ih (by unfold level later at *; dsimp; omega) more k

end Langton.Exclusion.Radius.Joint.Clock
