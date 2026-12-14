import PlatformKernel
import JointBands

/-! Every ordinary placement apart from the six-run family is
    strictly below that family whenever min(r,52R) ≥ 72589. -/

namespace Langton.Exclusion.Radius.Joint.Early
attribute [local instance] ordinary
open Motif

def Ticket (v z : Nat) :=
  v ≤ cap + 2*z ∨ v ≤ 317000 + 3*z ∨ v ≤ 260000 + 4*z ∨ v ≤ 202752 + 5*z

theorem Ticket.lower {v z : Nat} (h : Ticket v z) (wide : 72589 ≤ z) :
    v < 130164 + 6*z := by unfold Ticket cap at h; omega

def Small (s : State) (p : Site) : Prop :=
  ∀ R r, radius p ≤ R → 21 ≤ r →
    ∀ v, Count r s v → Ticket v (min r (52*R))

def Series (s : State) (p : Site) :=
  ∀ k, Small (Sensor.shiftSeed k s) (later p k)

theorem ray_bound {p : Site} {s : Shape} {c : Int} {n a : Nat} {j : Job}
    {tags events : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (negative : p.1 ≤ 0 ∧ p.2 ≤ 0) (t : Trace c (seed s) n [] j a tags events)
    (done : terminal c j) (agree : j.lowLog = j.highLog) (late : 20 ≤ n) (small : n ≤ cap)
    (bill : light n (active events (j.hist/1048576)).length
      (active tags (j.hist/1048576)).length) : Series (seed s) p := by
  intro k R r inside wide v price
  have lo : 21 ≤ r := by omega
  have step := repeated cp init t.marked done agree k
  obtain ⟨last,meter⟩ := t.meter cp init done agree k
  obtain ⟨first,second⟩ := refined step last (show 1 < 1048576 by decide) (by omega) lo
  rw [price.eq step.stop.read.standard]
  rw [meter] at second
  have pay := Nat.le_trans second (Nat.add_le_add_right (no_double ..) _)
  have use (b : Nat) (fast : (active events (j.hist/1048576)).length ≤ 104*b)
      (few : (active tags (j.hist/1048576)).length ≤ b) :
      defects (Sensor.shiftSeed k (seed s)) r (n+k*a) ≤ n + b*min r (52*R) := by
    simpa only [Nat.one_mul] using
      compressed (m:=1) (b:=b) (R:=R) ⟨first,pay⟩
        (by rw [Nat.one_mul]; exact few)
        (by rw [Nat.one_mul]; exact fast)
        (by rw [anchor_step negative.1 negative.2] at inside; omega)
  unfold Ticket
  rcases bill with ⟨fast,few⟩|⟨fast,few,low⟩|⟨fast,few,low⟩|⟨fast,few,low⟩
  · have := use 2 fast few; omega
  · have := use 3 fast few; omega
  · have := use 4 fast few; omega
  · have := use 5 fast few; omega

theorem scan_sound {p : Site} {s : Shape} {c : Int} {n k a : Nat} {j : Job}
    {tags events : List Nat} (cp : 22 ≤ c) (init : deep (c+4) s)
    (negative : p.1 ≤ 0 ∧ p.2 ≤ 0) (t : Trace c (seed s) n [] j a tags events)
    (clock : n+k = cap) (done : scan c k tags events j) : Series (seed s) p := by
  induction k generalizing j n a tags events with
  | zero => contradiction
  | succ k ih =>
    rw [scan] at done
    split at done
    · rename_i good
      simp only [Bool.and_eq_true,beq_iff_eq,decide_eq_true_eq,
        show cap-(k+1) = n by omega] at done
      exact ray_bound cp init negative t good done.1 done.2.1 (by omega)
        done.2.2
    · obtain ⟨ok,more⟩ := Bool.and_eq_true _ _ |>.mp done
      exact ih (t.next ok rfl) (by omega) more

theorem bridge_sound {p : Site} {s : Shape} (done : bridge p s) : Series (seed s) p := by
  simp only [bridge,Bool.and_eq_true,Bool.or_eq_true,List.any_eq_true] at done
  obtain ⟨⟨sign,fit⟩,normal|⟨c,_,alt⟩⟩ := done
  · unfold primary at normal
    obtain ⟨deeper,checked⟩ := Bool.and_eq_true _ _ |>.mp normal
    cases w : Joint.common with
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
      exact scan_sound (by decide) hi (of_decide_eq_true sign) (t.laid fit) (by decide) checked
  · simp only [alternate,Bool.and_eq_true,decide_eq_true_eq] at alt
    exact scan_sound alt.1.1 alt.1.2 (of_decide_eq_true sign) ((initial c s).laid fit) (by omega) alt.2


def Ray (s : Shape) (p : Site) : Prop :=
  s = decoded 0x597F ∧ ∃ k, p = later (-140,-123) k

theorem seen {s : Shape} {p : Site} (hit : sixth s p) (k : Nat) : Ray s (later p k) := by
  rw [sixth,Bool.and_eq_true,beq_iff_eq,beq_iff_eq] at hit
  obtain ⟨rfl,rfl⟩ := hit
  exact ⟨rfl,3+k,by apply Prod.ext <;> simp only [later] <;> omega⟩

theorem limited {s p} (base : Direct s) : Small s p := by
  obtain ⟨e,small,std,_⟩ := base
  intro R r _ wide v h
  rw [h.eq std]
  have := length_le s r e
  exact Or.inl (by omega)

theorem along_sound {s : Shape} {i : Nat} {p : Site} (h : along s i p) (k : Nat) :
    Small (boardAt s (later p k)) (later p k) ∨ Ray s (later p k) := by
  induction i generalizing p k with
  | zero => exact Or.inr (seen h k)
  | succ i ih =>
    rw [along,Bool.or_eq_true,Bool.or_eq_true,Bool.and_eq_true] at h
    rcases h with (last|early)|⟨direct,more⟩
    · exact Or.inr (seen last k)
    · left
      rw [boardAt,shift_seed]
      exact bridge_sound early k
    · cases k with
      | zero =>
        rw [show later p 0 = p by simp [later]]
        exact Or.inl (limited (single_sound direct))
      | succ k =>
        rw [←later_add]
        exact ih more k

def Checked := shapes4.all rays = true

theorem cases (ok : Evidence) (h : Checked) {s : Shape} (shape : s ∈ shapes4) (p : Site) :
    Small (boardAt s p) p ∨ Ray s p ∨
    (∃ j : Fin 17, ∃ k, s = (shortCase j).1 ∧ p = later (shortCase j).2 k ∧
       boardAt s p = Short.seed j (offset j+k)) ∨
    (∃ n, s = champion ∧ p = Deep.boxAnchor n) := by
  rcases Plus.first_hit (coordinates shape) p with untouched | close | ⟨b,hb,k,rfl⟩
  · exact Or.inl (limited (never_seen (single_sound ok.blank) untouched))
  · exact Or.inl (limited (Radius.near_sound (List.all_eq_true.mp ok.near4 _ shape) p close))
  have hit := List.all_eq_true.mp (List.all_eq_true.mp h s shape) b hb
  rw [Bool.or_eq_true] at hit
  rcases hit with copy|ordinary
  · rw [List.contains_iff_mem,special_iff] at copy
    rcases copy with ⟨j,eq⟩|eq
    · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq.symm
      exact Or.inr (Or.inr (Or.inl ⟨j,k,rfl,rfl,short_eq j k⟩))
    · obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq
      exact Or.inr (Or.inr (Or.inr ⟨3+k,rfl,deep_front k⟩))
  · rcases along_sound ordinary k with low|six
    · exact Or.inl low
    · exact Or.inr (Or.inl six)

end Langton.Exclusion.Radius.Joint.Early
