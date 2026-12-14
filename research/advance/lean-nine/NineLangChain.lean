import NineLangReturn
import NineAxis

/-! Assemble consecutive markers into an infinite sequence. Site i is
the real state at the beginning of a marker. A jump is by the length
of the return word, since that word includes the next marker. -/
namespace Langton.Nine
open Windows Entry Thirteen
set_option maxRecDepth 40000
set_option maxHeartbeats 60000000

structure Ready where
  board : State
  legal : Entry.Nine board
  marked : Block (run 11 board) mark

noncomputable def Ready.letter (t : Ready) := (hasReturn t.legal t.marked).choose

theorem Ready.read (t : Ready) : Block (run 11 t.board) (mark++tok t.letter) :=
  (hasReturn t.legal t.marked).choose_spec

noncomputable def Ready.next (t : Ready) : Ready :=
  ⟨run (tok t.letter).length t.board,tailNine t.legal _,by
    rw [← run_split,Nat.add_comm,run_split]
    exact nextMark t.read⟩

noncomputable def Ready.atTime (t : Ready) : Nat → Ready
  | 0 => t
  | i+1 => (t.atTime i).next

structure Chain where
  site : Nat → State
  name : Nat → Token
  jump : ∀ i, site (i+1) = run (tok (name i)).length (site i)
  label : ∀ i, Block (site i) (mark++tok (name i))

noncomputable def Ready.chain (t : Ready) : Chain where
  site := fun i => run 11 (t.atTime i).board
  name := fun i => (t.atTime i).letter
  jump := by
    intro i
    rw [Ready.atTime]
    change run 11 (run _ _) = _
    rw [← run_split,Nat.add_comm,run_split]
  label := fun i => (t.atTime i).read

theorem chainStart {s : State} (fin : FiniteInk s) (leg : Entry.Nine s) :
    ∃ c : Chain, ∃ j, c.site 0 = run j s := by
  obtain ⟨i,h⟩ := marker (finiteRun fin 11) (tailNine leg 11)
  rw [← run_split,Nat.add_comm,run_split] at h
  let start : Ready := ⟨run i s,tailNine leg i,h⟩
  exact ⟨start.chain,i+11,(run_split _ _ _).symm⟩

theorem Chain.reach (c : Chain) (i : Nat) :
    ∃ j, c.site i = run j (c.site 0) := by
  induction i with
  | zero => exact ⟨0,rfl⟩
  | succ i ih =>
    obtain ⟨j,e⟩ := ih
    exact ⟨j+(tok (c.name i)).length,by rw [c.jump,e,run_split]⟩

theorem Chain.finite (c : Chain) (fin : FiniteInk (c.site 0)) (i : Nat) :
    FiniteInk (c.site i) := by
  obtain ⟨j,e⟩ := c.reach i
  rw [e]
  exact finiteRun fin j

def span (a : Nat → Token) (i : Nat) : Nat → Word
  | 0 => []
  | n+1 => tok (a i) ++ span a (i+1) n

def spell : List Token → Word
  | [] => []
  | x::xs => tok x ++ spell xs

def Carries (xs : List Token) : Prop := ∃ s, Block s (mark ++ spell xs)

theorem Chain.word (c : Chain) (i n : Nat) :
    Block (c.site i) (mark++span c.name i n) := by
  induction n generalizing i with
  | zero =>
    rw [span,List.append_nil]
    exact ((blockAppend _ _ _).mp (c.label i)).1
  | succ n ih =>
    have next := ((blockAppend _ _ _).mp (ih (i+1))).2
    rw [c.jump,← run_split,Nat.add_comm] at next
    rw [span,← List.append_assoc,blockAppend,List.length_append]
    exact ⟨c.label i,next⟩

theorem Chain.three (c : Chain) (i : Nat) :
    Block (c.site i) (mark ++ tok (c.name i) ++ tok (c.name (i+1)) ++ tok (c.name (i+2))) := by
  simpa only [span,List.append_nil,List.append_assoc] using c.word i 3

theorem Chain.two (c : Chain) (i : Nat) :
    Carries [c.name i,c.name (i+1)] := ⟨c.site i,c.word i 2⟩

theorem Chain.triple (c : Chain) (i : Nat) :
    Carries [c.name i,c.name (i+1),c.name (i+2)] := ⟨c.site i,c.word i 3⟩

theorem Chain.four (c : Chain) (i : Nat) :
    Carries [c.name i,c.name (i+1),c.name (i+2),c.name (i+3)] := ⟨c.site i,c.word i 4⟩

theorem Chain.five (c : Chain) (i : Nat) :
    Carries [c.name i,c.name (i+1),c.name (i+2),c.name (i+3),c.name (i+4)] :=
  ⟨c.site i,c.word i 5⟩

theorem Carries.safe {xs : List Token} (h : Carries xs) (i : Nat) :
    clash (mark++spell xs) i = false := by
  obtain ⟨_,a⟩ := h
  exact noClash a i

#print axioms chainStart
end Langton.Nine
