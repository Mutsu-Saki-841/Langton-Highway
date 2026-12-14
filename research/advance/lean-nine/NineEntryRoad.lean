import NineEntryFamily

/-! Move the road frame by (-2,2) after one standard period.
At the last packet, the first 14 bits instead move it by (-1,3).
The reference half-road is forward closed under both translations. -/
namespace Langton.Nine
open Entry Windows Guard
set_option maxRecDepth 50000
set_option maxHeartbeats 90000000

def standard104 := stdWord 0 104
def switch14 := stdWord 0 14

def recentered (z : Point) (s : State) : State :=
  ⟨origin,fun q => s.tape (add z q)⟩

def subtract (z p : Point) : Point := (p.1-z.1,p.2-z.2)

theorem recentReads {z : Point} {t : State} (p : t.head.pos=z) (d : t.head.dir=0) :
    reads (recentered z t) = reads t := by
  let f : Frame := ⟨z,0⟩
  apply frameReads f
  · exact ⟨show 0<4 by decide,by change t.head.pos=f.place (0,0); rw [Frame.zero]; exact p,
           by rw [d]; rfl⟩
  · exact fun _ => rfl

theorem shiftContains (l : List Point) (z q : Point) :
    (l.map (subtract z)).contains q = l.contains (add z q) := by
  have sub (p : Point) : subtract z p = q ↔ p = add z q := by
    rcases p with ⟨x,y⟩
    rcases q with ⟨u,v⟩
    simp [subtract,add]
    omega
  apply Bool.eq_iff_iff.mpr
  simp [List.mem_map,sub]

theorem pullPacket (n : Nat) (q : Point) :
    (packet (n+1)).contains (add (-2,2) q) = (packet n).contains q := by
  have eq : subtract (-2,2) ∘ Thirteen.onward = id := by
    funext p
    simp [subtract,Thirteen.onward]
  rw [← shiftContains,packet,List.map_map,eq,List.map_id]

theorem stillRoad {q z : Point} (hq : roadway q = true) (hx : z.1 ≤ 0) (hy : 2 ≤ z.2) :
    roadway (add z q) = true := by
  simp only [roadway,decide_eq_true_eq,Thirteen.road,add] at *
  omega

theorem crossW :
    forward roadway 4 (0,0) 0 Thirteen.cells standard104 = true ∧
    ending (0,0) 0 standard104 = ((-2,2),0) ∧
    compareOn roadway ((out (0,0) 0 Thirteen.cells standard104).map (subtract (-2,2)))
       Thirteen.cells = true := by decide

theorem crossD :
    forward roadway 4 (0,0) 0 (Thirteen.cells++packet 0) switch14 = true ∧
    ending (0,0) 0 switch14 = ((-1,3),0) ∧
    compareOn roadway ((out (0,0) 0 (Thirteen.cells++packet 0) switch14).map (subtract (-1,3)))
       Thirteen.cells = true := by decide

private theorem afterW (n : Nat) (t : State)
    (paint : Matches t roadway (out (0,0) 0 Thirteen.cells standard104) (packet (n+1))) :
    atRoad (recentered (-2,2) t) n := by
  refine ⟨rfl,rfl,?_⟩
  intro q hq
  have e := compareSound crossW.2.2 q hq
  rw [shiftContains] at e
  change t.tape (add (-2,2) q) = _
  rw [paint _ (stillRoad hq (by decide) (by decide)),e,pullPacket]

private theorem afterD (t : State) (p : t.head.pos=(-1,3)) (d : t.head.dir=0)
    (paint : Matches t roadway (out (0,0) 0 (Thirteen.cells++packet 0) switch14) []) :
    Recurs t 0 := by
  have base : Aligned (recentered (-1,3) t) (0,0) Thirteen.ink Thirteen.road := by
    refine ⟨rfl,rfl,?_⟩
    intro q road
    have hq : roadway q = true := decide_eq_true road
    have e := compareSound crossD.2.2 q hq
    rw [shiftContains] at e
    rw [show add (0,0) q=q by simp [add]]
    change t.tape (add (-1,3) q) = _
    rw [paint _ (stillRoad hq (by decide) (by decide)),e]
    simp [Thirteen.ink]
  intro i
  rw [← recentReads p d,Nat.zero_add]
  exact Thirteen.forever _ _ base i

theorem stepW {s : State} {n : Nat} (h : atRoad s (n+1)) :
    Block s standard104 ∧ atRoad (recentered (-2,2) (run standard104.length s)) n ∧
      reads (recentered (-2,2) (run standard104.length s)) = reads (run standard104.length s) := by
  obtain ⟨go,last,_⟩ := crossW
  have hidden : ∀ q, q ∈ packet (n+1) → 4 < q.2 := by
    intro q hq
    have := packetFar _ _ hq
    omega
  obtain ⟨w,p,d,paint⟩ := play s roadway 4 _ _ _ _ standard104 h.1 h.2.1 h.2.2 hidden go
  rw [last] at p d
  exact ⟨w,afterW _ _ paint,recentReads p d⟩

theorem stepD {s : State} (h : atRoad s 0) : Complete s switch14 0 := by
  have begin : Matches s roadway (Thirteen.cells++packet 0) [] := by
    intro q hq
    simpa using h.2.2 _ hq
  obtain ⟨go,last,_⟩ := crossD
  obtain ⟨w,p,d,paint⟩ := play s roadway 4 _ _ _ [] switch14 h.1 h.2.1 begin (by simp) go
  rw [last] at p d
  exact ⟨w,afterD _ p d paint⟩

theorem passAlong (n : Nat) (s : State) (h : atRoad s n) :
    Complete s (copies standard104 n ++ switch14) 0 := by
  induction n generalizing s with
  | zero => exact stepD h
  | succ n ih =>
    obtain ⟨w,begin,e⟩ := stepW h
    rw [copies,List.append_assoc,completeAppend]
    exact ⟨w,(ih _ begin).transfer e⟩

theorem sixteenWord (n : Nat) :
    Complete (sixteen n) (first71 ++ copies standard104 n ++ switch14) 0 := by
  obtain ⟨p,atStart⟩ := firstPart n
  rw [List.append_assoc]
  exact ((completeAppend _ _ _ _).mpr ⟨p,passAlong n _ atStart⟩).transfer (sameSixteen n)

#print axioms sixteenWord
end Langton.Nine
