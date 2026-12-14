import ObsSelection
import ExCostTiming
import ExCostExamples
import ExCostTicksData

/-! A nonrealizable diagonal limit of the defect counts on a single
    translated shape. The finite-computation premises are the checked
    crossing and timing test and the two charged totals at the base. -/

namespace Langton.Exclusion.Observation
open Cost Motif

theorem zero_cost {s : Shape} {n : Nat} (deepEnough : deep (22+4) s)
    (check : jumpTest s n) (k : Nat) :
    Mark.cost pay21 (n+k*312) (Mark.shiftSeed k (seed s)) =
      Mark.cost pay21 n (seed s) := by
  unfold jumpTest at check
  split at check
  · contradiction
  · rename_i j d tripOK
    obtain ⟨path,steps⟩ := trip_sound tripOK
    simp only [Bool.and_eq_true,beq_iff_eq] at check
    obtain ⟨⟨⟨⟨delay,_⟩,logs⟩,right⟩,_⟩ := check
    have cross : Mark.crossings (22+4) n (seed s) =
        (Mark.crossings 22 n (seed s)).map (Mark.jumpHead 1) :=
      signals_sync (path.left.symm.trans (logs.trans path.right))
    have endHigh : low (22+4) (Mark.run n (seed s)).head = false := by
      rw [path.run]
      exact decide_eq_false (Int.not_lt_of_ge
        ((of_decide_eq_true (Bool.and_eq_true _ _ |>.mp right).1).1))
    have zero : Mark.wideCost pay21 1 22 n (seed s) = 0 := path.free
    have width : Mark.wideSteps 1 22 n (seed s) = 312 := steps.trans delay
    have amount := (Mark.pumpRight pay21 1 22 n (seed s) (by decide)
      (show low 22 (seed s).head = true from rfl) endHigh
      (deep_white deepEnough (Int.le_refl _)) cross k).2
    rw [width,Nat.mul_one,zero,Nat.mul_zero,Nat.add_zero] at amount
    exact amount

theorem unpriced (ok : lastTest) (k : Nat) : Certified (critical k) := by
  refine ⟨_,(last_first ok k).1,?_⟩
  rw [critical,anchor,shift_seed]
  change Mark.cost pay21 (303350+k*312) (Mark.shiftSeed k (seed lastOrdinary)) ≤ fuel
  rw [zero_cost (s:=lastOrdinary) (by decide) ok]
  exact Nat.le_trans (cost_le _ _) (by decide)

theorem initial_reads (k i : Nat) (hi : i < k) :
    bit (run i (critical k)) = bit (run i allWhite) := by
  have lowAt (j : Nat) (hj : j ≤ i) :
      low (256+4*(k:Int)) (Mark.run j allWhite).head = true := by
    have := height_max j
    exact decide_eq_true (by omega)
  rw [← mark_read,← mark_read]
  exact ((untouched k).run_of_low i (fun j hj => lowAt j (by omega))).bit_eq
    (lowAt i (Nat.le_refl _))

def time (k : Nat) := 303350 + k*312

theorem critical_exact (k : Nat) : Values (critical k) (time k) 8011 157967 := by
  obtain ⟨_,paid⟩ := critical_costs critical_ok k
  exact (last_first jump_ok k).values paid

def price (k r : Nat) := defects (critical k) r (time k)

theorem price_bound (k r : Nat) : price k r ≤ bound r :=
  defects_le (unpriced jump_ok k) (time k) r

theorem common_prices :
    ∃ a : Nat → Nat, a 5 = 8011 ∧ a 10 = 157967 ∧ (∀ r, a r ≤ bound r) ∧
      (∀ r, 12 ≤ r → a r < a (r+1)) ∧
      ∀ R N, ∃ k, N ≤ k ∧ ∀ r, r ≤ R → price k r = a r := by
  let v : Series := ⟨price,bound,price_bound⟩
  let a := v.diagonal
  have select (R N : Nat) : ∃ k, N ≤ k ∧ ∀ r, r ≤ R → price k r = a r :=
    Series.common v R N
  obtain ⟨i,_,low⟩ := select 10 0
  have values := (critical_exact i).2.2 _ (Nat.le_refl _)
  refine ⟨a,(low _ (by decide)).symm.trans values.1,
    (low _ (by decide)).symm.trans values.2,?_,?_,select⟩
  · intro r
    obtain ⟨j,_,eq⟩ := select r 0
    rw [← eq r (Nat.le_refl _)]
    exact price_bound j r
  · intro r hr
    obtain ⟨k,late,eq⟩ := select (r+1) (a r)
    have gt : a r < time k := by unfold time; omega
    have initial : Thirteen.FiniteInk (critical k) :=
      ⟨translates (decoded 0x8FB5) (anchor k),fun _ h => List.contains_iff_mem.mp h⟩
    have first : First (critical k) (time k) :=
      ⟨(critical_exact k).1,(critical_exact k).2.1⟩
    have next : r < r+1 := Nat.lt_succ_self _
    have limit : price k r ≤ price k (r+1) :=
      (nested _ (Nat.le_of_lt next) _).1
    have strict : price k r ≠ price k (r+1) := by
      intro flat
      have same : price k r = time k := (equal_iff initial next (by omega) first).mp flat
      rw [eq _ (by omega)] at same
      omega
    rw [←eq r (by omega),←eq (r+1) (by omega)]
    omega

/-- Every finite observation horizon can be matched by arbitrarily
    distant four-by-four placements of one shape at exact five-cost
    8011. No board at all, even with infinite ink, realizes the limit. -/
theorem finite_illusion :
    ∃ a : Nat → Nat, a 5 = 8011 ∧ a 10 = 157967 ∧
      (∀ r, a r ≤ bound r) ∧ (∀ r, 12 ≤ r → a r < a (r+1)) ∧
      (¬∃ s : State, ∀ r, Counted s r (a r)) ∧
      ∀ H M, ∃ k, M < k ∧ H < time k ∧
        (critical k).head = origin ∧ InRectangle (critical k) (anchor k) 4 4 ∧
        Values (critical k) (time k) 8011 157967 ∧
        (∀ p, height p < (H:Int) → (critical k).tape p = false) ∧
        (∀ i, i < H → bit (run i (critical k)) = bit (run i allWhite)) ∧
        (∀ r, r ≤ H → Counted (critical k) r (a r)) := by
  obtain ⟨a,f,g,cap,incr,select⟩ := common_prices
  refine ⟨a,f,g,cap,incr,no_board incr,?_⟩
  intro H M
  obtain ⟨k,large,eq⟩ := select H (H+M+1)
  refine ⟨k,by omega,by unfold time; omega,rfl,(critical_geometry k).1,
    critical_exact k,?_,fun i hi => initial_reads k i (by omega),?_⟩
  · intro p hp
    exact (untouched k).2 p (by omega)
  · intro r hr
    rw [←eq r hr]
    exact counted_at (critical_exact k).1

end Langton.Exclusion.Observation
