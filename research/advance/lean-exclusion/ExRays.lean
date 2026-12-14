import ExTrace

/-! A successful ordinary root certifies every subsequent anchor on the ray. -/

namespace Langton.Exclusion

def Certified (s : State) : Prop :=
  ∃ e, StandardFrom s e ∧ Mark.cost pay21 e s ≤ fuel

def Ordinary (s : State) : Prop := ∀ k, Certified (Mark.shiftSeed k s)

theorem fee_le (s : State) : Mark.fee pay21 s ≤ 1 := by
  unfold Mark.fee pay21
  split <;> decide

theorem cost_le (s : State) (n : Nat) : Mark.cost pay21 n s ≤ n := by
  induction n generalizing s with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    rw [Mark.cost]
    have := fee_le s
    have := ih (Mark.step s)
    omega

theorem prompt_certified {s : State} (h : Prompt s) : Certified s := by
  obtain ⟨e,he,ok⟩ := h
  exact ⟨e,ok.standard,Nat.le_trans (cost_le s e) he⟩

theorem ray_left {c : Int} {j : Job} (ok : onLeft c j) (r : Lane)
    (hr : r ∈ lanes j.dir) (n : Nat) :
    level (plus (pos j) (rayPos j.dir r.1 n)) < c := by
  simp only [onLeft,Bool.and_eq_true,decide_eq_true_eq,List.all_eq_true] at ok
  induction n with
  | zero => rw [ray_zero]; exact ok.2 r hr
  | succ n ih =>
    rw [ray_next]
    have := ok.1.2
    simp only [level,plus] at *
    omega

theorem ray_right {c : Int} {j : Job} (ok : onRight c j) (r : Lane)
    (hr : r ∈ lanes j.dir) (n : Nat) :
    c+4 ≤ level (plus (pos j) (rayPos j.dir r.1 n)) := by
  simp only [onRight,Bool.and_eq_true,decide_eq_true_eq,List.all_eq_true] at ok
  induction n with
  | zero => rw [ray_zero]; exact ok.2 r hr
  | succ n ih =>
    rw [ray_next]
    have := ok.1.2
    simp only [level,plus] at *
    omega

theorem transfer_left {c : Int} {j : Job} {s : State} (ok : onLeft c j)
    (agree : Mark.LeftAgree c s (state [] j)) (h : Ready (state [] j)) : Ready s := by
  unfold Ready
  rw [agree.1]
  refine ⟨h.1,?_⟩
  intro r hr n
  exact (agree.2 _ (ray_left ok _ hr n)).trans (h.2 _ hr n)

theorem transfer_right {c : Int} {j : Job} {s : State} (ok : onRight c j)
    (agree : Mark.RightAgree (c+4) s (state [] j)) (h : Ready (state [] j)) : Ready s := by
  unfold Ready
  rw [agree.1]
  refine ⟨h.1,?_⟩
  intro r hr n
  exact (agree.2 _ (ray_right ok _ hr n)).trans (h.2 _ hr n)

theorem drop_pull {k : Nat} {s : State} (h : Ready (Mark.pullState k s)) : Ready s := by
  refine ⟨h.1,?_⟩
  intro r hr n
  have e := h.2 r hr n
  change s.tape (Mark.jumpPoint k (plus (Mark.undoPoint k s.head.pos)
    (rayPos s.head.dir r.1 n))) = colour r n at e
  rw [show Mark.jumpPoint k (plus (Mark.undoPoint k s.head.pos) (rayPos s.head.dir r.1 n)) =
      plus s.head.pos (rayPos s.head.dir r.1 n) by
    apply Prod.ext <;> simp [Mark.jumpPoint,Mark.undoPoint,plus] <;> omega] at e
  exact e

theorem deep_white {c : Int} {s : Shape} (ok : deep c s) {d : Int} (hd : d ≤ c) :
    ∀ p, height p < d → (seed s).tape p = false := by
  intro p hp
  apply Bool.eq_false_iff.mpr
  intro e
  have t : c ≤ height p := of_decide_eq_true
    (List.all_eq_true.mp ok p (List.contains_iff_mem.mp e))
  omega

theorem terminal_cert {c : Int} {n : Nat} {s : Shape} {j : Job}
    (cp : 0 < c) (init : deep (c+4) s)
    (trace : Trace c (seed s) n [] j) (endTime : n ≤ fuel)
    (done : terminal c j) (agree : j.lowLog = j.highLog) :
    Ordinary (seed s) := by
  have syn : Mark.crossings (c+4) n (seed s) = (Mark.crossings c n (seed s)).map pushHead :=
    signals_sync (trace.left.symm.trans (agree.trans trace.right))
  have initial : low c (seed s).head = true := decide_eq_true cp
  have white := deep_white init (Int.le_refl _)
  simp only [terminal,Bool.and_eq_true,Bool.or_eq_true] at done
  have r : Ready (state [] j) := by rw [state_nil]; exact ready_sound done.2 _
  intro k
  rcases done.1.2 with left | right
  · have lowEnd : low c (Mark.run n (seed s)).head = true := by
      rw [trace.run]
      exact decide_eq_true ((of_decide_eq_true (Bool.and_eq_true _ _ |>.mp left).1).1)
    obtain ⟨finish,cost⟩ := Mark.pump pay21 c n (seed s) initial lowEnd white syn k
    rw [trace.run] at finish
    refine ⟨_,(fixed_of_ready (transfer_left left finish r)).standard,?_⟩
    rw [cost,trace.free,Nat.mul_zero,Nat.add_zero]
    exact Nat.le_trans (cost_le _ _) endTime
  · have highEnd : low (c+4) (Mark.run n (seed s)).head = false := by
      rw [trace.run]
      exact decide_eq_false (Int.not_lt_of_ge
        ((of_decide_eq_true (Bool.and_eq_true _ _ |>.mp right).1).1))
    have align : Mark.crossings (c+4) n (seed s) =
        (Mark.crossings c n (seed s)).map (Mark.jumpHead 1) := syn
    have pair := Mark.pumpRight pay21 1 c n (seed s) (by decide) initial highEnd white align k
    rw [Nat.mul_one,trace.run] at pair
    refine ⟨_,(fixed_of_ready (drop_pull (transfer_right right pair.1 r))).standard,?_⟩
    have zero : Mark.wideCost pay21 1 c n (seed s) = 0 := trace.free
    rw [pair.2,zero,Nat.mul_zero,Nat.add_zero]
    exact Nat.le_trans (cost_le _ _) endTime

theorem scan_sound {c : Int} {s : Shape} (cp : 0 < c) (init : deep (c+4) s)
    {j : Job} {n k : Nat} (trace : Trace c (seed s) n [] j)
    (cap : n+k ≤ fuel) (h : scan c k j) : Ordinary (seed s) := by
  induction k generalizing j n with
  | zero => contradiction
  | succ k ih =>
    rw [scan] at h
    split at h
    · exact terminal_cert cp init trace (by omega) ‹terminal c j› (beq_iff_eq.mp h)
    · obtain ⟨addr,more⟩ := Bool.and_eq_true _ _ |>.mp h
      exact ih (trace.next addr rfl) (by omega) more

theorem bridge_sound {s : Shape} (h : bridge s) : Ordinary (seed s) := by
  simp only [bridge,Bool.and_eq_true,Bool.or_eq_true,List.any_eq_true] at h
  obtain ⟨fit,normal|⟨c,_,alt⟩⟩ := h
  · unfold typical at normal
    obtain ⟨deeper,checked⟩ := Bool.and_eq_true _ _ |>.mp normal
    cases w : warmed with
    | none => rw [w] at checked; contradiction
    | some j =>
      rw [w] at checked
      have z : Trace 22 (seed s) preSteps s j := by
        simpa only [Nat.zero_add] using
          prepare_trace (k:=preSteps) deeper (trace_zero 22 s) w
      have hi : deep (22+4) s = true := by
        refine List.all_eq_true.mpr ?_
        intro p hp
        exact decide_eq_true (Int.le_trans (by decide : (22:Int)+4 ≤ 256)
          (of_decide_eq_true (List.all_eq_true.mp deeper p hp)))
      exact scan_sound (by decide) hi (z.laid fit) (by decide) checked
  · simp only [alternative,Bool.and_eq_true,decide_eq_true_eq] at alt
    exact scan_sound alt.1.1 alt.1.2 ((trace_zero c s).laid fit) (by omega) alt.2

theorem shift_seed (s : Shape) (p : Site) (k : Nat) :
    seed (translates s (later p k)) = Mark.shiftSeed k (seed (translates s p)) := by
  apply congrArg (State.mk origin)
  funext q
  rw [Bool.eq_iff_iff]
  simp only [seed,translates,List.contains_iff_mem,List.mem_map]
  apply exists_congr
  intro z
  apply and_congr_right
  intro _
  cases q
  simp only [plus,later,Prod.mk.injEq]
  omega

theorem later_add (p : Site) (k : Nat) : later (later p 1) k = later p (k+1) := by
  apply Prod.ext <;> simp only [later] <;> omega

theorem oneRay_sound {s : Shape} {i : Nat} {p : Site} (h : oneRay s i p) (k : Nat) :
    Certified (seed (translates s (later p k))) := by
  induction i generalizing p k with
  | zero => contradiction
  | succ i ih =>
    rw [oneRay,Bool.or_eq_true] at h
    rcases h with terminal | next
    · rw [shift_seed]
      exact bridge_sound terminal k
    · obtain ⟨first,rest⟩ := Bool.and_eq_true _ _ |>.mp next
      cases k with
      | zero => rw [show later p 0 = p by simp [later]]; exact prompt_certified (near_sound first)
      | succ k => rw [←later_add]; exact ih rest k

end Langton.Exclusion
