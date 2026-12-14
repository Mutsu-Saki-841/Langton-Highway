import MainEntry

/-! A five-site normalized witness. Its first 71 readings are checked
against the real tape. One quarter-turn then aligns the remaining
road with the previously proved infinite standard trajectory. -/
namespace Langton.Nine
open Entry Windows Guard
set_option maxRecDepth 60000
set_option maxHeartbeats 100000000

def fiveCells : List Point := [(-2,1),(-1,-3),(-1,0),(0,-3),(2,-3)]
def five : State := ⟨origin,fun p => fiveCells.contains p⟩
def first71 : Word := [false,false,false,false,true,true,false,false,false,false,true,true,false,true,false,false,false,false,true,false,false,false,false,true,true,true,true,false,true,false,false,false,false,true,false,true,true,true,true,false,false,false,false,true,false,false,false,false,true,false,false,true,false,false,false,false,true,false,true,true,false,false,false,false,true,true,false,false,false,false,true]

def toRoad (p : Point) : Point := (-3-p.2,p.1)
def fRoad : Frame := ⟨(0,-3),1⟩

theorem toRoadIff (p q : Point) : toRoad p=q ↔ p=fRoad.place q := by
  rcases p with ⟨x,y⟩
  rcases q with ⟨u,v⟩
  simp [toRoad,fRoad,Frame.place,add]
  omega

theorem mapped (l : List Point) (p : Point) :
    (l.map toRoad).contains p = l.contains (fRoad.place p) := by
  apply Bool.eq_iff_iff.mpr
  simp [List.mem_map,toRoadIff]

def finalCells := out (0,0) 0 fiveCells first71

theorem fiveData :
    first71.length = 71 ∧ fiveCells.Nodup ∧ fiveCells.length = 5 ∧
    forward everywhere 3 (0,0) 0 fiveCells first71 = true ∧
    ending (0,0) 0 first71 = ((0,-3),1) ∧
    compareOn roadway (finalCells.map toRoad) Thirteen.cells = true := by decide

theorem fiveMass : Mass five 5 :=
  ⟨fiveCells,fiveData.2.1,fiveData.2.2.1,fun _ => List.contains_iff_mem⟩

theorem fiveFinite : Thirteen.FiniteInk five :=
  ⟨fiveCells,fun _ a => List.contains_iff_mem.mp a⟩

private theorem fiveTail (t : State) (p : t.head.pos = (0,-3)) (d : t.head.dir = 1)
    (paint : Matches t everywhere finalCells []) : Recurs t 0 := by
  let localState : State := ⟨origin,fun q => t.tape (fRoad.place q)⟩
  have same : reads localState = reads t := by
    apply frameReads fRoad
    · exact ⟨show 0 < 4 by decide,p,by rw [d]; rfl⟩
    · exact fun _ => rfl
  have aligned : Aligned localState (0,0) Thirteen.ink Thirteen.road := by
    refine ⟨rfl,rfl,?_⟩
    intro q hq
    have ok := compareSound fiveData.2.2.2.2.2 q (show roadway q = true from decide_eq_true hq)
    rw [mapped] at ok
    rw [show add (0,0) q=q by simp [add]]
    change t.tape (fRoad.place q) = _
    rw [paint _ rfl,ok]
    simp [Thirteen.ink]
  intro i
  rw [← same,Nat.zero_add]
  exact Thirteen.forever _ _ aligned _

theorem fiveWord : Complete five first71 0 := by
  obtain ⟨_,_,_,go,last,_⟩ := fiveData
  have start : Matches five everywhere fiveCells [] := by
    intro q _
    simp [five]
  obtain ⟨hit,p,d,paint⟩ := play five everywhere 3 (0,0) 0 fiveCells [] first71
      rfl rfl start (by simp) go
  rw [last] at p d
  exact ⟨hit,fiveTail _ p d paint⟩

theorem fiveEntry : Exact five 71 := by
  have e := fiveWord
  have eq : first71.take 70 ++ [true] = first71 := by decide
  rw [← eq] at e
  have a := lastBit e
  rwa [show (first71.take 70).length+1=71 by decide] at a

#print axioms fiveEntry
end Langton.Nine
