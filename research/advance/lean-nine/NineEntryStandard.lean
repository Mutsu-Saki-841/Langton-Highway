import NineEntryCount

/-! Every mass from eleven onward supports a standard trajectory
already at time zero. A phase-0 road has 13 black sites. The first
four readings 1011 remove two, and arbitrarily many extra sites can
be placed safely to the east of the road. -/
namespace Langton.Nine
open Entry Windows Guard
set_option maxRecDepth 40000
set_option maxHeartbeats 60000000

def pad (k : Nat) : List Point := (List.range k).map (fun i : Nat => (1,(i:Int)+2))
def firstFour := stdWord 0 4
def base11 := out (0,0) 0 Thirteen.cells firstFour

def padded (k : Nat) : State :=
  ⟨origin,fun p => (Thirteen.cells++pad k).contains p⟩

def turnBack : Frame := ⟨(-2,0),2⟩
def longCells (k : Nat) := (base11++pad k).map turnBack.place
def longSeed (k : Nat) : State := ⟨origin,fun q => (longCells k).contains q⟩

theorem padData (k : Nat) :
    (pad k).Nodup ∧ (pad k).length=k ∧ ∀ q, q ∈ pad k → q.1 = 1 ∧ 2 ≤ q.2 := by
  unfold pad
  refine ⟨List.pairwise_map.mpr ?_,by simp,?_⟩
  · apply List.Pairwise.imp _ List.nodup_range
    intro i j ne eq
    apply ne
    have a := congrArg Prod.snd eq
    dsimp at a
    omega
  · intro p h
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp h
    exact ⟨rfl,by dsimp; omega⟩

theorem fourData :
    forward everywhere 1 (0,0) 0 Thirteen.cells firstFour = true ∧
    ending (0,0) 0 firstFour = ((-2,0),2) ∧
    base11.Nodup ∧ base11.length = 11 ∧ base11.all (fun z => decide (z.1 ≤ 0)) = true :=
  by decide

theorem longMass (k : Nat) : Mass (longSeed k) (11+k) := by
  obtain ⟨_,_,distinct,len,west⟩ := fourData
  obtain ⟨dis,size,east⟩ := padData k
  have nd : (base11++pad k).Nodup := by
    refine List.nodup_append.mpr ⟨distinct,dis,?_⟩
    intro p hp q hq e
    have a := of_decide_eq_true (List.all_eq_true.mp west p hp)
    have b := (east q hq).1
    rw [e,b] at a
    contradiction
  refine ⟨longCells k,distinctMap nd turnBack.place turnBack.inj,?_,
          fun _ => List.contains_iff_mem⟩
  rw [longCells,List.length_map,List.length_append,len,size]

theorem readyPadded (k : Nat) : Aligned (padded k) (0,0) Thirteen.ink Thirteen.road := by
  refine ⟨rfl,rfl,?_⟩
  intro p inside
  have ne : p ∉ pad k := by
    intro h
    have a := ((padData k).2.2 p h).1
    have b := inside.1
    omega
  simp [padded,Thirteen.ink,add,ne]

private theorem afterFour (k : Nat) (t : State)
    (p : t.head.pos=(-2,0)) (d : t.head.dir=2)
    (paint : Matches t everywhere base11 (pad k)) :
    reads t = reads (longSeed k) := by
  apply frameReads turnBack
  · exact ⟨by omega,by rw [p];rfl,by rw [d];exact (by decide : 0%4=(2+2)%4)⟩
  intro q
  rw [paint _ rfl,← List.contains_append]
  change ((base11++pad k).map turnBack.place).contains (turnBack.place q) =
    (base11++pad k).contains q
  apply Bool.eq_iff_iff.mpr
  rw [List.contains_iff_mem,List.contains_iff_mem,List.mem_map]
  exact ⟨fun ⟨z,h,e⟩ => turnBack.inj z q e ▸ h,fun h => ⟨q,h,rfl⟩⟩

theorem longStandard (k : Nat) : StandardAt (longSeed k) 0 := by
  have start : Matches (padded k) everywhere Thirteen.cells (pad k) :=
    fun _ _ => List.contains_append
  have hidden (p : Point) (hp : p ∈ pad k) : 1 < p.2 := ((padData k).2.2 _ hp).2
  obtain ⟨go,last,_⟩ := fourData
  obtain ⟨_,p,d,paint⟩ := play (padded k) everywhere 1 (0,0) 0 _ _ firstFour
    rfl rfl start hidden go
  rw [last] at p d
  have eq := afterFour k _ p d paint
  rw [show firstFour.length=4 by decide] at eq
  refine ⟨4,by decide,?_⟩
  intro i
  change reads (longSeed k) i = _
  rw [← eq,← read_split]
  exact Thirteen.forever _ _ (readyPadded k) _

theorem everyMass {m : Nat} (hm : 11 ≤ m) (r : Nat) :
    Admissible (longSeed (m-11)) m r ∧ Exact (longSeed (m-11)) 0 := by
  have mass := longMass (m-11)
  rw [show 11+(m-11)=m by omega] at mass
  have now := longStandard (m-11)
  exact ⟨⟨rfl,mass,(quietIff _ _).mpr (Thirteen.allFactors now r)⟩,
         ⟨now,by intro i hi; omega⟩⟩

def maximumTime (m r : Nat) : Nat := if 13 ≤ r then 0 else latest m

theorem Bridge.allMass (drop : Descent) (m r : Nat) (lo : 9 ≤ r) :
    (∃ t, Admissible t m r) ↔ 11 ≤ m := by
  constructor
  · rintro ⟨t,_,mass,q⟩
    obtain ⟨_,_,lower,_⟩ := Bridge.entryBound drop mass ((quietIff _ _).mp (cutQuiet q lo))
    exact lower
  · exact fun hm => ⟨_,(everyMass hm r).1⟩

theorem Bridge.allMax (drop : Descent) (m r : Nat) (hm : 11 ≤ m) (lo : 9 ≤ r) :
    (∃ t, Admissible t m r ∧ Exact t (maximumTime m r)) ∧
    (∀ t, Admissible t m r → ∃ i, Exact t i ∧ i ≤ maximumTime m r) := by
  unfold maximumTime
  split
  next large =>
    refine ⟨⟨_,everyMass hm r⟩,?_⟩
    intro t h
    have now := (longNow (asFinite h.2.1) large).mp h.2.2
    exact ⟨0,⟨now,by intro i hi; omega⟩,by omega⟩
  next small =>
    obtain ⟨legal,exactTime,all⟩ := Bridge.maximum drop m r hm lo (by omega)
    refine ⟨⟨_,legal,exactTime⟩,?_⟩
    intro t h
    obtain ⟨i,whenAt,bound,_⟩ := all t h
    exact ⟨i,whenAt,bound⟩

#print axioms longStandard
#print axioms everyMass
#print axioms Bridge.allMax
end Langton.Nine
