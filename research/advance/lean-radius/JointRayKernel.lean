import RadiusRayKernel

/-! A bound on the number of moving labels as a function of the
    observed five-letter cost. The two tilted comparisons cover very late ordinary roots. -/

namespace Langton.Exclusion.Radius.Joint

def slots (b : Nat) : Nat :=
  if b < 199 then 0 else if b < 227 then 1 else if b < 333 then 2 else
  if b < 522 then 3 else if b < 1419 then 4 else if b < 3823 then 5 else 6

def sufficient (p : Site) (e f : Nat) := decide (e ≤ 300183 ∨ 63*radius p ≤ 20*f)

def support (p : Site) (e f a z : Nat) := decide (
    (a ≤ 520 ∨ e ≤ 130800+312*radius p) ∧ z ≤ slots f ∧ a ≤ 104*slots f ∧
    (e ≤ 300183 ∨ (2*z ≤ slots f ∧ 2*a ≤ 104*slots f ∧
      40*e < 12007352 + 2434*radius p ∧
      63*(40*e) < 63*12007352 + 2434*(20*f))))

def note (c : Int) (s : Job) (events : List Nat) :=
  if band c s then s.hist/1048576 :: events else events

def active (events : List Nat) (m : Nat) := events.filter (fun t => t != m)

/-- band visits now falling in the final standard suffix are free at
    every length. They must be removed even if the chosen phase lies
    beyond both cuts. -/
def scan (p : Site) (f : Nat) (c : Int) : Nat → Nat → List Nat → List Nat → Job → Bool
  | 0, _, _, _, _ => false
  | k+1, a, tags, events, s =>
    if terminal c s then
      let m := s.hist/1048576
      s.lowLog == s.highLog && bounds p (cap-(k+1)) a tags.length &&
      support p (cap-(k+1)) f (active events m).length (active tags m).length
    else permitted c s &&
      scan p f c k (a+count c s) (record c s tags) (note c s events) (tick c s)

abbrev Root := Job × Nat × List Nat × List Nat

def pre : Nat → Nat → List Nat → List Nat → Job → Option Root
  | 0, a, tags, events, s => some (s,a,tags,events)
  | k+1, a, tags, events, s =>
    if decide (level (s.x,s.y) < 256) && permitted 22 s then
      pre k (a+count 22 s) (record 22 s tags) (note 22 s events) (tick 22 s)
    else none

def common := pre preSteps 0 [] [] start

def primary (p : Site) (f : Nat) (cells : Shape) : Bool :=
  deep 256 cells && match common with
    | none => false
    | some (s,a,tags,events) => scan p f 22 (cap-preSteps) a tags events (lay cells s)

def alternate (p : Site) (f : Nat) (cells : Shape) (c : Int) : Bool :=
  decide (22 ≤ c) && deep (c+4) cells && scan p f c cap 0 [] [] (lay cells start)

def bridge (p : Site) (f : Nat) (cells : Shape) : Bool :=
  fits cells && (primary p f cells || cuts.any (alternate p f cells))

def along (s : Shape) : Nat → Site → Bool
  | 0, _ => false
  | n+1, p =>
    let cells := translates s p
    (tryBoard cells 1 blankBytes).any fun z =>
      sufficient p z.1 z.2.1.toNat &&
      (bridge p z.2.1.toNat cells || along s n (later p 1))

def rays (s : Shape) : Bool :=
  (boundary s).all fun p => special.contains (s,p) || along s tries p

end Langton.Exclusion.Radius.Joint
