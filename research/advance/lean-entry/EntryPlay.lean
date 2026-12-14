import EntryUnique

/-! A finite forward verifier with an arbitrary untouched set above the
verified strip. Colours outside the verified region are unconstrained. -/
namespace Langton.Entry
open Windows Guard
set_option maxRecDepth 40000
set_option maxHeartbeats 50000000

def repaint (l : List Point) (z : Point) (b : Bool) : List Point :=
  if b then l.filter (fun p => p != z) else z::l

theorem repaintHere (l : List Point) (z : Point) (b : Bool) :
    (repaint l z b).contains z = !b := by
  cases b <;> simp [repaint]

theorem repaintOther (l : List Point) (z q : Point) (b : Bool) (ne : q ≠ z) :
    (repaint l z b).contains q = l.contains q := by
  apply Bool.eq_iff_iff.mpr
  cases b <;> simp [repaint,ne]

def out (z : Point) (d : Nat) (l : List Point) : Word → List Point
  | [] => l
  | b::w => out (nextPos z d b) (turn d b) (repaint l z b) w

def forward (region : Point → Bool) (top : Int) (z : Point) (d : Nat)
    (l : List Point) : Word → Bool
  | [] => true
  | b::w => region z && decide (z.2 ≤ top) && (l.contains z == b) &&
      forward region top (nextPos z d b) (turn d b) (repaint l z b) w

def Matches (s : State) (region : Point → Bool) (l reserved : List Point) : Prop :=
  ∀ q, region q = true → s.tape q = (l.contains q || reserved.contains q)

theorem play (s : State) (region : Point → Bool) (top : Int) (z : Point)
    (d : Nat) (l reserved : List Point) (w : Word)
    (pos : s.head.pos = z) (dir : s.head.dir = d)
    (fits : Matches s region l reserved)
    (far : ∀ q, q ∈ reserved → top < q.2)
    (test : forward region top z d l w = true) :
    Block s w ∧ (run w.length s).head.pos = (ending z d w).1 ∧
    (run w.length s).head.dir = (ending z d w).2 ∧
    Matches (run w.length s) region (out z d l w) reserved := by
  induction w generalizing s z d l with
  | nil => exact ⟨rfl,pos,dir,fits⟩
  | cons b w ih =>
    rw [forward,Bool.and_eq_true,Bool.and_eq_true,Bool.and_eq_true,
        decide_eq_true_eq,beq_iff_eq] at test
    obtain ⟨⟨⟨inside,low⟩,hit⟩,more⟩ := test
    have empty : reserved.contains z = false := by
      apply Bool.eq_false_iff.mpr
      intro e
      have := far z (List.contains_iff_mem.mp e)
      omega
    have front : s.tape z = b := by rw [fits z inside,hit,empty,Bool.or_false]
    have a : black s = b := by rw [black,pos,front]
    have next : Matches (step s) region (repaint l z b) reserved := by
      intro q ok
      by_cases eq : q=z
      · subst q
        simp only [step,flip,pos,front,repaintHere,empty,Bool.or_false,↓reduceIte]
      · simp only [step,flip,pos,if_neg eq,repaintOther _ _ _ _ eq,fits q ok]
    have p : (step s).head.pos = nextPos z d b := by simp [step,nextHead,nextPos,pos,dir,a]
    have y : (step s).head.dir = turn d b := by simp [step,nextHead,dir,a]
    obtain ⟨word,rest⟩ := ih _ _ _ _ p y next more
    exact ⟨(blockCons _ _ _).mpr ⟨a,word⟩,rest⟩

def northZone (q : Point) : Bool := decide (0 ≤ q.2)
def roadway (q : Point) : Bool := decide (Thirteen.road q)
def up (q : Point) : Point := (q.1,q.2+2)
def down (q : Point) : Point := (q.1,q.2-2)

theorem upInjective (p q : Point) (eq : up p = up q) : p = q := by
  apply Prod.ext <;> simp [up] at * <;> omega

theorem upContains (l : List Point) (q : Point) :
    (l.map up).contains (up q) = l.contains q := by
  apply Bool.eq_iff_iff.mpr
  rw [List.contains_iff_mem,List.contains_iff_mem,List.mem_map]
  constructor
  · rintro ⟨p,h,e⟩
    rw [← upInjective p q e]
    exact h
  · exact fun h => ⟨q,h,rfl⟩

theorem downContains (l : List Point) (q : Point) :
    (l.map down).contains q = l.contains (up q) := by
  apply Bool.eq_iff_iff.mpr
  rw [List.contains_iff_mem,List.contains_iff_mem,List.mem_map]
  constructor
  · rintro ⟨p,h,rfl⟩
    simpa [up,down] using h
  · intro h
    exact ⟨up q,h,by simp [down,up]⟩

def compareOn (r : Point → Bool) (a b : List Point) : Bool :=
  (a.all fun q => !r q || b.contains q) &&
  (b.all fun q => !r q || a.contains q)

theorem compareSound {r : Point → Bool} {a b : List Point}
    (test : compareOn r a b = true) (q : Point) (hq : r q = true) :
    a.contains q = b.contains q := by
  rw [compareOn,Bool.and_eq_true] at test
  apply Bool.eq_iff_iff.mpr
  constructor
  · intro h
    simpa only [hq,Bool.not_true,Bool.false_or] using
      List.all_eq_true.mp test.1 q (List.contains_iff_mem.mp h)
  · intro h
    simpa only [hq,Bool.not_true,Bool.false_or] using
      List.all_eq_true.mp test.2 q (List.contains_iff_mem.mp h)

def centered (t : State) : State := ⟨origin,fun q => t.tape (up q)⟩

theorem centeredReads {t : State} (p : t.head.pos = (0,2)) (d : t.head.dir = 0) :
    reads (centered t) = reads t := by
  let f : Frame := ⟨(0,2),0⟩
  apply frameReads f
  · exact ⟨show 0 < 4 by decide,p,by rw [d]; rfl⟩
  · intro q
    change t.tape (add (0,2) q) = t.tape (up q)
    simp [add,up,Int.add_comm]

end Langton.Entry
