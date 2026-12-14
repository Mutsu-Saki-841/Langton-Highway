import EntryStrip

/-! Explicit finite seeds. The two raw starts face west and north,
respectively. An orientation-preserving isometry brings both starts to
the canonical origin and north heading. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 40000
set_option maxHeartbeats 50000000

def lead (odd : Bool) : Word := if odd then C else Q

def oldPoint (odd : Bool) : Point := if odd then (-1,0) else (-1,-1)

def oldDir (odd : Bool) : Nat := if odd then 3 else 0

def extras (odd : Bool) : List Point :=
  if odd then [(-2,1),(-1,-1)] else [(-2,1),(0,-1),(0,0)]

def moveToOrigin (odd : Bool) : Frame :=
  if odd then ⟨(0,-1),1⟩ else ⟨(1,1),0⟩

def oldCells (odd : Bool) (n : Nat) := extras odd ++ stack n

def raw (odd : Bool) (n : Nat) : State :=
  ⟨⟨oldPoint odd,oldDir odd,1⟩,fun p => (oldCells odd n).contains p⟩

def normalizedCells (odd : Bool) (n : Nat) : List Point :=
  (oldCells odd n).map (moveToOrigin odd).place

def normalized (odd : Bool) (n : Nat) : State :=
  ⟨origin,fun p => (normalizedCells odd n).contains p⟩

def load (odd : Bool) (n : Nat) := (if odd then 11 else 12)+2*n

theorem extraData (odd : Bool) :
    (extras odd).Nodup ∧ (extras odd).length = (if odd then 2 else 3) ∧
    (extras odd).all (fun q => decide (q.2 ≤ 1)) = true := by
  cases odd <;> decide

theorem cellData (odd : Bool) (n : Nat) :
    (normalizedCells odd n).Nodup ∧ (normalizedCells odd n).length = load odd n := by
  obtain ⟨dis,len,small⟩ := extraData odd
  obtain ⟨ok,number,far⟩ := stackData n
  have d : (oldCells odd n).Nodup := List.nodup_append.mpr ⟨dis,ok,by
    intro x hx y hy eq
    have a : x.2 ≤ 1 := of_decide_eq_true (List.all_eq_true.mp small _ hx)
    have b := far y hy
    rw [eq] at a
    omega⟩
  refine ⟨distinctMap d _ (moveToOrigin odd).inj,?_⟩
  rw [normalizedCells,List.length_map,oldCells,List.length_append,len,number,load]
  cases odd <;> simp <;> omega

theorem normalizedMass (odd : Bool) (n : Nat) : Mass (normalized odd n) (load odd n) :=
  ⟨_,(cellData odd n).1,(cellData odd n).2,fun _ => List.contains_iff_mem⟩

def everywhere (_ : Point) : Bool := true

theorem leadData (odd : Bool) :
    forward everywhere 1 (oldPoint odd) (oldDir odd) (extras odd) (lead odd) = true ∧
    ending (oldPoint odd) (oldDir odd) (lead odd) = ((0,0),0) ∧
    compareOn northZone (out (oldPoint odd) (oldDir odd) (extras odd) (lead odd)) toe = true :=
  by cases odd <;> decide

private theorem afterLead (odd : Bool) (n : Nat) (t : State)
    (pos : t.head.pos = (0,0)) (dir : t.head.dir = 0)
    (done : Matches t everywhere (out (oldPoint odd) (oldDir odd) (extras odd) (lead odd))
      (stack n)) : startA n t := by
  refine ⟨pos,dir,?_⟩
  intro q hq
  rw [done q rfl,compareSound (leadData odd).2.2 _ hq]

theorem rawWord (odd : Bool) (n : Nat) :
    Complete (raw odd n) (lead odd ++ copies A (n+1)) 0 := by
  have start : Matches (raw odd n) everywhere (extras odd) (stack n) := by
    intro q _
    exact List.contains_append
  have far (q : Point) (hq : q ∈ stack n) : 1 < q.2 := (stackData n).2.2 _ hq
  obtain ⟨go,last,_⟩ := leadData odd
  obtain ⟨w,p,d,done⟩ := play (raw odd n) everywhere 1 (oldPoint odd) (oldDir odd)
    _ _ (lead odd) rfl rfl start far go
  rw [last] at p d
  exact (completeAppend _ _ _ _).mpr ⟨w,stripRun n _ (afterLead odd n _ p d done)⟩

theorem rawPose (odd : Bool) (n : Nat) :
    Pose (moveToOrigin odd) (normalized odd n) (raw odd n).head.pos (raw odd n).head.dir := by
  change Pose (moveToOrigin odd) (normalized odd n) (oldPoint odd) (oldDir odd)
  cases odd <;> exact ⟨by decide,rfl,by simp [normalized,origin,oldDir,moveToOrigin]⟩

theorem rawReads (odd : Bool) (n : Nat) : reads (raw odd n) = reads (normalized odd n) := by
  apply frameReads (moveToOrigin odd) _ _ (rawPose odd n)
  intro q
  change ((oldCells odd n).map (moveToOrigin odd).place).contains ((moveToOrigin odd).place q) =
    (oldCells odd n).contains q
  apply Bool.eq_iff_iff.mpr
  rw [List.contains_iff_mem,List.contains_iff_mem,List.mem_map]
  constructor
  · rintro ⟨p,h,e⟩
    rw [← (moveToOrigin odd).inj p q e]
    exact h
  · exact fun h => ⟨q,h,rfl⟩

theorem normalizedPeak (odd : Bool) (n : Nat) : Peak (normalized odd n) (load odd n) := by
  have h := (rawWord odd n).transfer (rawReads odd n)
  refine ⟨n+1,by omega,?_⟩
  cases odd with
  | false => exact .inr ⟨by simp [load]; omega,h⟩
  | true => exact .inl ⟨by simp [load]; omega,h⟩

def cellsFor (m : Nat) := normalizedCells (decide (m%2=1)) ((m-11)/2)

def seed (m : Nat) : State := ⟨origin,fun p => (cellsFor m).contains p⟩

theorem exactLoad (m : Nat) (hm : 11 ≤ m) :
    load (decide (m%2=1)) ((m-11)/2) = m := by
  unfold load
  simp only [decide_eq_true_eq]
  split <;> omega

theorem seedData (m : Nat) (hm : 11 ≤ m) :
    (cellsFor m).Nodup ∧ (cellsFor m).length=m := by
  have d := cellData (decide (m%2=1)) ((m-11)/2)
  rw [exactLoad m hm] at d
  exact d

theorem seedPattern (m : Nat) (hm : 11 ≤ m) : Mass (seed m) m ∧ Peak (seed m) m := by
  have a := normalizedMass (decide (m%2=1)) ((m-11)/2)
  have b := normalizedPeak (decide (m%2=1)) ((m-11)/2)
  rw [exactLoad m hm] at a b
  exact ⟨a,b⟩

#print axioms seedPattern
end Langton.Entry
