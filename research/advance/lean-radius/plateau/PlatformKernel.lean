import JointRayKernel

/-! Permanent control relative to the six-run witness down to
    radius 1754 and width 90182. A third, fourth or fifth run
    entails an additional bound on the base time. -/

namespace Langton.Exclusion.Radius.Joint.Early

def light (n a z : Nat) : Prop :=
  (a ≤ 208 ∧ z ≤ 2) ∨ (a ≤ 312 ∧ z ≤ 3 ∧ n ≤ 317000) ∨
    (a ≤ 416 ∧ z ≤ 4 ∧ n ≤ 260000) ∨ (a ≤ 520 ∧ z ≤ 5 ∧ n ≤ 202752)

instance (n a z : Nat) : Decidable (light n a z) := by unfold light; infer_instance

def scan (c : Int) : Nat → List Nat → List Nat → Job → Bool
  | 0, _, _, _ => false
  | k+1, tags, events, s =>
    if terminal c s then
      let m := s.hist/1048576
      s.lowLog == s.highLog && decide (20 ≤ cap-(k+1) ∧
        light (cap-(k+1)) (active events m).length (active tags m).length)
    else permitted c s && scan c k (record c s tags) (note c s events) (tick c s)

def primary (cells : Shape) : Bool :=
  deep 256 cells && match Joint.common with
    | none => false
    | some (s,_,tags,events) => scan 22 (cap-preSteps) tags events (lay cells s)

def alternate (cells : Shape) (c : Int) : Bool :=
  decide (22 ≤ c) && deep (c+4) cells && scan c cap [] [] (lay cells start)

def bridge (p : Site) (cells : Shape) : Bool :=
  decide (p.1 ≤ 0 ∧ p.2 ≤ 0) && fits cells && (primary cells || cuts.any (alternate cells))

def sixth (s : Shape) (p : Site) := s == decoded 0x597F && p == ((-146,-129) : Site)

def along (s : Shape) : Nat → Site → Bool
  | 0, p => sixth s p
  | n+1, p =>
    let cells := translates s p
    sixth s p || bridge p cells || (Radius.single cells && along s n (later p 1))

def rays (s : Shape) : Bool :=
  (boundary s).all fun p => special.contains (s,p) || along s tries p

end Langton.Exclusion.Radius.Joint.Early
