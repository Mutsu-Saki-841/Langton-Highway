import Branches13

/-! A path comparison of arbitrary length and seven physical conflicts. -/
namespace Langton.Thirteen
open Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 60000000

def value (v : Nat × Nat × Nat) (i : Nat) : Nat :=
  (v.2.1 / 2^(v.1-1-i)) % 2

def clash13 (d : Nat) (v : Nat × Nat × Nat) : Bool :=
  let f := value v
  let i := v.2.2
  let j := v.1-1
  let t := fun k => (walk f d k).1
  decide (v.1 ≤ 112 ∧ i < j ∧ j < v.1 ∧ t i = t j ∧ f i = f j) &&
    (List.range j).all (fun k => decide (k ≤ i ∨ t k ≠ t i))

theorem packed13 : obstructions.all (fun v => pack (value v) v.1 == v.2.1) = true := by
  decide

theorem collision13 : ∀ d : Fin 4, obstructions.all (clash13 d.val) = true := by
  decide

theorem pathAt (s : State) (g : Nat → Nat) (i : Nat)
    (h : ∀ j, j < i → reads s j = g j) :
    (run i s).head.pos = add s.head.pos (walk g (s.head.dir%4) i).1 ∧
    (run i s).head.dir % 4 = (walk g (s.head.dir%4) i).2 := by
  induction i with
  | zero => simp [run,walk,add]
  | succ i ih =>
    obtain ⟨a,b⟩ := ih (fun t ht => h t (by omega))
    have H : turn (run i s).head.dir (black (run i s)) =
             turn (walk g (s.head.dir%4) i).2 (decide (g i = 1)) := by
      rw [← h i (by omega), reads, bit_black,← b]
      simp [turn, Nat.add_mod]
    rw [run_last]
    simp only [walk,step,nextHead,H,a,add_step]
    exact ⟨True.intro,Nat.mod_mod _ _⟩

theorem noRejection (s : State) : rejected (pack (reads s) 112) ≠ true := by
  intro h
  obtain ⟨v,mem,c⟩ := List.any_eq_true.mp h
  have check := List.all_eq_true.mp (collision13 ⟨s.head.dir%4,by omega⟩) _ mem
  simp only [clash13,Bool.and_eq_true,decide_eq_true_eq,List.all_eq_true,List.mem_range] at check
  obtain ⟨⟨le,lt,top,hs,hh⟩,inter⟩ := check
  have num := beq_iff_eq.mp c
  rw [prefixCode _ (readSmall s) _ _ le] at num
  have packed := beq_iff_eq.mp (List.all_eq_true.mp packed13 _ mem)
  have wordEq : ∀ i, i < v.1 → reads s i = value v i :=
    (pack_eq _ _ (readSmall s) (fun j => by unfold value; omega) v.1).mp
      (num.trans packed.symm)
  have loc : ∀ i, i < v.1 → (run i s).head.pos =
      add s.head.pos (walk (value v) (s.head.dir%4) i).1 := by
    intro i hi
    exact (pathAt s _ i (fun j hj => wordEq j (by omega))).1
  have same : (run v.2.2 s).head.pos = (run (v.1-1) s).head.pos := by
    rw [loc _ (by omega),loc _ top,hs]
  have diff := alternating s _ _ lt same (by
    intro k hk htop
    rw [loc _ (by omega),loc _ (by omega),Ne,add_cancel]
    exact (inter k htop).resolve_left (by omega))
  exact diff ((wordEq _ (by omega)).trans (hh.trans (wordEq _ top).symm))

theorem noLeftFront {s : State} (h : Front s 100) : pack (reads s) 14 ≠ 6678 := by
  intro left
  exact noRejection s (follows rejected 14 98 (by decide)
    (fun i hi => h i (by omega)) (by rw [left]; exact leftCheck))

theorem noLeft {s : State} (h : Good s) : pack (reads s) 14 ≠ 6678 :=
  noLeftFront (h.front 100)

/-- The axial 28-word read from its unique bad fourteen-letter start. -/
def push (i : Nat) : Nat := axis (21+i)

theorem pushSmall (i : Nat) : push i ≤ 1 := by
  rw [push,← actualAxis]
  exact readSmall _ _

theorem forcedFront {s : State} (h : Front s 100) (right : pack (reads s) 14 = 14871) :
    (∀ i, i < 28 → reads s i = push i) ∧ pack (reads (run 28 s)) 14 = 14871 := by
  have yes : test112 (pack (reads s) 112) = true :=
    follows test112 14 98 (by decide) (fun i hi => h i (by omega))
      (by rw [right]; exact rightCheck)
  have top := beq_iff_eq.mp ((Bool.or_eq_true_iff.mp yes).resolve_right (noRejection s))
  have pre := prefixCode (reads s) (readSmall s) 112 42 (by decide)
  have head : pack push 42 = 3992042633751 := by decide
  have H : ∀ i, i < 42 → reads s i = push i :=
    (pack_eq _ _ (readSmall s) pushSmall 42).mp (pre.symm.trans (top.trans head.symm))
  refine ⟨fun i hi => H i (by omega),?_⟩
  have a : pack (fun i => push (28+i)) 14 = 14871 := by decide
  rw [← a]
  refine (pack_eq _ _ (readSmall _) (fun i => pushSmall (28+i)) 14).mpr ?_
  intro i hi
  rw [reads,← run_split]
  exact H _ (by omega)

theorem forced {s : State} (h : Good s) (right : pack (reads s) 14 = 14871) :
    (∀ i, i < 28 → reads s i = push i) ∧ pack (reads (run 28 s)) 14 = 14871 :=
  forcedFront (h.front 100) right

#print axioms forced

end Langton.Thirteen
