import EntryTerminal

/-! High half-plane witnesses. The tail direction is y for A and x for D.
No assumption about the unobserved colours in the low half-plane is used. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 50000
set_option maxHeartbeats 80000000

def tile (east : Bool) : Word := if east then D else A
def phaseAt (east : Bool) : Nat := if east then 16 else 0
def heightAt (east : Bool) (p : Point) : Int := if east then p.1 else p.2
def displacement (east : Bool) : Point := if east then (2,0) else (0,2)
def thirty (east : Bool) : Word := tile east ++ (tile east).take 6
def pair (east : Bool) : List Point := if east then [(2,-1),(3,1)] else [(0,2),(-2,3)]

theorem tileLength (east : Bool) : (tile east).length = 24 := by cases east <;> rfl

abbrev Spine (s : State) (east : Bool) (n : Nat) :=
  Complete s (copies (tile east) n) (phaseAt east)

theorem spineZero {s : State} {b : Bool} (h : Spine s b 0) : Recurs s (phaseAt b) :=
  (completeNil _ _).mp h

theorem spineStep {s : State} {b : Bool} {n : Nat} (h : Spine s b (n+1)) :
    Block s (tile b) ∧ Spine (run (tile b).length s) b n :=
  (completeAppend _ _ _ _).mp h

theorem spineHead {s : State} {b : Bool} {n : Nat} (h : Spine s b n) :
    see 8 s = (tile b).take 8 := by
  cases n with
  | zero =>
    rw [(see_std s (phaseAt b) 8).mpr (fun i _ => spineZero h i)]
    cases b <;> decide
  | succ n =>
    have e := (spineStep h).1
    rw [← seeTake s 8 (tile b).length (by rw [tileLength]; decide),e]

theorem spineThirty {s : State} {b : Bool} {n : Nat} (h : Spine s b (n+1)) :
    Block s (thirty b) := by
  obtain ⟨first,next⟩ := spineStep h
  apply (blockAppend _ _ _).mpr
  rw [tileLength] at next
  refine ⟨first,?_⟩
  rw [Block,List.length_take,tileLength,show min 6 24=6 by decide,
      ← seeTake _ 6 8 (by decide),spineHead next,List.take_take]
  rfl

def High (s : State) (f : Frame) (b : Bool) (m : Nat) : Prop :=
  ∃ l : List Point, l.Nodup ∧ l.length = m ∧
    ∀ p, p ∈ l → 2 ≤ heightAt b p ∧ s.tape (f.place p) = true

def highCheck (b : Bool) (m : Nat) (w : Word) (l : List Point) : Prop :=
  l.Nodup ∧ l.length = m ∧
    l.all (fun q => decide (2 ≤ heightAt b q) && probe q (history w) == some true) = true

instance (b : Bool) (m : Nat) (w : Word) (l : List Point) :
    Decidable (highCheck b m w l) := by unfold highCheck; infer_instance

theorem highCheck.sound {b : Bool} {m : Nat} {s : State} {w : Word} {l : List Point}
    (test : highCheck b m w l) (h : Block s w) : High s (Frame.current s) b m := by
  obtain ⟨nodup,len,ok⟩ := test
  refine ⟨l,nodup,len,?_⟩
  intro p hp
  have a := List.all_eq_true.mp ok _ hp
  simp only [Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq] at a
  exact ⟨a.1,historyFits h p true a.2⟩

def baseZ : List Point := [(-4,2),(-3,2),(0,2)]
def baseA : List Point := [(-6,2),(-5,2),(-5,3),(-4,2),(-4,4),(-3,4),(-2,3),(0,2),(0,4)]
def baseD : List Point := [(2,1),(2,3),(3,0),(3,1),(3,2),(3,3),(4,0),(4,2),(5,1),(5,2),(6,2)]

theorem checkZ : highCheck false 3 (stdWord 0 104) baseZ := by decide
theorem checkA : highCheck false 9 (A ++ stdWord 0 104) baseA := by decide
theorem checkD : highCheck true 11 (stdWord 16 104) baseD := by decide

theorem probe_mem (p : Table) (q : Point) (c : Bool) (e : probe q p = some c) :
    (q,c) ∈ p := by
  induction p with
  | nil => contradiction
  | cons a p ih =>
    rcases a with ⟨u,b⟩
    rw [probe] at e
    split at e
    next h => subst u; rw [Option.some.inj e]; simp
    next => exact List.mem_cons.mpr (.inr (ih e))

theorem blockData (b : Bool) :
    ending (0,0) 0 (tile b) = (displacement b,0) ∧
    (history (tile b)).all (fun c => decide (heightAt b c.1 ≤ 3)) = true ∧
    highCheck b 2 (thirty b) (pair b) ∧
    (pair b).all (fun q => decide (heightAt b q ≤ 3)) = true := by
  cases b <;> decide

theorem shiftHeight (b : Bool) (q : Point) :
    heightAt b (add (displacement b) q) = heightAt b q + 2 := by
  cases b <;> simp [heightAt,add,displacement,Int.add_comm]

theorem currentShift {s : State} {f : Frame} {z : Point} (h : Pose f s z 0) (q : Point) :
    (Frame.current s).place q = f.place (add z q) := by
  rw [← f.shift]
  have e : s.head.dir%4=f.heading%4 := by simpa using h.heading
  simp only [Frame.place,Frame.current,Frame.move,h.pos,e]

theorem liftHigh {s : State} {b : Bool} {m : Nat}
    (h : Block s (thirty b))
    (old : High (run (tile b).length s) (Frame.current (run (tile b).length s)) b m) :
    High s (Frame.current s) b (m+2) := by
  obtain ⟨last,inside,fresh,small⟩ := blockData b
  have htile := ((blockAppend s (tile b) _).mp h).1
  obtain ⟨_,final,unchanged⟩ := inspect _ s _ _ _ (startPose s) htile
  rw [last] at final
  obtain ⟨t,distinct,len,far⟩ := old
  let move := add (displacement b)
  have moved : (t.map move).Nodup :=
    distinctMap distinct move (fun _ _ e => (add_cancel _ _ _).mp e)
  have transfer (q : Point) (hq : q ∈ t.map move) :
      4 ≤ heightAt b q ∧ s.tape ((Frame.current s).place q) = true := by
    obtain ⟨p,hp,rfl⟩ := List.mem_map.mp hq
    obtain ⟨high,black⟩ := far p hp
    have bound : 4 ≤ heightAt b (move p) := by unfold move; rw [shiftHeight]; omega
    have missed : probe (move p) (history (tile b)) = none := by
      cases e : probe (move p) (history (tile b)) with
      | none => rfl
      | some c =>
        have k : heightAt b (move p) ≤ 3 := of_decide_eq_true
          (List.all_eq_true.mp inside _ (probe_mem _ _ _ e))
        omega
    rw [currentShift final] at black
    exact ⟨bound,(unchanged _ missed).symm.trans black⟩
  obtain ⟨dis,n,ink⟩ := fresh
  refine ⟨t.map move ++ pair b,List.nodup_append.mpr ⟨moved,dis,?_⟩,?_,?_⟩
  · intro x hx y hy eq
    have ysmall : heightAt b y ≤ 3 := of_decide_eq_true (List.all_eq_true.mp small _ hy)
    have large := (transfer x hx).1
    rw [eq] at large
    omega
  · simp [len,n]
  · intro q hq
    rcases List.mem_append.mp hq with a|a
    · obtain ⟨high,bit⟩ := transfer _ a
      exact ⟨by omega,bit⟩
    · have z := List.all_eq_true.mp ink _ a
      simp only [Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq] at z
      exact ⟨z.1,historyFits h q true z.2⟩

theorem highA (s : State) (n : Nat) (h : Spine s false (n+1)) :
    High s (Frame.current s) false (7+2*(n+1)) := by
  induction n generalizing s with
  | zero =>
    have e : copies (tile false) (0+1) = A := by decide
    have w := h.withMore 104
    rw [e] at w
    exact checkA.sound w
  | succ n ih =>
    rw [show 7+2*(n.succ+1)=7+2*(n+1)+2 by omega]
    exact liftHigh (spineThirty h) (ih _ (spineStep h).2)

theorem highD (s : State) (n : Nat) (h : Spine s true n) :
    High s (Frame.current s) true (11+2*n) := by
  induction n generalizing s with
  | zero => exact checkD.sound (stdBlock (spineZero h) 104)
  | succ n ih =>
    rw [show 11+2*n.succ=11+2*n+2 by omega]
    exact liftHigh (spineThirty h) (ih _ (spineStep h).2)

end Langton.Entry
