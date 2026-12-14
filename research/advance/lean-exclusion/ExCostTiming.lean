import ExCostClock
import ExCostCritical
import ExCostIsolated

/-! Exact first times in the finite table. The 8011 obstruction has
    delay 312. Its first eight translates are checked separately before
    the two synchronized cuts apply. -/

namespace Langton.Exclusion.Cost

theorem First.values {s e n f g} (first : First s e) (stop : End s n f g) :
    Values s e f g := by
  obtain ⟨a,_,v⟩ := stop.earliest
  obtain rfl : e = a := Nat.le_antisymm (first.2 a v.1) (v.2.1 e first.1)
  exact v

theorem odd_first {s : State} {e : Nat} (std : FixedFrom s (e+1))
    (odd : hist s (e+1) % 2 = 1) : First s (e+1) := by
  apply first_of_predecessor (p:=0)
  · intro i
    rw [Nat.zero_add]
    exact std i
  · rw [hist_step] at odd
    have last : letter (0+103) = 0 := by decide
    have := Windows.bit_bound (run e s)
    omega

theorem first_curve {s : Shape} {n : Nat} (deepEnough : deep (22+4) s)
    (check : jumpTest s (n+1)) (k : Nat) :
    First (Mark.shiftSeed k (seed s)) (n+1+k*312) := by
  unfold jumpTest at check
  split at check
  · contradiction
  · rename_i j d tripOK
    obtain ⟨path,steps⟩ := trip_sound tripOK
    simp only [Bool.and_eq_true,beq_iff_eq] at check
    obtain ⟨⟨⟨⟨delay,odd⟩,logs⟩,right⟩,good⟩ := check
    have cross : Mark.crossings (22+4) (n+1) (seed s) =
        (Mark.crossings 22 (n+1) (seed s)).map (Mark.jumpHead 1) :=
      signals_sync (path.left.symm.trans (logs.trans path.right))
    have endHigh : low (22+4) (Mark.run (n+1) (seed s)).head = false := by
      rw [path.run]
      exact decide_eq_false (Int.not_lt_of_ge
        ((of_decide_eq_true (Bool.and_eq_true _ _ |>.mp right).1).1))
    have sync := (Mark.pumpRight f5 1 22 (n+1) (seed s) (by decide)
      (show low 22 (seed s).head = true from rfl) endHigh (deep_white deepEnough (Int.le_refl _)) cross k).1
    have width : Mark.wideSteps 1 22 (n+1) (seed s) = 312 := steps.trans delay
    rw [width,Nat.mul_one,path.run] at sync
    have r : Ready (state [] j) := by rw [state_nil]; exact ready_sound good _
    have std := fixed_of_ready (drop_pull (transfer_right right sync r))
    have bitLast : hist (Mark.shiftSeed k (seed s)) ((n+1)+k*312) % 2 = 1 := by
      change (Mark.pullState k (Mark.run ((n+1)+k*312)
        (Mark.shiftSeed k (seed s)))).head.hist % 2 = 1
      rw [sync.1]
      exact odd
    rw [show n+1+k*312=n+k*312+1 by omega] at std bitLast ⊢
    exact odd_first std bitLast

theorem last_first (check : lastTest) (k : Nat) :
    First (critical k) (303350 + k*312) := by
  rw [critical,anchor,shift_seed]
  exact first_curve (n:=303349) (s:=lastOrdinary) (by decide) check k

def EarlyTests := ∀ i : Fin 8,
  onsetTest (early i.val) (300854+312*i.val) 0 = true ∧
  single (early i.val) = some (8011,157967)

theorem early_late (k : Nat) : seed (early (k+8)) = critical k := by
  have eq : later (-127,-104) (k+8) = anchor k := by
    apply Prod.ext <;> simp only [anchor,later] <;> omega
  rw [early,eq]
  rfl

theorem complete_ray (run : primary lastOrdinary = some (8011,157973))
    (test : lastTest) (first : EarlyTests) (n : Nat) :
    Values (seed (early n)) (300854+312*n) 8011 157967 := by
  by_cases lo : n < 8
  · have a := first ⟨n,lo⟩
    obtain ⟨_,_,ok⟩ := (single_sound a.2).endAt
    exact (onset_sound a.1).values ok
  · let k := n-8
    obtain ⟨e,good⟩ := critical_costs run k
    rw [show n = k+8 by unfold k; omega,early_late,show 300854+312*(k+8)=303350+k*312 by omega]
    exact (last_first test k).values good

def HotTimes := ∀ z ∈ schedule, onsetTest z.1.1 z.2.1 z.2.2 = true

theorem schedule_complete : schedule.map Prod.fst = hot := by decide +kernel

theorem exact_six (runs : HotRuns) (onsets : HotTimes) :
    ∀ z ∈ schedule, Values (seed z.1.1) z.2.1 z.1.2.1 z.1.2.2 := by
  intro z hz
  have active : z.1 ∈ hot := by rw [←schedule_complete]; exact List.mem_map.mpr ⟨z,hz,rfl⟩
  obtain ⟨_,_,ok⟩ := (single_sound (runs _ active)).endAt
  exact (onset_sound (onsets z hz)).values ok

def ShallowTimes := ∀ i : Fin 8,
  onsetTest (winner (280+i.val)) (220*(280+i.val)-37653) 99 = true

theorem all_winners (runs : FirstEight) (shallow : ShallowTimes) (f : Nat) (lo : 280 ≤ f) :
    Values (seed (winner f)) (220*f-37653) f (47*f-5463) := by
  by_cases hi : 288 ≤ f
  · exact (champion f hi).2.2.2.2.2.1
  · have a := runs ⟨f-280,by omega⟩
    have b := shallow ⟨f-280,by omega⟩
    dsimp only at a b
    rw [show 280+(f-280)=f by omega] at a b
    obtain ⟨_,_,ok⟩ := (single_sound a).endAt
    exact (onset_sound b).values ok

theorem precise_failure (run : single obstruction = some (279,7701))
    (test : onsetTest obstruction 16148 103) : Values (seed obstruction) 16148 279 7701 := by
  obtain ⟨_,_,ok⟩ := (single_sound run).endAt
  exact (onset_sound test).values ok

theorem upper_six : ∀ z ∈ schedule,
    z.2.1 ≤ 320197 ∧
    (z.2.1 = 320197 ↔ z.1.1 = translates (decoded 0xB2F3) (-92,-75)) := by
  decide +kernel

theorem Census.six_times (h : Census) (runs : HotRuns) (onsets : HotTimes)
    (s : State) (e f g : Nat) :
    (s.head = origin ∧ Domain s ∧ ¬Flagged s ∧ 8012 ≤ f ∧ Values s e f g)
      ↔ ∃ z ∈ schedule, s = seed z.1.1 ∧ e = z.2.1 ∧ f = z.1.2.1 ∧ g = z.1.2.2 := by
  constructor
  · rintro ⟨head,dom,off,large,v⟩
    obtain ⟨a,ha,rfl,rfl,rfl⟩ := (h.six_iff runs s f g).mp
      ⟨head,dom,off,large,(to_end v).finalFive,(to_end v).finalTen⟩
    rw [←schedule_complete] at ha
    obtain ⟨z,hz,rfl⟩ := List.mem_map.mp ha
    have a := exact_six runs onsets z hz
    exact ⟨z,hz,rfl,Nat.le_antisymm (v.2.1 _ a.1) (a.2.1 _ v.1),rfl,rfl⟩
  · rintro ⟨z,hz,rfl,rfl,rfl,rfl⟩
    have active : z.1 ∈ hot := by
      rw [←schedule_complete]
      exact List.mem_map.mpr ⟨z,hz,rfl⟩
    exact ⟨rfl,in_domain active,hot_unflagged active,(table_checks.2.2.1 _ active).1,
        exact_six runs onsets z hz⟩

end Langton.Exclusion.Cost
