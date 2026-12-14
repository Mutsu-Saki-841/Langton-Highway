import Main13

/-!
An optimal local observation threshold for propagation of the exceptional
14-factor.  The implication needs 100 legal 13-starts; 99 do not suffice
even on a 23-site input at the origin.
-/
namespace Langton.Thirteen
open Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 60000000

theorem badCode {s : State} (h : pack (reads s) 14 = 14871) : ¬ atStart s 14 := by
  rintro ⟨p,hp,H⟩
  have eq : pack (reads s) 14 = code p 14 := (agrees _ (readSmall s) p 14).mpr H
  have no : ∀ j : Fin 104, code j 14 ≠ 14871 := by decide
  exact no ⟨p,hp⟩ (eq.symm.trans h)

theorem propagate {s : State} (front : Front s 100) (bad : ¬ atStart s 14) :
    (∀ i, i < 28 → reads s i = push i) ∧ ¬ atStart (run 28 s) 14 := by
  rcases classifyFront front with ok|left|right
  · exact False.elim (bad ok)
  · exact False.elim (noLeftFront front left)
  · obtain ⟨word,next⟩ := forcedFront front right
    exact ⟨word,badCode next⟩

def edgeCells : List Point :=
  [(-1,-1),(-1,0),(0,-2),(0,0),(1,0),(2,-1),(2,0),(2,3),(3,-1),(3,1),
   (3,2),(3,3),(4,0),(4,3),(5,2),(5,4),(6,-1),(6,0),(6,1),(6,2),(6,4),(7,2),(7,3)]

def edgeTape (p : Point) : Bool := edgeCells.contains p
def edgeSeed : State := ⟨origin,edgeTape⟩
def edgeBits (i : Nat) : Nat := (2356486041476238059284128241162116 / 2^(110-i))%2

def edgePhase (i : Nat) : Nat :=
  if i=0 then 65 else if i ≤ 26 then i+22 else (i+37)%104

theorem edgeFinite : FiniteInk edgeSeed :=
  ⟨edgeCells,fun _ h => List.contains_iff_mem.mp h⟩

theorem edgeSize : edgeCells.length = 23 ∧ edgeCells.Nodup := by decide

theorem edgeRead (i : Nat) (hi : i < 111) : reads edgeSeed i = edgeBits i := by
  have ok : ∀ j : Fin 111,
      predicted edgeBits edgeTape j (walk edgeBits 0 j).1 = decide (edgeBits j = 1) := by decide
  apply trackRead edgeSeed (0,0) edgeTape (fun _ => True) edgeBits _ 111 _ i hi
  · exact ⟨rfl,rfl,by intro q _; simp [edgeSeed,add]⟩
  · exact fun k hk => ⟨True.intro,ok ⟨k,hk⟩,by unfold edgeBits; omega⟩

theorem edgeFront : Front edgeSeed 99 := by
  have a : ∀ i : Fin 99, ∀ j : Fin 13,
      edgeBits (i.val+j.val) = letter (edgePhase i.val+j.val) := by decide
  intro i hi
  refine ⟨edgePhase i,by unfold edgePhase; split; · decide
                         split <;> omega,?_⟩
  intro j hj
  rw [reads,← run_split]
  change reads edgeSeed (i+j) = _
  rw [edgeRead _ (by omega)]
  exact a ⟨i,hi⟩ ⟨j,hj⟩

theorem edgeBad : ¬ atStart edgeSeed 14 := by
  apply badCode
  have eq : pack edgeBits 14 = 14871 := by decide
  rw [← eq]
  exact (pack_eq _ _ (readSmall _) (fun _ => by unfold edgeBits; omega) 14).mpr
    (fun i hi => edgeRead _ (by omega))

theorem edgeNext : atStart (run 28 edgeSeed) 14 := by
  have a : ∀ j : Fin 14, edgeBits (28+j.val) = letter (65+j.val) := by decide
  refine ⟨65,by decide,?_⟩
  intro j hj
  rw [reads,← run_split]
  change reads edgeSeed (28+j) = _
  rw [edgeRead _ (by omega)]
  exact a ⟨j,hj⟩

theorem localDepth (n : Nat) :
    (∀ s : State, Front s n → ¬ atStart s 14 → ¬ atStart (run 28 s) 14) ↔ 100 ≤ n := by
  constructor
  · intro h
    apply Classical.byContradiction
    intro small
    exact h edgeSeed (fun i hi => edgeFront i (by omega)) edgeBad edgeNext
  · intro le s h bad
    exact (propagate (s := s) (fun i hi => h i (by omega)) bad).2

theorem finiteLocalDepth (n : Nat) :
    (∀ s : State, FiniteInk s → Front s n → ¬ atStart s 14 →
       ¬ atStart (run 28 s) 14) ↔ 100 ≤ n := by
  constructor
  · intro h
    apply Classical.byContradiction
    intro small
    exact h edgeSeed edgeFinite (fun i hi => edgeFront i (by omega)) edgeBad edgeNext
  · intro le s _
    exact (localDepth n).mpr le s

#print axioms propagate
#print axioms edgeSize
#print axioms localDepth
#print axioms finiteLocalDepth

end Langton.Thirteen
