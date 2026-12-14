import RadiusNearKernel
import ExCostFast

/-! From a packed length-21 observer to ordinary, start-indexed
    missing factors, for every shorter length. -/

namespace Langton.Exclusion.Radius

open Motif

theorem present (s : State) (r i : Nat) :
    missing s r i = false ↔
    ∃ a, a < 104 ∧ ∀ k, k < r → bit (run (i+k) s) = letter (a+k) := by
  rw [Bool.eq_false_iff,Ne,missing_iff,Classical.not_not]

theorem subword {s : State} {i r q j : Nat} (ok : missing s q i = false) (h : j+r ≤ q) :
    missing s r (i+j) = false := by
  obtain ⟨a,_,good⟩ := (present s q i).mp ok
  apply (present ..).mpr
  refine ⟨(a+j)%104,by omega,?_⟩
  intro k hk
  rw [Nat.add_assoc,good _ (by omega)]
  exact Blank.same_residue _ _ (by rw [Nat.mod_add_mod,Nat.add_assoc])

theorem nested (s : State) {r q : Nat} (le : r ≤ q) (n : Nat) :
    defects s r n ≤ defects s q n := by
  induction n with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    rw [Cost.defects_add,Cost.defects_add]
    refine Nat.add_le_add ih ?_
    have belongs : missing s q n = false → missing s r n = false :=
      fun h => subword (j:=0) h (by omega)
    cases p : missing s r n <;> cases b : missing s q n <;> simp [p,b] at belongs ⊢

theorem length_le (s : State) (r n : Nat) : defects s r n ≤ n := by
  simpa only [List.length_range] using
    List.length_filter_le (missing s r) (List.range n)

theorem stable {s e e'} (a : StandardFrom s e) (b : StandardFrom s e') (r : Nat) :
    defects s r e = defects s r e' := by
  rw [← defects_stable _ r e (e+e') a (by omega),
      defects_stable _ r e' (e+e') b (by omega)]

theorem pack_prefix (f : Nat → Nat) (bound : ∀ i, f i < 2)
    {r w : Nat} (hr : r ≤ w) :
    Windows.pack f w / 2^(w-r) = Windows.pack f r := by
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le hr
  clear hr
  rw [Nat.add_sub_cancel_left]
  induction d with
  | zero => simp
  | succ d ih =>
    rw [Nat.pow_succ',←Nat.div_div_eq_div_mul,←Nat.add_assoc,Windows.pack_succ]
    have := bound (r+d)
    rw [show (2*Windows.pack f (r+d) + f (r+d))/2 = Windows.pack f (r+d) by omega,ih]

theorem charge_formula {r : Nat} (hr : r ≤ 21) (s : State) (i : Nat) :
    charge r (block s 21 i) = if missing s r i then 1 else 0 := by
  have first : block s 21 i / 2^(21-r) = block s r i :=
    pack_prefix _ (fun j => Nat.lt_succ_of_le (Windows.bit_bound _)) hr
  have phases : (fun z => z / 2^(21-r)) ∘ cycle 21 = cycle r := by
    funext a
    exact pack_prefix _ (fun j => Nat.lt_succ_of_le (Windows.letter_bound _)) hr
  have eq : (words (2^(21-r))).contains (block s r i) = !missing s r i := by
    rw [Bool.eq_iff_iff,words,Std.HashSet.contains_ofList,List.contains_iff_mem,
      dictionary21,List.map_map,phases]
    simp only [List.mem_map,missing,Bool.not_not,List.any_eq_true,beq_iff_eq]
    apply exists_congr; intro j; exact and_congr Iff.rfl eq_comm
  simp only [charge,readFee,first,eq]
  cases missing s r i <;> rfl

theorem charge_zero {r u : Nat} (ok : u ∈ legal21) : charge r u = 0 := by
  have mem := List.mem_map_of_mem (f:=fun z => z / 2^(21-r)) ok
  rw [charge,readFee,if_pos]
  rwa [words,Std.HashSet.contains_ofList,List.contains_iff_mem]

theorem rewind {s e} (stop : Cost.Stop s e) (late : 20 ≤ e) :
    StandardFrom s (e-20) := by
  let i := e-20
  have last : block s 20 i = cycle 20 84 := by
    rw [← hist20,show i+20=e by omega]
    exact stop.suffix.trans (by decide)
  have past : ∀ k, k < 20 → bit (run (i+k) s) = letter (84+k) :=
    (Windows.pack_eq _ _ (fun _ => Windows.bit_bound _) (fun _ => Windows.letter_bound _) 20).mp last
  refine ⟨84,?_⟩
  intro k
  by_cases h : k < 20
  · exact past k h
  · rw [show e-20+k=e+(k-20) by omega,stop.read,
        show 84+k = k-20+104 by omega,letter_period]

def Small (s : State) (e : Nat) : Prop :=
  ∀ r, 5 ≤ r → r ≤ 21 → defects s r e ≤ peak r

def Direct (s : State) : Prop :=
  ∃ e ≤ cap, StandardFrom s e ∧ Small s e

theorem selected : ∀ i : Fin 22, 5 ≤ i.val →
    20 ≤ peak i.val ∧
    (i.val = 5 ∨ i.val = 10 ∨
      (representative i.val ∈ tests ∧ i.val ≤ representative i.val ∧
        representative i.val ≤ 21 ∧ peak (representative i.val) = peak i.val)) := by
  decide

end Langton.Exclusion.Radius
