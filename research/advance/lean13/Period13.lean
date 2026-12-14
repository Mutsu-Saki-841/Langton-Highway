import Finite13

/-! A finite tape realizing phase zero of W, checked without a blank-plane replay. -/
namespace Langton.Thirteen
open Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 60000000

def cells : List Point :=
  [(-6,0),(-5,0),(-5,1),(-4,0),(-4,2),(-3,-1),(-3,2),(-2,-1),(-2,1),
   (-1,1),(0,0),(0,1),(0,2)]

def ink (p : Point) := cells.contains p

def road (p : Point) : Prop :=
  p.1 ≤ 0 ∧ (0 ≤ p.2 ∨ (p.2 = -1 ∧ -3 ≤ p.1 ∧ p.1 ≤ -2))

instance (q : Point) : Decidable (road q) := by unfold road; infer_instance

def onward (q : Point) : Point := (q.1-2,q.2+2)

theorem roadClosed (q : Point) (h : road q) : road (onward q) := by
  simp only [road,onward] at *
  omega

theorem inkBox (q : Point) (h : ink q = true) : -6 ≤ q.1 ∧ q.2 ≤ 4 := by
  have inBox : cells.all (fun z => decide (-6 ≤ z.1 ∧ z.2 ≤ 4)) = true := by decide
  exact of_decide_eq_true (List.all_eq_true.mp inBox _ (List.contains_iff_mem.mp h))

theorem roadChecks (i : Nat) (hi : i < 104) : Check letter ink road i := by
  have a : ∀ j : Fin 104,
      road (walk letter 0 j).1 ∧
      predicted letter ink j (walk letter 0 j).1 = decide (letter j = 1) ∧
      letter j ≤ 1 := by decide
  exact a ⟨i,hi⟩

theorem roadEnd : walk letter 0 104 = ((-2,2),0) := by decide

theorem roadBox : ∀ i : Fin 104,
    -8 ≤ (walk letter 0 i).1.1 ∧ (walk letter 0 i).1.2 ≤ 4 := by decide

theorem roadTable : ∀ a : Fin 7, ∀ b : Fin 6,
    let p : Point := (-(a.val:Int),(b.val:Int)-1)
    road p → predicted letter ink 104 (onward p) = ink p := by decide

theorem roadTransfer (p : Point) (h : road p) :
    predicted letter ink 104 (onward p) = ink p := by
  rcases p with ⟨x,y⟩
  change x ≤ 0 ∧ (0 ≤ y ∨ (y = -1 ∧ -3 ≤ x ∧ x ≤ -2)) at h
  by_cases inner : -6 ≤ x ∧ y ≤ 4
  · have g := roadTable ⟨(-x).toNat,by omega⟩ ⟨(y+1).toNat,by omega⟩
    dsimp only at g
    rw [show -(((-x).toNat):Int)=x by omega,show (((y+1).toNat):Int)-1=y by omega] at g
    exact g h
  · have free : ∀ i, i < 104 → onward (x,y) ≠ (walk letter 0 i).1 := by
      intro i hi eq
      have b : -8 ≤ (walk letter 0 i).1.1 ∧ (walk letter 0 i).1.2 ≤ 4 :=
        roadBox ⟨i,hi⟩
      rw [← eq] at b
      dsimp only [onward] at b
      omega
    rw [untouched _ _ _ _ free]
    have clear (p : Point) (out : ¬ (-6 ≤ p.1 ∧ p.2 ≤ 4)) : ink p = false :=
      Bool.eq_false_iff.mpr (fun black => out (inkBox p black))
    exact (clear _ (by dsimp only [onward]; omega)).trans (clear _ inner).symm

theorem nextPeriod (s : State) (o : Point) (start : Aligned s o ink road) :
    Aligned (run 104 s) (add o (-2,2)) ink road := by
  obtain ⟨p,d,tape⟩ := track s o ink road letter start 104 roadChecks
  rw [roadEnd] at p d
  refine ⟨p,d,?_⟩
  intro q hq
  have e : add (add o (-2,2)) q = add o (onward q) := by
    apply Prod.ext <;> simp [onward,add] <;> omega
  rw [e,tape _ (roadClosed q hq),roadTransfer q hq]

theorem forever (s : State) (o : Point) (start : Aligned s o ink road) (i : Nat) :
    reads s i = letter i := by
  induction i using Nat.strongRecOn generalizing s o with
  | ind i ih =>
    by_cases short : i < 104
    · exact trackRead s o ink road letter start 104 roadChecks i short
    have g := ih (i-104) (by omega) _ _ (nextPeriod s o start)
    rw [show i = 104+(i-104) by omega,reads,run_split]
    rw [reads] at g
    rw [g,Nat.add_comm 104,letter_period]

#print axioms forever
end Langton.Thirteen
