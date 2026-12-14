import Std

/-!
Classical Langton ant, white turns right, black turns left.
The tape is the whole integer plane. The observed colours are read before
turning and flipping. The history register starts at 1 and retains a leading
sentinel followed by up to nine colours in chronological order.
-/

namespace Langton

abbrev Point := Int × Int
abbrev Tape := Point → Bool

structure Head where
  pos : Point
  dir : Nat
  hist : Nat
  deriving Repr, DecidableEq

structure State where
  head : Head
  tape : Tape

def origin : Head := ⟨(0, 0), 0, 1⟩

def height (p : Point) : Int := -p.1 - p.2
def low (c : Int) (a : Head) : Bool := decide (height a.pos < c)
def pushPoint (p : Point) : Point := (p.1 - 2, p.2 - 2)
def pullPoint (p : Point) : Point := (p.1 + 2, p.2 + 2)
def pushHead (a : Head) : Head := { a with pos := pushPoint a.pos }
def shift (s : State) : State := ⟨pushHead s.head, fun p => s.tape (pullPoint p)⟩

def black (s : State) : Bool := s.tape s.head.pos
def bit (s : State) : Nat := if black s then 1 else 0

def turn (dir : Nat) (b : Bool) : Nat :=
  (dir + if b then 3 else 1) % 4

def advance (p : Point) (dir : Nat) : Point :=
  match dir with
  | 0 => (p.1, p.2 + 1)
  | 1 => (p.1 + 1, p.2)
  | 2 => (p.1, p.2 - 1)
  | _ => (p.1 - 1, p.2)

def remember (hist b : Nat) : Nat :=
  if hist < 512 then 2 * hist + b else 512 + (2 * hist + b) % 512

def nextHead (a : Head) (b : Bool) : Head :=
  let d := turn a.dir b
  ⟨advance a.pos d, d, remember a.hist (if b then 1 else 0)⟩

def flip (p : Point) (w : Tape) : Tape :=
  fun q => if q = p then !(w p) else w q

def step (s : State) : State :=
  ⟨nextHead s.head (black s), flip s.head.pos s.tape⟩

def run : Nat → State → State
  | 0, s => s
  | n+1, s => run n (step s)

/-- The argument is an externally supplied table on the 1024 ten-bit words.
An unfilled history contributes nothing. -/
def fee (illegal : Nat → Nat) (s : State) : Nat :=
  if s.head.hist < 512 then 0 else illegal ((2 * s.head.hist + bit s) % 1024)

def cost (illegal : Nat → Nat) : Nat → State → Nat
  | 0, _ => 0
  | n+1, s => fee illegal s + cost illegal n (step s)

/-- A crossing is recorded at arrival, including position and observer. -/
def crossing (c : Int) (a b : Head) : List Head :=
  if low c a = low c b then [] else [b]

def crossings (c : Int) : Nat → State → List Head
  | 0, _ => []
  | n+1, s => crossing c s.head (step s).head ++ crossings c n (step s)

/-- Additive statistics count a step by its departure position. -/
def weight (f : State → Nat) : Nat → State → Nat
  | 0, _ => 0
  | n+1, s => f s + weight f n (step s)

def stripSteps (c : Int) (n : Nat) (s : State) : Nat :=
  weight (fun a => if low (c+4) a.head && !(low c a.head) then 1 else 0) n s

def stripCost (illegal : Nat → Nat) (c : Int) (n : Nat) (s : State) : Nat :=
  weight (fun a => if low (c+4) a.head && !(low c a.head) then fee illegal a else 0) n s

end Langton
