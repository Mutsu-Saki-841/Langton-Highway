import ExRays

/-! Why a single zero increment at length 21 suffices simultaneously
    for every fixed window length. No assumption on early alignment. -/

namespace Langton.Exclusion

set_option maxHeartbeats 3000000 in
theorem dictionary21 : legal21 = (List.range 104).map (Motif.cycle 21) := by decide

set_option maxHeartbeats 3000000 in
theorem different20 : ((List.range 104).map (Motif.cycle 20)).Nodup := by
  have distinct : (legal21.map (· / 2)).Nodup := by decide
  have half : (fun x : Nat => x / 2) ∘ Motif.cycle 21 = Motif.cycle 20 := by
    funext i
    simp only [Function.comp_apply,Motif.cycle]
    rw [Windows.pack_succ _ 20]
    have := Windows.letter_bound (i+20)
    omega
  rw [dictionary21,List.map_map,half] at distinct
  exact distinct

theorem phase20 {a b : Nat} (h : ∀ k, k < 20 → letter (a+k) = letter (b+k)) :
    ∀ k, letter (a+k) = letter (b+k) := by
  have eq : Motif.cycle 20 (a%104) = Motif.cycle 20 (b%104) := by
    apply (Windows.pack_eq _ _ (fun _ => Windows.letter_bound _)
      (fun _ => Windows.letter_bound _) 20).mpr
    intro k hk
    exact (Blank.same_residue _ (a+k) (Nat.mod_add_mod _ _ _)).trans
      ((h _ hk).trans (Blank.same_residue _ _ (Nat.mod_add_mod _ _ _).symm))
  apply (Blank.phase_iff _ _).mpr
  apply (List.getElem?_inj (j:=b%104) (by simp; omega) different20).mp
  rw [List.getElem?_map,List.getElem?_map,List.getElem?_range (by omega),
    List.getElem?_range (by omega)]
  exact congrArg some eq

theorem recover {s : State} {i : Nat} (n : Nat)
    (all : ∀ j, j ≤ n → Motif.missing s 21 (i+j) = false) :
    ∃ p, p < 104 ∧ ∀ t, t < n+21 → bit (run (i+t) s) = letter (p+t) := by
  have read (j : Nat) (hj : j ≤ n) :
      ∃ p, p < 104 ∧ ∀ k, k < 21 → bit (run (i+j+k) s) = letter (p+k) := by
    apply Classical.byContradiction
    intro nope
    have a := (Motif.missing_iff s 21 (i+j)).mpr nope
    rw [all _ hj] at a
    contradiction
  induction n with
  | zero => simpa only [Nat.add_zero,Nat.zero_add] using read 0 (by omega)
  | succ n ih =>
    obtain ⟨p,hp,start⟩ := ih (fun j h => all j (by omega)) (fun j h => read j (by omega))
    obtain ⟨q,_,last⟩ := read (n+1) (by omega)
    refine ⟨p,hp,?_⟩
    intro t ht
    by_cases early : t < n+21
    · exact start _ early
    have phase : ∀ k, letter (q+k) = letter (p+(n+1)+k) := by
      apply phase20
      intro k hk
      rw [←last _ (by omega),Nat.add_assoc i,start _ (by omega),Nat.add_assoc p]
    rw [show t = (n+1)+20 by omega,←Nat.add_assoc i,last _ (by decide),phase,Nat.add_assoc]

theorem hist20 (s : State) (i : Nat) :
    (Mark.run (i+20) s).head.hist = Motif.block s 20 i := by
  have aux (n : Nat) :
      (Mark.run (i+n) s).head.hist % 1048576 =
      (2^n * (Mark.run i s).head.hist + Motif.block s n i) % 1048576 := by
    induction n with
    | zero => simp [Motif.block,Windows.pack]
    | succ n ih =>
      have up : (Mark.run (i+n.succ) s).head.hist =
          (2*(Mark.run (i+n) s).head.hist + bit (run (i+n) s)) % 1048576 := by
        rw [show i+n.succ=(i+n)+1 by omega,mark_run_last,←mark_read]
        rfl
      rw [up,Nat.pow_succ,Nat.mul_comm (2^n) 2,Nat.mul_assoc]
      unfold Motif.block at *
      rw [Windows.pack_succ]
      omega
  have a := aux 20
  have b : Motif.block s 20 i < 2^20 :=
    Windows.pack_bound _ (fun _ => Windows.bit_bound _) _
  have c : (Mark.run (i+20) s).head.hist < 1048576 := by
    rw [show i+20 = (i+19)+1 by omega,mark_run_last]
    exact Nat.mod_lt _ (by decide)
  rw [show (2:Nat)^20 = 1048576 from rfl] at a b
  omega

theorem charged (s : State) (i : Nat) :
    Mark.fee pay21 (Mark.run (i+20) s) = if Motif.missing s 21 i then 1 else 0 := by
  have z : 2 * Motif.block s 20 i + bit (run (i+20) s) = Motif.block s 21 i := by
    unfold Motif.block
    rw [Windows.pack_succ _ 20]
  have mem : table21.contains (Motif.block s 21 i) = !Motif.missing s 21 i := by
    rw [Bool.eq_iff_iff,table21,Std.HashSet.contains_ofList,List.contains_iff_mem,dictionary21]
    simp only [List.mem_map,List.mem_range,Motif.missing,Bool.not_not,List.any_eq_true,
      beq_iff_eq]
    apply exists_congr; intro j; exact and_congr Iff.rfl eq_comm
  rw [Mark.fee,hist20,mark_read,z,pay21,mem]
  cases Motif.missing s 21 i <;> rfl

theorem sum_cost (s : State) (m n : Nat) :
    Mark.cost pay21 (m+n) s = Mark.cost pay21 m s + Mark.cost pay21 n (Mark.run m s) := by
  induction m generalizing s with
  | zero => simp [Mark.run,Mark.cost]
  | succ m ih => rw [Nat.succ_add,Mark.cost,ih,Mark.cost,Mark.run,Nat.add_assoc]

theorem cost21 (s : State) (n : Nat) :
    Mark.cost pay21 (n+20) s = Mark.cost pay21 20 s + Motif.defects s 21 n := by
  induction n with
  | zero => simp [Motif.defects]
  | succ n ih =>
    have one (t : State) : Mark.cost pay21 1 t = Mark.fee pay21 t := by simp [Mark.cost]
    rw [Nat.succ_add,sum_cost s (n+20) 1,ih,one,charged]
    simp only [Motif.defects,List.range_succ,List.filter_append,List.length_append,
      List.filter_cons,List.filter_nil]
    cases Motif.missing s 21 n <;> simp [Nat.add_assoc]

theorem bound21 {s : State} (ok : Certified s) (n : Nat) :
    Motif.defects s 21 n ≤ fuel+20 := by
  obtain ⟨e,standard,cap⟩ := ok
  have endBound : Mark.cost pay21 (e+20) s ≤ fuel+20 := by
    rw [sum_cost]
    exact Nat.add_le_add cap (cost_le _ _)
  by_cases he : e ≤ n
  · rw [Motif.defects_stable _ _ _ _ standard he]
    rw [cost21] at endBound
    omega
  · rw [show e+20=n+20+(e-n) by omega,sum_cost,cost21] at endBound
    omega

private theorem filter_union (xs : List Nat) (p a b : Nat → Bool)
    (h : ∀ i, p i = true → a i = true ∨ b i = true) :
    (xs.filter p).length ≤ (xs.filter a).length + (xs.filter b).length := by
  induction xs with
  | nil => simp
  | cons i xs ih =>
    have q := h i
    cases ep : p i <;> cases ea : a i <;> cases eb : b i <;>
      simp [ep,ea,eb] at q ⊢ <;> omega

def alert (s : State) (r i : Nat) : Bool :=
  ((List.range r).any fun j => Motif.missing s 21 (i+j))

theorem alert_bound {s : State} (ok : Certified s) (n r : Nat) :
    ((List.range n).filter (alert s r)).length ≤ r*(fuel+20) := by
  induction r with
  | zero => simp [alert]
  | succ r ih =>
    have z : ((List.range n).filter (fun i => Motif.missing s 21 (i+r))).length ≤
        Motif.defects s 21 (n+r) := by
      clear ih
      induction n with
      | zero => simp
      | succ n ih =>
        rw [Nat.succ_add]
        unfold Motif.defects at *
        rw [List.range_succ,List.range_succ (n:=n+r),List.filter_append,List.filter_append,
          List.length_append,List.length_append]
        cases ep : Motif.missing s 21 (n+r) <;> simp [List.filter,ep,ih]
    rw [Nat.succ_mul]
    refine Nat.le_trans (filter_union _ _ _ _ ?_) (Nat.add_le_add ih (Nat.le_trans z (bound21 ok _)))
    intro i h
    simpa only [alert,List.range_succ,List.any_append,List.any_cons,List.any_nil,
      Bool.or_false,Bool.or_eq_true] using h

def bound (r : Nat) : Nat := (r-21+1)*(fuel+20)

theorem defects_le {s : State} (ok : Certified s) (n r : Nat) :
    Motif.defects s r n ≤ bound r := by
  have h : ∀ i, Motif.missing s r i → alert s (r-21+1) i := by
    intro i bad
    rw [←Bool.not_eq_false]
    intro no
    have reads : ∀ j, j ≤ r-21 → Motif.missing s 21 (i+j) = false := by
      intro j hj
      apply Bool.eq_false_iff.mpr
      intro x
      have y : alert s (r-21+1) i =
          true := List.any_eq_true.mpr ⟨j,List.mem_range.mpr (by omega),x⟩
      rw [no] at y
      contradiction
    obtain ⟨p,hp,g⟩ := recover _ reads
    exact (Motif.missing_iff _ _ _).mp bad ⟨p,hp,fun t ht => g t (by omega)⟩
  have cover : (List.range n).filter (Motif.missing s r) =
      ((List.range n).filter (alert s (r-21+1))).filter (Motif.missing s r) := by
    rw [List.filter_filter]
    apply List.filter_congr
    intro i _
    cases z : Motif.missing s r i
    · simp
    · simp [h i z]
  rw [Motif.defects,cover]
  exact Nat.le_trans (List.length_filter_le ..) (alert_bound ok n _)

end Langton.Exclusion
