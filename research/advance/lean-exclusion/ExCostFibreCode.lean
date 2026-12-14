import ExCostTiming

/-! Arithmetic decoder for the entire least finite tail of prices,
    without computing any additional trajectories. -/

namespace Langton.Exclusion.Cost.Fibre

def residues : List Nat := [0,12,16,23,26,33,36,37,38,54]

def isolatedFees (box : Bool) : List Nat :=
  if box then [8110,8147,8315,8605,8630] else [8110,8147,8255,8315,8605,8630]

def select (box : Bool) := if box then hot.take 5 else hot

def chosen (f : Nat) : (Shape × Nat × Nat) × Nat × Nat :=
  (schedule.find? fun z => z.1.2.1 == f).getD (([],0,0),0,0)

theorem selected {b z} (hz : z ∈ select b) :
    z ∈ hot ∧ (b = true → z ∈ hot.take 5) := by
  cases b
  · exact ⟨hz,by simp⟩
  · exact ⟨List.mem_of_mem_take (show z ∈ hot.take 5 from hz),fun _ => hz⟩

theorem single_code : ∀ b : Bool, ∀ z ∈ select b,
    z.2.1 ∈ isolatedFees b ∧ (chosen z.2.1).1 = z := by decide +kernel

theorem single_decode : ∀ b : Bool, ∀ f ∈ isolatedFees b,
    chosen f ∈ schedule ∧ (chosen f).1 ∈ select b ∧ (chosen f).1.2.1 = f ∧
    (chosen f).2.1 ≤ 320197 ∧ (chosen f).1.2.2 + 2475 < 21*f := by
  have cert : ∀ b, (isolatedFees b).all (fun f => decide (chosen f ∈ schedule ∧
      (chosen f).1 ∈ select b ∧ (chosen f).1.2.1 = f ∧
      (chosen f).2.1 ≤ 320197 ∧ (chosen f).1.2.2 + 2475 < 21*f)) = true := by decide +kernel
  exact fun b f hf => of_decide_eq_true (List.all_eq_true.mp (cert b) f hf)

def slot (r : Nat) := ((List.range 10).find? fun i => Motif.deepTotal i % 63 == r).getD 0

def index (f : Nat) :=
  slot (f%63) + 10*((f-Motif.deepTotal (slot (f%63)))/63)

theorem deep_slot : ∀ r ∈ residues, slot r < 10 ∧
    Motif.deepTotal (slot r) % 63 = r ∧ Motif.deepTotal (slot r) ≤ 3992 := by
  decide +kernel

theorem deep_code : ∀ i : Fin 10, Motif.deepTotal i.val % 63 ∈ residues ∧
    slot (Motif.deepTotal i.val % 63) = i.val ∧
    Deep.E i.val ≤ 110*Motif.deepTotal i.val ∧
    100*Motif.deepTotal i.val ≤ Deep.E i.val + 220000 ∧
    Deep.D i.val ≤ 22*Motif.deepTotal i.val ∧
    21*Motif.deepTotal i.val ≤ Deep.D i.val + 2475 := by
  decide +kernel

theorem split_deep (n : Nat) :
    Motif.deepTotal n = Motif.deepTotal (n%10) + 63*(n/10) ∧
    Deep.E n = Deep.E (n%10) + 6912*(n/10) ∧
    Deep.D n = Deep.D (n%10) + 1324*(n/10) := by
  simp [Motif.deepTotal,Deep.E,Deep.D,Nat.div_eq_of_lt
    (Nat.mod_lt n (by decide : (0:Nat)<10))]

theorem deep_decode {n f} (eq : Motif.deepTotal n = f) :
    f%63 ∈ residues ∧ index f = n := by
  have a := deep_code ⟨n%10,Nat.mod_lt _ (by decide)⟩
  dsimp only at a
  have mod : f%63 = Motif.deepTotal (n%10) % 63 := by
    have := (split_deep n).1; omega
  rw [mod]
  refine ⟨a.1,?_⟩
  rw [index,mod,a.2.1]
  have := (split_deep n).1
  omega

theorem deep_range (n : Nat) :
    Deep.E n ≤ 110*Motif.deepTotal n ∧
    100*Motif.deepTotal n ≤ Deep.E n + 220000 ∧
    Deep.D n ≤ 22*Motif.deepTotal n ∧
    21*Motif.deepTotal n ≤ Deep.D n + 2475 := by
  have a := (deep_code ⟨n%10,Nat.mod_lt _ (by decide)⟩).2.2
  dsimp only at a
  have := split_deep n
  omega

theorem decode {f} (large : 8012 ≤ f) (r : f%63 ∈ residues) :
    3 ≤ index f ∧ Motif.deepTotal (index f) = f := by
  obtain ⟨lt,congr,le⟩ := deep_slot _ r
  have which : index f%10 = slot (f%63) := by unfold index; omega
  have eq := (split_deep (index f)).1
  rw [which] at eq
  unfold index at *
  omega

def base (j : Fin 17) := Motif.shortTotal j (offset j)

def shortIndex (j : Fin 17) (f : Nat) := offset j + (f-base j)

theorem short_base : ∀ j : Fin 17, base j ≤ 979 ∧
    220*base j ≤ Short.E j (offset j)+164921 ∧
    47*base j ≤ Short.D j (offset j)+24894 := by decide +kernel

theorem short_total (j : Fin 17) (n : Nat) :
    Motif.shortTotal j (offset j+n) = base j+n := by
  simp [Motif.shortTotal,base,Nat.add_assoc]

theorem short_range (j : Fin 17) {f} (large : 8012 ≤ f) :
    110*f < Short.E j (shortIndex j f) ∧ 22*f < Short.D j (shortIndex j f) := by
  have := short_base j
  simp only [Short.E,Short.D,shortIndex] at *
  omega

set_option maxHeartbeats 1600000 in
theorem separate : ∀ j k : Fin 17,
    (Short.E j (offset j) + 220*base k = Short.E k (offset k) + 220*base j ∨
     Short.D j (offset j) + 47*base k = Short.D k (offset k) + 47*base j) → j = k := by
  decide +kernel

theorem short_decode (j k : Fin 17) {f} (large : 8012 ≤ f)
    (eq : Short.E j (shortIndex j f) = Short.E k (shortIndex k f) ∨
          Short.D j (shortIndex j f) = Short.D k (shortIndex k f)) : j = k := by
  apply separate
  have a := (short_base j).1
  have b := (short_base k).1
  simp only [Short.E,Short.D,shortIndex] at eq ⊢
  omega

end Langton.Exclusion.Cost.Fibre
