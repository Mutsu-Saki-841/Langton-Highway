import EntryPlay

/-! The explicit half-strip. stack n is H_(n+1) in the mathematical proof.
The base step transfers to the previously verified W highway. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 40000
set_option maxHeartbeats 50000000

def toe : List Point := [(-2,1),(-1,1),(0,0),(0,1)]

def stack : Nat → List Point
  | 0 => baseA
  | n+1 => pair false ++ (stack n).map up

theorem pairData :
    (pair false).Nodup ∧ (pair false).length = 2 ∧
    (pair false).all (fun z => decide (2 ≤ z.2 ∧ z.2 ≤ 3)) = true := by decide

theorem baseData :
    baseA.Nodup ∧ baseA.length = 9 ∧ baseA.all (fun z => decide (2 ≤ z.2)) = true := by decide

theorem stackData (n : Nat) :
    (stack n).Nodup ∧ (stack n).length = 9+2*n ∧ ∀ p, p ∈ stack n → 2 ≤ p.2 := by
  induction n with
  | zero =>
    obtain ⟨dis,len,all⟩ := baseData
    exact ⟨dis,len,fun _ e => of_decide_eq_true (List.all_eq_true.mp all _ e)⟩
  | succ n ih =>
    obtain ⟨dis,len,far⟩ := ih
    obtain ⟨pd,pl,pb⟩ := pairData
    have moved (q : Point) (hq : q ∈ (stack n).map up) : 4 ≤ q.2 := by
      obtain ⟨z,h,rfl⟩ := List.mem_map.mp hq
      have := far z h
      unfold up
      omega
    have bounds (q : Point) (hq : q ∈ pair false) : 2 ≤ q.2 ∧ q.2 ≤ 3 :=
      of_decide_eq_true (List.all_eq_true.mp pb _ hq)
    rw [stack]
    refine ⟨List.nodup_append.mpr ⟨pd,distinctMap dis up upInjective,?_⟩,?_,?_⟩
    · intro x hx y hy e
      have a := (bounds x hx).2
      have b := moved y hy
      rw [e] at a; omega
    · rw [List.length_append,pl,List.length_map,len]; omega
    · intro q hq
      rcases List.mem_append.mp hq with k|k
      · exact (bounds q k).1
      · have := moved q k; omega

def startA (n : Nat) (s : State) : Prop :=
  s.head.pos = (0,0) ∧ s.head.dir = 0 ∧ Matches s northZone toe (stack n)

theorem firstA :
    forward northZone 3 (0,0) 0 (toe++baseA) A = true ∧
    ending (0,0) 0 A = ((0,2),0) ∧
    compareOn roadway ((out (0,0) 0 (toe++baseA) A).map down) Thirteen.cells = true :=
  by decide

theorem otherA :
    forward northZone 3 (0,0) 0 (toe++pair false) A = true ∧
    compareOn northZone ((out (0,0) 0 (toe++pair false) A).map down) toe = true :=
  by decide

private theorem fromFirst (t : State) (atEnd : t.head.pos=(0,2)) (north : t.head.dir=0)
    (paint : Matches t northZone (out (0,0) 0 (toe++baseA) A) []) : Recurs t 0 := by
  have cross := firstA.2.2
  have aligned : Aligned (centered t) (0,0) Thirteen.ink Thirteen.road := by
    refine ⟨rfl,rfl,?_⟩
    intro q hq
    have ok : northZone (up q) = true := by
      unfold Thirteen.road at hq
      rw [northZone,decide_eq_true_eq]; unfold up; omega
    have onRoad : roadway q = true := decide_eq_true hq
    have x := compareSound cross _ onRoad
    rw [downContains] at x
    have z : add (0,0) q = q := by simp [add]
    rw [z]
    change t.tape (up q) = _
    rw [paint _ ok,x]
    simp [Thirteen.ink]
  have eq : reads (centered t) = reads t := centeredReads atEnd north
  intro i
  change reads t i = _
  rw [← eq,Nat.zero_add]
  exact Thirteen.forever _ _ aligned _

theorem baseRun {s : State} (start : startA 0 s) : Complete s A 0 := by
  obtain ⟨pos,dir,colours⟩ := start
  have fits : Matches s northZone (toe++baseA) [] := by
    intro q hq
    simpa [stack] using colours q hq
  obtain ⟨go,last,_⟩ := firstA
  obtain ⟨hit,atEnd,north,paint⟩ := play s northZone 3 _ _ _ [] A pos dir fits (by simp) go
  rw [last] at atEnd north
  exact ⟨hit,fromFirst _ atEnd north paint⟩

private theorem fromOther (n : Nat) (t : State)
    (paint : Matches t northZone (out (0,0) 0 (toe++pair false) A) ((stack n).map up)) :
    startA n (centered t) := by
  have cross := otherA.2
  refine ⟨rfl,rfl,?_⟩
  intro q hq
  have ok : northZone (up q) = true := by
    simp only [northZone,decide_eq_true_eq,up] at hq ⊢
    omega
  have x := compareSound cross q hq
  rw [downContains] at x
  change t.tape (up q) = _
  rw [paint _ ok,x,upContains]

theorem insertA {s : State} {n : Nat} (start : startA (n+1) s) :
    Block s A ∧ startA n (centered (run A.length s)) ∧
    reads (centered (run A.length s)) = reads (run A.length s) := by
  obtain ⟨pos,dir,colours⟩ := start
  have fits : Matches s northZone (toe++pair false) ((stack n).map up) := by
    intro q hq
    simpa only [stack,List.contains_append,Bool.or_assoc] using colours q hq
  have above (q : Point) (hq : q ∈ (stack n).map up) : 3 < q.2 := by
    obtain ⟨z,hz,rfl⟩ := List.mem_map.mp hq
    have := (stackData n).2.2 z hz
    unfold up
    omega
  obtain ⟨go,_⟩ := otherA
  obtain ⟨hit,atEnd,north,paint⟩ := play s northZone 3 _ _ _ _ A pos dir fits above go
  rw [firstA.2.1] at atEnd north
  exact ⟨hit,fromOther n _ paint,centeredReads atEnd north⟩

theorem stripRun (n : Nat) (s : State) (start : startA n s) :
    Complete s (copies A (n+1)) 0 := by
  induction n generalizing s with
  | zero =>
    rw [show copies A (0+1)=A by decide]
    exact baseRun start
  | succ n ih =>
    obtain ⟨block,st,eq⟩ := insertA start
    rw [copies,completeAppend]
    exact ⟨block,(ih _ st).transfer eq⟩

#print axioms stripRun
end Langton.Entry
