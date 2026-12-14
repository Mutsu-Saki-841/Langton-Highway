import MainEntry

/-! A normalized 13-cell witness with word 00 followed by W forever.
The first eight letters occur in W, the first nine do not, and the
suffix starting at index 1 is already standard. -/
namespace Langton.Nine
open Entry Windows Guard
set_option maxRecDepth 40000
set_option maxHeartbeats 60000000

def preRoad : State := ⟨⟨(1,-1),2,1⟩, Thirteen.ink⟩
def halfTurn : Frame := ⟨(1,-1),2⟩
def shortCells := Thirteen.cells.map halfTurn.place
def shortSeed : State := ⟨origin,fun q => shortCells.contains q⟩

theorem readyRoad : Aligned (step (step preRoad)) (0,0) Thirteen.ink Thirteen.road := by
  refine ⟨by decide,by decide,?_⟩
  intro q inside
  have out1 : q ≠ (0,-1) := by
    rintro rfl
    exact (by decide : ¬Thirteen.road (0,-1)) inside
  have out2 : q ≠ (1,-1) := by
    rintro rfl
    exact (by decide : ¬Thirteen.road (1,-1)) inside
  have one : (step preRoad).head.pos = (0,-1) := by decide
  have two : preRoad.head.pos = (1,-1) := rfl
  rw [show add (0,0) q=q by simp [add]]
  change flip (step preRoad).head.pos (flip preRoad.head.pos Thirteen.ink) q = _
  rw [one,two,flip,if_neg out1,flip,if_neg out2]

theorem shortReads : reads preRoad = reads shortSeed := by
  apply frameReads halfTurn
  · exact ⟨by decide,by decide,by decide⟩
  intro q
  change (Thirteen.cells.map halfTurn.place).contains (halfTurn.place q) = Thirteen.cells.contains q
  apply Bool.eq_iff_iff.mpr
  rw [List.contains_iff_mem,List.contains_iff_mem,List.mem_map]
  exact ⟨fun ⟨z,h,e⟩ => halfTurn.inj z q e ▸ h,fun h => ⟨q,h,rfl⟩⟩

theorem twoWhite : Complete shortSeed [false,false] 0 := by
  have first : Block preRoad [false,false] := by unfold Block; decide
  have all : Complete preRoad [false,false] 0 := by
    refine ⟨first,?_⟩
    intro i
    rw [Nat.zero_add]
    exact Thirteen.forever _ _ readyRoad i
  exact all.transfer shortReads

theorem shortMass : Mass shortSeed 13 :=
  ⟨shortCells,by decide,by decide,fun _ => List.contains_iff_mem⟩

theorem shortFinite : Thirteen.FiniteInk shortSeed :=
  ⟨shortCells,fun _ h => List.contains_iff_mem.mp h⟩

theorem shortStandard : StandardAt shortSeed 1 := by
  refine ⟨103,by decide,?_⟩
  intro n
  cases n with
  | zero => decide
  | succ n =>
    have tail : reads (run 2 shortSeed) n = letter (0+n) := twoWhite.2 n
    rw [← read_split] at tail
    rw [← read_split,show 1+(n+1)=2+n by omega,tail,
        show 103+(n+1)=0+n+104 by omega,letter_period]

theorem passEight : atStart shortSeed 8 := by
  refine ⟨72,by decide,(see_std _ _ _).mp ?_⟩
  decide

theorem missNine : ¬ atStart shortSeed 9 := by
  rw [← gate_iff]
  decide

theorem shortAfter (r i : Nat) (hi : 1 ≤ i) : atStart (run i shortSeed) r :=
  Thirteen.allFactors (shortStandard.later hi) r 0

theorem shortQuiet : Quiet shortSeed 8 := by
  apply (quietIff _ _).mpr
  intro i
  cases i with
  | zero => exact passEight
  | succ i => exact shortAfter _ _ (by omega)

theorem shortExact : Exact shortSeed 1 := by
  refine ⟨shortStandard,?_⟩
  intro i hi yes
  rw [show i=0 by omega] at yes
  exact missNine (Thirteen.allFactors yes 9 0)

theorem shortSharp :
    shortSeed.head = origin ∧ Mass shortSeed 13 ∧ Quiet shortSeed 8 ∧
    LastBad shortSeed 9 0 ∧ Exact shortSeed 1 :=
  ⟨rfl,shortMass,shortQuiet,⟨missNine,shortAfter 9⟩,shortExact⟩

theorem singleNine (n : Nat) : number shortSeed 9 (n+1) = 1 := by
  unfold number
  induction n with
  | zero => simp [total,charge,missNine,run]
  | succ n ih =>
    rw [nextTotal,ih]
    simp [charge,shortAfter 9 (n+1) (by omega)]

#print axioms shortSharp
#print axioms singleNine
end Langton.Nine
