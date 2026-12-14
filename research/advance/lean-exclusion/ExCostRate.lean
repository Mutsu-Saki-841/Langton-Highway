import ExCostKernel
import ExConditional
import MotifFive

/-! Both charges are collected on a ten-bit suffix. Before the tenth
    read they are either suppressed or bounded by explicit padding.
    The certificate at a stop discharges all nine pending starts. -/

namespace Langton.Exclusion.Cost

def hist (s : State) (n : Nat) : Nat := (Mark.run n s).head.hist

theorem hist_step (s : State) (n : Nat) :
    hist s (n+1) = (2*hist s n + bit (run n s)) % 1048576 := by
  unfold hist
  rw [mark_run_last,←mark_read]
  rfl

theorem hist10 (s : State) (i : Nat) :
    hist s (i+10)%1024 = Motif.block s 10 i := by
  have aux (n : Nat) : hist s (i+n)%1024 =
      (2^n * hist s i + Motif.block s n i) % 1024 := by
    induction n with
    | zero => simp [Motif.block,Windows.pack]
    | succ n ih =>
      rw [show i+n.succ = i+n+1 by omega,hist_step,Nat.pow_succ,Nat.mul_comm (2^n) 2,
        Nat.mul_assoc,Motif.block,Windows.pack_succ]
      unfold Motif.block at ih
      omega
  have a := aux 10
  have b : Motif.block s 10 i < 2^10 :=
    Windows.pack_bound _ (fun _ => Windows.bit_bound _) _
  rw [show (2:Nat)^10 = 1024 from rfl] at a b
  omega

theorem ten_list : ten = (List.range 104).map (Motif.cycle 10) := by decide +kernel

theorem prefix5 (s : State) (i : Nat) :
    Motif.block s 10 i / 32 = Motif.block s 5 i := by
  unfold Motif.block
  rw [Windows.pack_succ _ 9,Windows.pack_succ _ 8,Windows.pack_succ _ 7,
      Windows.pack_succ _ 6,Windows.pack_succ _ 5]
  have := Windows.bit_bound (run (i+9) s)
  have := Windows.bit_bound (run (i+8) s)
  have := Windows.bit_bound (run (i+7) s)
  have := Windows.bit_bound (run (i+6) s)
  have := Windows.bit_bound (run (i+5) s)
  omega

theorem credit (s : State) (i : Nat) :
    f5 (hist s (i+10)) = (if Motif.missing s 5 i then 1 else 0) ∧
    f10 (hist s (i+10)) = (if Motif.missing s 10 i then 1 else 0) := by
  have eq : ten.contains (Motif.block s 10 i) = !Motif.missing s 10 i := by
    rw [Bool.eq_iff_iff,List.contains_iff_mem,ten_list]
    simp only [List.mem_map,Motif.missing,Bool.not_not,List.any_eq_true,beq_iff_eq]
    apply exists_congr; intro j; exact and_congr Iff.rfl eq_comm
  simp only [f5,f10,hist10,eq,prefix5,Motif.missing_five_eq_hit,Motif.hit,decide_eq_true_eq]
  cases Motif.missing s 10 i <;> simp

def score (s : State) (r n : Nat) := Motif.defects s r (n-9)

theorem defects_add (s : State) (r i : Nat) :
    Motif.defects s r (i+1) = Motif.defects s r i + if Motif.missing s r i then 1 else 0 := by
  simp only [Motif.defects,List.range_succ,List.filter_append,List.length_append,
    List.filter_cons,List.filter_nil]
  cases Motif.missing s r i <;> simp

theorem progress (s : State) (n : Nat) :
    score s 5 (n+1) = score s 5 n + (if 9 ≤ n then f5 (hist s (n+1)) else 0) ∧
    score s 10 (n+1) = score s 10 n + (if 9 ≤ n then f10 (hist s (n+1)) else 0) := by
  unfold score
  by_cases late : 9 ≤ n
  · let i := n-9
    have ok := credit s i
    rw [if_pos late,if_pos late,show n+1-9 = i+1 by omega,
        show hist s (n+1) = hist s (i+10) by rw [show n+1=i+10 by omega],
        ok.1,ok.2,defects_add,defects_add]
    exact ⟨rfl,rfl⟩
  · simp [late,show n+1-9=0 by omega,show n-9=0 by omega]

theorem cost_add (w : Nat → Nat) (s : State) (m n : Nat) :
    Mark.cost w (m+n) s = Mark.cost w m s + Mark.cost w n (Mark.run m s) := by
  induction m generalizing s with
  | zero => simp [Mark.run,Mark.cost]
  | succ m ih =>
    rw [Nat.succ_add,Mark.cost,ih,Mark.cost,Mark.run,Nat.add_assoc]

theorem cost_last (w : Nat → Nat) (s : State) (n : Nat) :
    Mark.cost w (n+1) s = Mark.cost w n s + Mark.fee w (Mark.run n s) := by
  rw [cost_add]
  simp [Mark.cost]

theorem fee_pair (s : State) (n : Nat) :
    Mark.fee f5 (Mark.run n s) = f5 (hist s (n+1)) ∧
    Mark.fee f10 (Mark.run n s) = f10 (hist s (n+1)) := by
  rw [hist_step,← mark_read]
  have eq (u : Nat) : u%1048576%1024 = u%1024 := by omega
  simp only [Mark.fee,hist,f5,f10,eq,and_self]

theorem raw (s : State) (n : Nat) :
    Mark.cost f5 n s = Mark.cost f5 (min n 9) s + score s 5 n ∧
    Mark.cost f10 n s = Mark.cost f10 (min n 9) s + score s 10 n := by
  induction n with
  | zero => exact ⟨rfl,rfl⟩
  | succ n ih =>
    by_cases late : 9 ≤ n
    · rw [Nat.min_eq_right late] at ih
      rw [Nat.min_eq_right (by omega : 9 ≤ n+1),cost_last f5 s n,cost_last f10 s n,ih.1,ih.2,
        (fee_pair s n).1,(fee_pair s n).2,(progress s n).1,(progress s n).2,
        if_pos late,if_pos late,Nat.add_assoc,Nat.add_assoc]
      exact ⟨rfl,rfl⟩
    · simp [Nat.min_eq_left (by omega : n+1 ≤ 9),score,show n+1-9=0 by omega,Motif.defects]

theorem padding (s : State) (n : Nat) :
    Mark.cost f5 n s ≤ n ∧ Mark.cost f10 n s ≤ n := by
  induction n generalizing s with
  | zero => exact ⟨Nat.le_refl _,Nat.le_refl _⟩
  | succ n ih =>
    have prev := ih (Mark.step s)
    rw [Mark.cost,Mark.cost]
    unfold Mark.fee f5 f10 at *
    split <;> split <;> omega

structure End (s : State) (e f g : Nat) : Prop where
  standard : StandardFrom s e
  five : Motif.defects s 5 e = f
  ten : Motif.defects s 10 e = g

theorem End.late {s e f g} (h : End s e f g) (n : Nat) (le : e ≤ n) :
    Motif.defects s 5 n = f ∧ Motif.defects s 10 n = g := by
  rw [Motif.defects_stable _ _ _ _ h.standard le,Motif.defects_stable _ _ _ _ h.standard le]
  exact ⟨h.five,h.ten⟩

theorem End.unique {s e f g t a b} (h : End s e f g) (k : End s t a b) :
    f = a ∧ g = b := by
  have p := h.late (e+t) (by omega)
  have q := k.late (e+t) (by omega)
  omega

def after : Nat → Nat
  | 0 => 199862
  | i+1 => (2*after i + letter i)%1048576

structure Stop (s : State) (e : Nat) : Prop where
  read : FixedFrom s e
  suffix : hist s e = 199862

theorem Stop.past {s e} (h : Stop s e) (i : Nat) : hist s (e+i) = after i := by
  induction i with
  | zero => exact h.suffix
  | succ i ih =>
    rw [show e+i.succ = e+i+1 by omega,hist_step,ih,h.read,after]

theorem Stop.result {s e} (h : Stop s e) :
    End s e (score s 5 e) (score s 10 e) := by
  have zero : ∀ i : Fin 9, f5 (after (i.val+1)) = 0 ∧ f10 (after (i.val+1)) = 0 := by
    decide +kernel
  have same (i : Nat) (hi : i ≤ 9) :
      score s 5 (e+i) = score s 5 e ∧ score s 10 (e+i) = score s 10 e := by
    induction i with
    | zero => exact ⟨rfl,rfl⟩
    | succ i ih =>
      have prev := ih (by omega)
      have good := zero ⟨i,by omega⟩
      dsimp only at good
      rw [show e+i.succ = e+i+1 by omega,(progress s _).1,(progress s _).2]
      simp only [Nat.add_assoc e i 1,h.past,good.1,good.2,ite_self,Nat.add_zero,prev.1,prev.2,and_self]
  have a := same 9 (Nat.le_refl _)
  simp only [score,Nat.add_sub_cancel] at a
  exact ⟨h.read.standard,a.1,a.2⟩


theorem small5 (u : Nat) : f5 u ≤ 1 := by unfold f5; split <;> decide
theorem small10 (u : Nat) : f10 u ≤ 1 := by unfold f10; split <;> decide

theorem rate_ok (u : Nat) :
    (rate (u%1024)).toNat = 2*f5 u + f10 u := by
  have le := small5 u
  have le' := small10 u
  have addr : u%1024 < fares.size := by simp [fares,ByteArray.size]; omega
  rw [rate,dif_pos addr]
  have rf : f5 (u%1024) = f5 u := by simp [f5]
  have rg : f10 (u%1024) = f10 u := by simp [f10]
  simp [fares,ByteArray.get,rf,rg]
  omega

theorem rates (u : Nat) :
    (rate (u%1024)).toNat/2 = f5 u ∧ (rate (u%1024)).toNat%2 = f10 u := by
  have := small10 u
  rw [rate_ok]
  omega

theorem coin_ok (u : UInt32) :
    (coin u).toNat = 2*f5 u.toNat + f10 u.toNat := by
  simp [coin,UInt32.toNat_mod,rate_ok]

theorem fares20 (u : Nat) :
    f5 (u%1048576) = f5 u ∧ f10 (u%1048576) = f10 u := by
  simp only [f5,f10,show u%1048576%1024 = u%1024 by omega,and_self]

end Langton.Exclusion.Cost
