import Short

/-!
The common terminal half-plane extends to h < 26. Even the complete list
of marked reads there is independent of the row and translation.
Splicing supplies a candidate run. Its stopping time is forced by the
last mismatch with the 104-step future. No new finite checks are needed.
-/
namespace Langton.Short
open Seam

private theorem cut_eq : (22:Int)+4 = 26 := by decide

private theorem unique_stop (j : Fin 17) (n m : Nat)
    (h : LeftAgree 22 (run m (seed j n)) end1176) : m = E j n - 1 := by
  obtain ⟨good,first,_⟩ := exact_all j n
  have h' : StandardFrom (seed j n) (m+1) := by
    refine ⟨99,fun t => ?_⟩
    rw [Nat.add_assoc,Tail.run_add]
    exact Tail.infinite h t
  have bound := first _ h'
  have strict : ¬ E j n ≤ m := by
    intro he
    have same := standard_period good m he
    rw [Tail.run_add m 104] at same
    exact Tail.mismatch h same
  omega

/-- A new candidate with the same inner history and the supplied outer history. -/
private theorem combine (j : Fin 17) (n m : Nat) (s : State)
    (init : glue 26 true seed1176 s = seed j n)
    (start : low 26 s.head = true) (last : low 26 (run m s).head = true)
    (sync : crossings 26 22874 seed1176 = crossings 26 m s) :
    LeftAgree 26 (run (E j n - 1) (seed j n)) end1176 ∧
    visits 26 true (E j n - 1) (seed j n) = visits 26 true 22874 seed1176 ∧
    visits 26 false (E j n - 1) (seed j n) = visits 26 false m s ∧
    run (E j n - 1) (seed j n) = glue 26 true end1176 (run m s) := by
  have endRef : low 26 (run 22874 seed1176).head = true := by
    rw [replay1176_run]
    decide
  obtain ⟨t,board,inside,outside⟩ :=
    splice 26 22874 m seed1176 s rfl start endRef last sync
  rw [init,replay1176_run] at board
  rw [init] at inside outside
  have h : LeftAgree 26 (run t (seed j n)) end1176 := by
    rw [board]
    exact ⟨rfl, fun p hp => by simp [glue,hp]⟩
  have eq := unique_stop j n t ⟨h.1,fun p hp => h.2 p (by omega)⟩
  rw [← eq]
  exact ⟨h,inside,outside,board⟩

private theorem common_start (j : Fin 17) (s : State) :
    glue 26 true seed1176 s = glue 26 true (base j) s := by
  unfold glue
  apply congrArg (State.mk origin)
  funext p
  split
  · rename_i h
    have hp : height p < 26 := of_decide_eq_true h
    rw [replay1176_white p hp,white j p hp]
  · rfl

private theorem base_init (j : Fin 17) : glue 26 true seed1176 (base j) = seed j 0 := by
  rw [common_start j,seed,zero_seed]
  simp [glue]

def Inner (j : Fin 17) (n : Nat) : Prop :=
  LeftAgree 26 (run (E j n - 1) (seed j n)) end1176 ∧
  visits 26 true (E j n - 1) (seed j n) = visits 26 true 22874 seed1176

private theorem extend (j : Fin 17) (n : Nat) (h : Inner j n) :
    Inner j (n+1) ∧
    visits 26 false (E j (n+1) - 1) (seed j (n+1)) =
      visits 26 false (E j n - 1) (shift (seed j n)) ∧
    run (E j (n+1) - 1) (seed j (n+1)) =
      glue 26 true end1176 (run (E j n - 1) (shift (seed j n))) := by
  have init : glue 26 true seed1176 (shift (seed j n)) = seed j (n+1) := by
    rw [common_start j]
    exact join_initial (c := 22) (white j) n
  have last : low 26 (run (E j n - 1) (shift (seed j n))).head = true := by
    rw [run_shift]
    change low (22 + 4) (pushHead _) = true
    rw [low_push,h.1.1]
    decide
  have sync : crossings 26 22874 seed1176 =
      crossings 26 (E j n - 1) (shift (seed j n)) := by
    rw [replay1176_cross,← cut_eq,cross_shift 22,inner_crossings 22 22874,
      inner_crossings 22 (E j n - 1),cut_eq,h.2]
  obtain ⟨a,b,c⟩ := combine j (n+1) _ _ init rfl last sync
  exact ⟨⟨a,b⟩,c⟩

theorem inner (j : Fin 17) (n : Nat) : Inner j n := by
  induction n with
  | zero =>
    have h := replay j
    have last : low 26 (run (stop j) (base j)).head = true := by
      rw [h.end_state.1]
      decide
    have sync : crossings 26 22874 seed1176 = crossings 26 (stop j) (base j) := by
      rw [replay1176_cross,h.sync,h.shared]
    obtain ⟨a,b,_⟩ := combine j 0 _ _ (base_init j) rfl last sync
    exact ⟨a,b⟩
  | succ n ih => exact (extend j n ih).1

theorem visits26 (j : Fin 17) (n : Nat) :
    visits 26 true (E j n - 1) (seed j n) = visits 26 true 22874 seed1176 :=
  (inner j n).2

theorem visits22 (j : Fin 17) (n : Nat) :
    visits 22 true (E j n - 1) (seed j n) = visits 22 true 22874 seed1176 := by
  rw [inner_visits 22,inner_visits 22 22874,cut_eq,visits26]

theorem crossings22 (j : Fin 17) (n : Nat) :
    crossings 22 (E j n - 1) (seed j n) = crossings 22 22874 seed1176 := by
  rw [inner_crossings 22,inner_crossings 22 22874,cut_eq,visits26]

theorem crossings22_count (j : Fin 17) (n : Nat) :
    (crossings 22 (E j n - 1) (seed j n)).length = 60 := by
  rw [crossings22,replay1176_cross_count]

theorem common_future26 (j : Fin 17) (n t : Nat) :
    LeftAgree 26 (run (E j n - 1 + t) (seed j n)) (run t end1176) := by
  rw [Tail.run_add]
  exact (inner j n).1.run_of_low t (fun i _ => low_mono (reference_stays i))

private theorem shift_outer (m : Nat) (s : State) :
    visits 26 false m (shift s) = (visits 22 false m s).map pushEvent := by
  induction m generalizing s with
  | zero => rfl
  | succ m ih =>
    have a : (shift s).head = pushHead s.head := rfl
    have lp : low 26 (pushHead s.head) = low 22 s.head := low_push 22 _
    rw [visits,visits,a,lp,step_shift,ih,event_shift]
    split <;> rfl

/-- The complementary schedule moves one unit outward per translation. -/
theorem outer (j : Fin 17) (n : Nat) :
    visits 26 false (E j (n+1) - 1) (seed j (n+1)) =
      (visits 22 false (E j n - 1) (seed j n)).map pushEvent := by
  rw [(extend j n (inner j n)).2.1,shift_outer]

/-- The whole terminal tape, including the unbounded side of the cut. -/
theorem terminal_step (j : Fin 17) (n : Nat) :
    run (E j (n+1) - 1) (seed j (n+1)) =
      glue 26 true end1176 (shift (run (E j n - 1) (seed j n))) := by
  rw [(extend j n (inner j n)).2.2,run_shift]

/- Only the two numerical sizes below require an extra finite check.
The projection identities themselves use none. -/
def sharedInk26 := end1176Cells.filter (fun p => decide (height p < 26))

private theorem counted :
    weight (fun s => if low 26 s.head then 1 else 0) 22874 seed1176 = 11604 ∧
    sharedInk26.length = 870 := by
  rw [Replay.score_start]
  native_decide

private theorem length_visits (m : Nat) (s : State) :
    (visits 26 true m s).length =
      weight (fun a => if low 26 a.head then 1 else 0) m s := by
  induction m generalizing s with
  | zero => rfl
  | succ m ih =>
    cases h : low 26 s.head <;> simp [visits,weight,h,ih,Nat.add_comm]

theorem visits26_count (j : Fin 17) (n : Nat) :
    (visits 26 true (E j n - 1) (seed j n)).length = 11604 := by
  rw [visits26,length_visits,counted.1]

private theorem count_relation (m : Nat) (s : State) :
    (visits 26 true m s).length =
    (visits 22 true m s).length + stripSteps 22 m s := by
  have h := split_strip 22 (fun _ => 1) m s
  simp only [tally,List.map_const',List.sum_replicate_nat,Nat.mul_one] at h
  exact h

theorem visits22_count (j : Fin 17) (n : Nat) :
    (visits 22 true (E j n - 1) (seed j n)).length = 11384 := by
  rw [visits22]
  have h := count_relation 22874 seed1176
  rw [length_visits,counted.1,replay1176_steps] at h
  omega

theorem sharedInk26_size : sharedInk26.length = 870 := counted.2

theorem sharedInk26_nodup : sharedInk26.Nodup := by
  apply List.Pairwise.filter
  apply (Std.HashSet.distinct_toList (m := Replay.finish.ink)).imp
  intro a b hne eq
  subst b
  simp at hne

theorem sharedInk26_spec (j : Fin 17) (n : Nat) (p : Point) :
    p ∈ sharedInk26 ↔
    height p < 26 ∧ (run (E j n - 1) (seed j n)).tape p = true := by
  rw [sharedInk26,List.mem_filter,decide_eq_true_eq,and_comm,← List.contains_iff_mem]
  apply and_congr_right
  intro hp
  simp only [(inner j n).1.2 p hp,end1176]

end Langton.Short
