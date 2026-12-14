import EntryHigh

/-! Only the low cells of the terminal context can be modified by a
successful predecessor. A separate list certifies a lower bound on the
number of known black cells, even if some colours are not recorded. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 30000
set_option maxHeartbeats 60000000

inductive Kind | z | a | d deriving DecidableEq

def Kind.east : Kind → Bool | .d => true | _ => false
def Kind.locked : Kind → Bool | .a => false | _ => true
def Kind.minimum : Kind → Nat | .a => 1 | _ => 0
def Kind.compatible : Kind → Nat → Prop
  | .z,n => n=0
  | .a,n => 1 ≤ n
  | .d,_ => True

def Kind.depth : Kind → Nat | .z => 24 | .a => 47 | .d => 48
def Kind.high : Kind → Nat | .z => 3 | .a => 7 | .d => 11
def Kind.low : Kind → Nat | .z => 10 | .a => 4 | .d => 3

def Kind.table : Kind → Table
  | .z =>
    [((-8,1),false),((-7,0),false),((-7,1),false),((-6,0),true),((-6,1),false),
     ((-5,0),true),((-5,1),true),((-4,0),true),((-4,1),false),((-3,-1),true),
     ((-3,0),false),((-3,1),false),((-2,-1),true),((-2,0),false),((-2,1),true),
     ((-1,0),false),((-1,1),true),((0,0),true),((0,1),true)]
  | .a =>
    [((-3,0),false),((-3,1),false),((-2,0),false),((-2,1),true),
     ((-1,0),false),((-1,1),true),((0,0),true),((0,1),true),((-3,2),false)]
  | .d =>
    [((0,0),false),((0,1),false),((0,2),false),((1,-1),true),
     ((1,0),true),((1,1),true),((1,2),false),((2,2),false)]

theorem compatible_min {k : Kind} {n : Nat} (h : k.compatible n) : k.minimum ≤ n := by
  cases k <;> simp [Kind.compatible,Kind.minimum] at * <;> omega

def Low (b : Bool) (p : Table) (m : Nat) : Prop :=
  ∃ l : List Point, l.Nodup ∧ m ≤ l.length ∧
    ∀ q, q ∈ l → heightAt b q ≤ 1 ∧ probe q p = some true

def account (m : Nat) (b : Bool) (prev : Option Bool) : Nat :=
  if b then m+1 else if prev == some true then m-1 else m

theorem rootLow (k : Kind) : Low k.east k.table k.low := by
  let l := picked k.table (fun q => decide (heightAt k.east q ≤ 1))
  have test : l.Nodup ∧ k.low ≤ l.length := by unfold l; cases k <;> decide
  refine ⟨l,test.1,test.2,?_⟩
  intro q hq
  have e := picked_ok hq
  exact ⟨of_decide_eq_true e.1,e.2⟩

theorem Low.prepend {u : Bool} {p : Table} {m : Nat} (h : Low u p m)
    (q : Point) (b : Bool) (small : heightAt u q ≤ 1) (compatible : probe q p ≠ some b) :
    Low u ((q,b)::p) (account m b (probe q p)) := by
  obtain ⟨l,dis,len,ink⟩ := h
  cases b with
  | true =>
    have miss : q ∉ l := fun hq => compatible (ink q hq).2
    refine ⟨q::l,List.nodup_cons.mpr ⟨miss,dis⟩,Nat.succ_le_succ len,?_⟩
    intro z hz
    rcases List.mem_cons.mp hz with rfl|other
    · exact ⟨small,by simp [probe]⟩
    · have ne : z ≠ q := fun e => miss (e ▸ other)
      exact ⟨(ink _ other).1,by rw [probe,if_neg ne]; exact (ink _ other).2⟩
  | false =>
    refine ⟨l.erase q,dis.erase _,?_,?_⟩
    · rw [List.length_erase]
      by_cases hq : q ∈ l
      · simp [account,(ink _ hq).2,hq]; omega
      · simp [account,hq]
        split <;> omega
    · intro z hz
      have ne : z ≠ q := fun e => dis.not_mem_erase (e ▸ hz)
      have k := ink z (List.mem_of_mem_erase hz)
      exact ⟨k.1,by rw [probe,if_neg ne]; exact k.2⟩

theorem massLower {s : State} {f : Frame} {b : Bool} {p : Table} {l h m : Nat}
    (fit : Fits f s p) (small : Low b p l) (far : High s f b h)
    (mass : Mass s m) : h+l ≤ m := by
  obtain ⟨a,da,la,ta⟩ := small
  obtain ⟨c,dc,lc,tc⟩ := far
  have dis : (c++a).Nodup := List.nodup_append.mpr ⟨dc,da,by
    intro x hx y hy e
    have g := (tc x hx).1
    have k := (ta y hy).1
    rw [e] at g
    omega⟩
  have bound := mass.bound _ (distinctMap dis f.place f.inj) (by
    intro z hz
    obtain ⟨q,hq,rfl⟩ := List.mem_map.mp hz
    rcases List.mem_append.mp hq with x|x
    · exact (tc _ x).2
    · exact fit _ _ (ta _ x).2)
  rw [List.length_map,List.length_append,lc] at bound
  omega

def validRoot (k : Kind) (w : Word) : Bool :=
  k.table.all fun e => probe e.1 (history w) == some e.2

theorem rootData :
    validRoot .z (stdWord 0 104) = true ∧
    validRoot .a (thirty false) = true ∧
    validRoot .d (stdWord 16 104) = true ∧
    validRoot .d (thirty true) = true ∧
    probe (0,-1) (history D) = some false := by decide

theorem rootFits {s : State} {k : Kind} {w : Word} (test : validRoot k w = true)
    (h : Block s w) : Fits (Frame.current s) s k.table := by
  intro z b e
  have c := beq_iff_eq.mp (List.all_eq_true.mp test _ (probe_mem _ _ _ e))
  exact historyFits h z b c

structure Prepared (s : State) (k : Kind) (n : Nat) : Prop where
  fitted : Fits (Frame.current s) s k.table
  bulk : High s (Frame.current s) k.east (k.high+2*n)
  first : k.locked = true → n=0 ∨ s.tape ((Frame.current s).place (0,-1)) = false

theorem prepare (s : State) (k : Kind) (n : Nat)
    (compat : k.compatible n) (h : Spine s k.east n) : Prepared s k n := by
  obtain ⟨z,a,d0,d1,extra⟩ := rootData
  cases k with
  | z =>
    change n=0 at compat
    subst n
    have w : Block s (stdWord 0 104) := stdBlock (spineZero h) 104
    exact ⟨rootFits z w,checkZ.sound w,fun _ => .inl rfl⟩
  | a =>
    cases n with
    | zero => contradiction
    | succ n => exact ⟨rootFits a (spineThirty h),highA _ n h,by simp [Kind.locked]⟩
  | d =>
    have bulk := highD _ n h
    cases n with
    | zero => exact ⟨rootFits d0 (stdBlock (spineZero h) 104),bulk,fun _ => .inl rfl⟩
    | succ n =>
      have word : Block s D := (spineStep h).1
      exact ⟨rootFits d1 (spineThirty h),bulk,fun _ => .inr (historyFits word _ _ extra)⟩

end Langton.Entry
