import Tracks
namespace Langton.Guard
open Windows
set_option maxRecDepth 20000
set_option maxHeartbeats 20000000

/-- Ke's 28-step orbit, written from the phase used for the 13-bit example. -/
def axis (i : Nat) : Nat :=
  [0,0,1,0,1,1,1,1,0,0,0,0,1,0,0,1,0,0,0,0,1,1,1,1,0,1,0,0][i%28]?.getD 0

def south (p : Point) : Prop := p.2 ≤ 0

def stripe (p : Point) : Bool :=
  decide (((p.1=0 ∨ p.1=1) ∧ p.2 = -1) ∨
   (p.1=2 ∧ (p.2=0 ∨ (p.2 < 0 ∧ (p.2%4=1 ∨ p.2%4=2)))) ∨
   (p.1=3 ∧ p.2 < 0 ∧ p.2%4 ≠ 1))

theorem axisChecks (i : Nat) (hi : i < 28) : Check axis stripe south i := by
  have a : ∀ j : Fin 28, (walk axis 0 j).1.2 ≤ 0 ∧
       predicted axis stripe j (walk axis 0 j).1 = decide (axis j = 1) ∧ axis j ≤ 1 := by decide
  exact a ⟨i,hi⟩

theorem axisEnd : walk axis 0 28 = ((0,-4),0) := by decide

theorem axisTransfer (p : Point) (h : south p) :
    predicted axis stripe 28 (p.1,p.2-4) = stripe p := by
  obtain ⟨x,y⟩ := p
  change y ≤ 0 at h
  change predicted axis stripe 28 (x,y-4) = stripe (x,y)
  by_cases inside : 0 ≤ x ∧ x ≤ 3 ∧ -1 ≤ y
  · have a : ∀ u : Fin 4, ∀ v : Fin 2,
        predicted axis stripe 28 ((u.val:Int), -(v.val:Int)-4) =
          stripe ((u.val:Int), -(v.val:Int)) := by decide
    have q := a ⟨x.toNat,by omega⟩ ⟨(-y).toNat,by omega⟩
    dsimp only at q
    rw [show (x.toNat:Int)=x by omega, show -(((-y).toNat):Int) = y by omega] at q
    exact q
  · have region : ∀ i : Fin 28, 0 ≤ (walk axis 0 i).1.1 ∧ (walk axis 0 i).1.1 ≤ 3 ∧
        -5 ≤ (walk axis 0 i).1.2 := by decide
    have h' : ∀ i, i < 28 → (x,y-4) ≠ (walk axis 0 i).1 := by
      intro i hi eq
      have l : 0 ≤ (walk axis 0 i).1.1 ∧ (walk axis 0 i).1.1 ≤ 3 ∧
        -5 ≤ (walk axis 0 i).1.2 := region ⟨i,hi⟩
      rw [← eq] at l
      dsimp at l
      omega
    rw [untouched _ _ _ _ h']
    simp only [stripe,decide_eq_decide]
    omega

theorem nextBlock (s : State) (o : Point) (base : Aligned s o stripe south) :
    Aligned (run 28 s) (add o (0,-4)) stripe south := by
  obtain ⟨p,d,w⟩ := track s o stripe south axis base 28 axisChecks
  rw [axisEnd] at p d
  refine ⟨p,d,?_⟩
  intro q inside
  have h : south (q.1,q.2-4) := by unfold south at *; dsimp; omega
  have a := w _ h
  rw [axisTransfer q inside] at a
  have e : add (add o (0,-4)) q = add o (q.1,q.2-4) := by
    apply Prod.ext <;> simp [add] <;> omega
  exact (congrArg (run 28 s).tape e).trans a

theorem axisInfinite (s : State) (o : Point) (base : Aligned s o stripe south) (k : Nat) :
    reads s k = axis k := by
  induction k using Nat.strongRecOn generalizing s o with
  | ind k ih =>
    by_cases lt : k < 28
    · exact trackRead s o stripe south axis base 28 axisChecks k lt
    have h := ih (k-28) (by omega) _ _ (nextBlock s o base)
    rw [show k = 28+(k-28) by omega,reads,run_split]
    rw [reads] at h
    rw [h]
    unfold axis
    rw [show (28+(k-28))%28 = (k-28)%28 by omega]

def axisBoard : State := ⟨origin,stripe⟩
theorem actualAxis (i : Nat) : reads axisBoard i = axis i := by
  apply axisInfinite axisBoard (0,0)
  exact ⟨rfl,rfl,by intro q _; simp [axisBoard,add]⟩

def ph13 (i : Nat) :=
  [29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,64,65,23,24,25,26,27,28][i%28]?.getD 0

theorem allThirteen (i : Nat) : atStart (run i axisBoard) 13 := by
  have k : ∀ j : Fin 28, ph13 j < 104 ∧ ∀ t : Fin 13, axis (j+t.val) = letter (ph13 j+t.val) := by decide
  let j : Fin 28 := ⟨i%28,by omega⟩
  refine ⟨ph13 j,(k j).1,?_⟩
  intro t ht
  rw [reads,← run_split]
  change reads axisBoard (i+t) = _
  rw [actualAxis]
  have h : axis (j+t) = _ := (k j).2 ⟨t,ht⟩
  simpa only [axis,j,Nat.mod_add_mod] using h

theorem oneMissing : ¬ atStart (run 21 axisBoard) 14 := by
  intro h
  obtain ⟨j,hj,eq⟩ := h
  have x : ∀ i, i < 14 → axis (21+i) = letter (j+i) := by
    intro i hi
    rw [← actualAxis, reads,run_split]
    exact eq i hi
  have k := table14 ⟨j,hj⟩
  change admit14 (code j 14) = true at k
  have hb : ∀ i, axis (21+i) ≤ 1 := fun i => by rw [← actualAxis]; exact bit_bound _
  rw [← (agrees _ hb _ _).mpr x] at k
  have no : admit14 (pack (fun i => axis (21+i)) 14) = false := by decide
  exact Bool.noConfusion (no.symm.trans k)

#print axioms allThirteen
#print axioms oneMissing
end Langton.Guard
