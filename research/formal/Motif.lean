import MotifReplay

/-!
Exact total numbers of occurrences of 01010 in the full infinite words.
The short and long families use the existing left and right strip theorems
with a different fee. Exact onsets and the absence of 01010 on the standard
tail turn the finite costs into statements about all future start indices.
-/
namespace Langton.Motif

private theorem low_cost (s : State) (m z n : Nat)
    (left : low 22 s.head = true)
    (board : LeftAgree 22 (run m s) end1176)
    (empty : ∀ p, height p < 26 → s.tape p = false)
    (sync : crossings 26 m s = (crossings 22 m s).map pushHead)
    (steps : stripSteps 22 m s = 220)
    (base : cost pay (m+10) s = z ∧ stripCost pay 22 m s = 1) :
    cost pay (m + n*220 + 10) (shiftSeed n s) = z + n := by
  have stay : ∀ i, i < 10 → low 22 (run i (run m s)).head = true := by
    intro i hi
    have a := board.run_of_low i (fun k hk => Tail.intro_stays k (by omega))
    rw [a.1]
    exact Tail.intro_stays i (by omega)
  have last : low 22 (run m s).head = true := stay 0 (by decide)
  have p := pump pay 22 m s left last empty sync n
  rw [steps,base.2,Nat.mul_one] at p
  have tail := p.1.cost_of_low pay 10 stay
  rw [cost_add,p.2,tail,← base.1,cost_add m 10]
  omega

theorem seven_count (n N : Nat) (h : onset n ≤ N) :
    count (family n) N = 466 + n := by
  have board : LeftAgree 22 (run 22874 seed1176) end1176 := by
    rw [replay1176_run]
    exact ⟨rfl,fun _ _ => rfl⟩
  rw [stable _ _ _ (seven_first n).1 h,← cost_count _ _ rfl]
  rw [show onset n + 9 = 22874 + n*220 + 10 by unfold onset; omega]
  exact low_cost seed1176 22874 466 n rfl board replay1176_white replay1176_cross
    replay1176_steps seven_base

theorem short_count (j : Fin 17) (n N : Nat) (h : Short.E j n ≤ N) :
    count (Short.seed j n) N = shortTotal j n := by
  have a := Short.replay j
  have pos := (Short.entry_bounds j).2.1
  rw [stable _ _ _ (Short.exact_all j n).1 h,← cost_count _ _ rfl]
  rw [show Short.E j n + 9 = Short.stop j + n*220 + 10 by
    unfold Short.E Short.stop
    omega]
  exact low_cost (Short.base j) _ (shortTotal j 0) n rfl a.end_state (Short.white j)
    a.sync a.steps (short_base j)

private theorem high_stay (j : Fin 10) (i : Nat) (hi : i < 10) :
    low 105 (run i (run (Deep.stop j) (Deep.base j))).head = false := by
  have h := (Deep.certified j).2.1 ⟨i,by omega⟩
  rw [Deep.run_eq]
  change (low 105 (run i (Replay.view (Deep.finalBoard j))).head == false) = true at h
  exact beq_iff_eq.mp h

theorem deep_linear (j : Fin 10) (k : Nat) :
    deepTotal (Deep.index j + k*10) = deepTotal (Deep.index j) + k*63 := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [Nat.succ_mul k 10,← Nat.add_assoc,deep_step,ih,Nat.succ_mul k 63,Nat.add_assoc]

private theorem high_cost (j : Fin 10) (k : Nat) :
    cost pay (Deep.E (Deep.index j+k*10)+9) (Deep.seed (Deep.index j+k*10)) =
    deepTotal (Deep.index j+k*10) := by
  have p := pumpRight pay 10 65 (Deep.stop j) (Deep.base j) (by decide)
    (Deep.left_start j) (Deep.right_end j) (Deep.white j) (Deep.cross_eq j) k
  rw [Deep.steps_eq,(deep_base j).2] at p
  have tail := p.1.cost_of_low pay 10 (high_stay j)
  rw [cost_pullState] at tail
  have seedEq : Deep.seed (Deep.index j+k*10) = shiftSeed (k*10) (Deep.base j) :=
    (Deep.seed_shift _ _).symm
  rw [(Deep.linear j k).1,seedEq,deep_linear,← (deep_base j).1]
  rw [Nat.add_assoc _ 1 9,show 1+9=10 by decide,cost_add _ 10,p.2,tail,
    cost_add (Deep.stop j) 10]
  omega

theorem deep_count (n N : Nat) (h : Deep.E n ≤ N) :
    count (Deep.seed n) N = deepTotal n := by
  rw [stable _ _ _ (Deep.exact_all n).1 h,← cost_count _ _ rfl]
  rcases Deep.cover n with rfl | ⟨j,k,rfl⟩
  · rw [show Deep.E 7 + 9 = Deep.stop7+10 by decide]
    exact deep_seven
  · exact high_cost j k

theorem seven_total (n : Nat) : Total (family n) (466+n) :=
  ⟨onset n,seven_count n⟩

theorem short_total (j : Fin 17) (n : Nat) : Total (Short.seed j n) (shortTotal j n) :=
  ⟨Short.E j n,short_count j n⟩

theorem deep_total (n : Nat) : Total (Deep.seed n) (deepTotal n) :=
  ⟨Deep.E n,deep_count n⟩

theorem short_growth (j : Fin 17) (n : Nat) :
    Total (Short.seed j n) (shortTotal j n) ∧
    Total (Short.seed j (n+1)) (shortTotal j n + 1) := by
  refine ⟨short_total j n,?_⟩
  rw [show shortTotal j n + 1 = shortTotal j (n+1) by unfold shortTotal; omega]
  exact short_total j (n+1)

theorem deep_growth (n : Nat) :
    Total (Deep.seed n) (deepTotal n) ∧
    Total (Deep.seed (n+10)) (deepTotal n + 63) := by
  rw [← deep_step]
  exact ⟨deep_total n,deep_total (n+10)⟩

/-- The stride ten is minimal even if finitely many terms are discarded. -/
theorem exact_stride_N5 (p b : Nat) :
    (∃ M, ∀ n, M ≤ n → deepTotal (n+p) = deepTotal n+b) ↔
    ∃ k, p = 10*k ∧ b = 63*k :=
  affine_five_iff deepTotal deep_step p b

theorem exact_stride_N5_all (p b : Nat) :
    (∀ n, deepTotal (n+p) = deepTotal n+b) ↔
    ∃ k, p = 10*k ∧ b = 63*k :=
  affine_five_all_iff deepTotal deep_step p b

theorem seven_lower (r n N : Nat) (hr : 5 ≤ r) (h : onset n ≤ N) :
    466+n ≤ defects (family n) r N := by
  rw [← seven_count n N h]
  exact count_le _ _ _ hr

theorem short_lower (j : Fin 17) (r n N : Nat) (hr : 5 ≤ r) (h : Short.E j n ≤ N) :
    shortTotal j n ≤ defects (Short.seed j n) r N := by
  rw [← short_count j n N h]
  exact count_le _ _ _ hr

theorem deep_lower (r n N : Nat) (hr : 5 ≤ r) (h : Deep.E n ≤ N) :
    deepTotal n ≤ defects (Deep.seed n) r N := by
  rw [← deep_count n N h]
  exact count_le _ _ _ hr

/-- A single connected seven-cell seed simultaneously exceeds any chosen
bound for every factor length from five onward. For shorter lengths the
count is zero on every possible input. -/
theorem all_lengths (bound : Nat) :
    ∃ s : State, s.head = origin ∧ SevenBlack s ∧ FourConnected s ∧ Box3x4 s ∧
      ∃ E, StandardFrom s E ∧ ∀ r, 5 ≤ r → ∀ N, E ≤ N →
        bound < defects s r N ∧ defects s r N = defects s r E := by
  obtain ⟨a,b,c⟩ := seed1176_geometry bound
  have good := (seven_first bound).1
  refine ⟨family bound,rfl,a,b,c,onset bound,good,?_⟩
  intro r hr N h
  have lo := seven_lower r bound N hr h
  exact ⟨by omega,defects_stable _ _ _ _ good h⟩

end Langton.Motif
