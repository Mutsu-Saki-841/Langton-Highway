import NineEntryExamples

/-! A fixed 5-site set and a translated 11-site set. In the north-facing
frame at the end of the prefix, the prefix only reads rows ≤ 2. The
inserted sites start at row 3. Each extra period pushes them up by two
more rows, while that period only reads rows ≤ 4. -/
namespace Langton.Nine
open Entry Windows Guard
set_option maxRecDepth 60000
set_option maxHeartbeats 100000000

def extra11 : List Point :=
  [(3,1),(3,5),(3,6),(3,7),(4,1),(4,2),(4,3),(4,6),(5,1),(5,4),(5,5)]

def translate11 (n : Nat) (p : Point) : Point :=
  (p.1+2*(n:Int),p.2+2*(n:Int)-3)

def localFive := fiveCells.map toRoad
def packet : Nat → List Point
  | 0 => extra11.map (fun p => (-p.2,p.1))
  | n+1 => (packet n).map Thirteen.onward

def rawSixteen (n : Nat) : State :=
  ⟨⟨(-3,0),3,1⟩,fun q => (localFive++packet n).contains q⟩

def sixteenCells (n : Nat) : List Point := fiveCells ++ extra11.map (translate11 n)
def sixteen (n : Nat) : State := ⟨origin,fun q => (sixteenCells n).contains q⟩

theorem packetWorld (n : Nat) :
    (packet n).map fRoad.place = extra11.map (translate11 n) := by
  induction n with
  | zero => decide
  | succ n ih =>
    let move := fun p : Point => (p.1+2,p.2+2)
    have comm : fRoad.place ∘ Thirteen.onward = move ∘ fRoad.place := by
      funext p
      simp [fRoad,Frame.place,Thirteen.onward,add,move]
      omega
    have after : move ∘ translate11 n = translate11 (n+1) := by
      funext p
      simp [translate11,move]
      omega
    rw [packet,List.map_map,comm,← List.map_map,ih,List.map_map,after]

theorem sameSixteen (n : Nat) : reads (rawSixteen n) = reads (sixteen n) := by
  apply frameReads fRoad
  · exact ⟨show 3 < 4 by decide,rfl,show 0%4=(3+1)%4 by decide⟩
  intro q
  have e : (localFive++packet n).map fRoad.place = sixteenCells n := by
    rw [List.map_append,packetWorld,show localFive.map fRoad.place = fiveCells by decide]
    rfl
  change (sixteenCells n).contains (fRoad.place q) = (localFive++packet n).contains q
  apply Bool.eq_iff_iff.mpr
  rw [← e,List.contains_iff_mem,List.contains_iff_mem,List.mem_map]
  exact ⟨fun ⟨p,h,ep⟩ => fRoad.inj p q ep ▸ h,fun h => ⟨q,h,rfl⟩⟩

theorem sixteenMass (n : Nat) : Mass (sixteen n) 16 := by
  have distinct : (extra11.map (translate11 n)).Nodup :=
    distinctMap (by decide) _ (by
      intro x y h
      simp only [translate11,Prod.mk.injEq] at h
      apply Prod.ext <;> omega)
  have apart : ∀ p, p ∈ fiveCells → ∀ q, q ∈ extra11.map (translate11 n) → p ≠ q := by
    intro p hp q hq
    obtain ⟨r,hr,rfl⟩ := List.mem_map.mp hq
    have left : fiveCells.all (fun z => decide (z.1 ≤ 2)) = true := by decide
    have right : extra11.all (fun z => decide (3 ≤ z.1)) = true := by decide
    have a := of_decide_eq_true (List.all_eq_true.mp left _ hp)
    have b := of_decide_eq_true (List.all_eq_true.mp right _ hr)
    intro e
    rw [e] at a
    unfold translate11 at a
    omega
  refine ⟨sixteenCells n,List.nodup_append.mpr ⟨fiveData.2.1,distinct,apart⟩,?_,
    fun _ => List.contains_iff_mem⟩
  rw [sixteenCells,List.length_append,List.length_map]
  decide

theorem packetFar (n : Nat) (p : Point) (hp : p ∈ packet n) :
    3+2*(n:Int) ≤ p.2 := by
  induction n generalizing p with
  | zero =>
    have check : (packet 0).all (fun q => decide (3 ≤ q.2)) = true := by decide
    exact of_decide_eq_true (List.all_eq_true.mp check p hp)
  | succ n ih =>
    obtain ⟨q,hq,rfl⟩ := List.mem_map.mp hp
    have := ih q hq
    unfold Thirteen.onward
    omega

def atRoad (s : State) (n : Nat) : Prop :=
  s.head.pos = (0,0) ∧ s.head.dir = 0 ∧ Matches s roadway Thirteen.cells (packet n)

theorem lead71 :
    forward everywhere 2 (-3,0) 3 localFive first71 = true ∧
    ending (-3,0) 3 first71 = ((0,0),0) ∧
    compareOn roadway (out (-3,0) 3 localFive first71) Thirteen.cells = true := by decide

private theorem beginRoad (n : Nat) (t : State) (p : t.head.pos = (0,0)) (d : t.head.dir = 0)
    (paint : Matches t everywhere (out (-3,0) 3 localFive first71) (packet n)) :
    atRoad t n := by
  refine ⟨p,d,?_⟩
  intro q hq
  rw [paint _ rfl,compareSound lead71.2.2 _ hq]

theorem firstPart (n : Nat) :
    Block (rawSixteen n) first71 ∧ atRoad (run first71.length (rawSixteen n)) n := by
  have start : Matches (rawSixteen n) everywhere localFive (packet n) := by
    intro q _
    exact List.contains_append
  have hidden : ∀ q, q ∈ packet n → 2 < q.2 := by
    intro q hq
    have := packetFar n q hq
    omega
  obtain ⟨go,last,_⟩ := lead71
  obtain ⟨w,p,d,paint⟩ := play (rawSixteen n) everywhere 2 (-3,0) 3 _ _ first71
    rfl rfl start hidden go
  rw [last] at p d
  exact ⟨w,beginRoad _ _ p d paint⟩

#print axioms sixteenMass
end Langton.Nine
