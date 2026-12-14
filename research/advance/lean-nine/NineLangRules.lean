import NineLangChain

/-! A suggested collision offset never rules out a word by itself.
The checks run the actual walk until the next visit. -/
namespace Langton.Nine
open Entry
set_option maxRecDepth 60000
set_option maxHeartbeats 150000000

def locate : List Token → Option Nat
  | [.a,.a,.a,.a] => some 3
  | [.a,.a,.b,.d] => some 4
  | [.a,.a,.c] => some 12
  | [.a,.a,.d] => some 3
  | [.a,.a,.e] => some 3
  | [.a,.b,.d,.c] => some 12
  | [.a,.c,.a,.e] => some 12
  | [.a,.d,.a,.b] => some 4
  | [.a,.d,.b,.d] => some 3
  | [.a,.d,.c,.a,.e] => some 4
  | [.a,.d,.d] => some 4
  | [.b,.a,.a,.a] => some 7
  | [.b,.a,.b,.d] => some 7
  | [.b,.a,.c] => some 15
  | [.b,.a,.d] => some 0
  | [.b,.a,.e] => some 0
  | [.b,.b,.d,.c] => some 15
  | [.b,.c,.a,.e] => some 15
  | [.b,.d,.a,.b] => some 7
  | [.b,.d,.a,.c] => some 0
  | [.b,.d,.b,.d] => some 3
  | [.b,.d,.c,.a,.e] => some 6
  | [.b,.d,.d] => some 7
  | [.b,.e,.a] => some 7
  | [.b,.e,.b] => some 7
  | [.b,.e,.c] => some 0
  | [.b,.e,.d] => some 61
  | [.b,.e,.e] => some 61
  | [.c,.a,.a,.a] => some 17
  | [.c,.a,.b,.d] => some 17
  | [.c,.a,.c] => some 25
  | [.c,.a,.d] => some 3
  | [.c,.b,.d,.c] => some 25
  | [.c,.c,.a,.e] => some 25
  | [.c,.d,.a,.b] => some 17
  | [.c,.d,.a,.c] => some 16
  | [.c,.d,.b,.d] => some 10
  | [.c,.d,.c,.a,.e] => some 10
  | [.c,.d,.d] => some 17
  | [.c,.e,.a] => some 17
  | [.c,.e,.b] => some 17
  | [.c,.e,.c] => some 16
  | [.c,.e,.d] => some 71
  | [.c,.e,.e] => some 71
  | [.d,.a,.a] => some 42
  | [.d,.a,.b,.d] => some 3
  | [.d,.a,.c,.d] => some 4
  | [.d,.a,.d] => some 43
  | [.d,.a,.e] => some 43
  | [.d,.b,.d,.c] => some 26
  | [.d,.c,.d,.a] => some 42
  | [.d,.c,.d,.b] => some 4
  | [.d,.c,.d,.c] => some 42
  | [.d,.d,.a] => some 42
  | [.d,.d,.b] => some 42
  | [.d,.d,.c] => some 42
  | [.d,.d,.c,.a,.e] => some 42
  | [.d,.d,.d] => some 42
  | [.d,.e] => some 42
  | [.e,.a,.e] => some 42
  | [.e,.d,.c,.a,.e] => some 43
  | [.e,.e] => some 43
  | _ => none

def survived (xs : List Token) : Bool :=
  match locate xs with
  | none => true
  | some i => !clash (mark ++ spell xs) i

theorem Carries.passes {xs : List Token} (h : Carries xs) : survived xs = true := by
  unfold survived
  split <;> simp [h.safe]

def age : Token → Token → Token → Nat
  | .a,.a,.a => 1
  | .a,.b,.d => 1
  | .a,.c,.a => 3
  | .a,.c,.b => 3
  | .a,.c,.c => 3
  | .a,.c,.d => 1
  | .a,.d,.a => 1
  | .a,.d,.b => 1
  | .a,.d,.c => 1
  | .b,.d,.a => 1
  | .b,.d,.c => 1
  | .c,.d,.a => 1
  | .d,.a,.b => 1
  | .d,.a,.c => 2
  | .d,.b,.d => 1
  | .d,.c,.d => 1
  | _,_,_ => 0

def four : List Token := [.a,.b,.c,.d]

def lower (x y z : Token) (n : Nat) : Bool :=
  !ok x y z && decide (age x y z < n)

def left (x y z : Token) : Bool := four.all fun t =>
  lower t x y (age x y z) || !survived [t,x,y,z]

def right (x y z : Token) : Bool := four.all fun t =>
  lower y z t (age x y z) || !survived [x,y,z,t]

def rule (x y z : Token) : Bool :=
  ok x y z || !survived [x,y,z] ||
    (decide (1 ≤ age x y z ∧ age x y z ≤ 3) && (left x y z || right x y z))

def beforeE (x : Token) : Bool :=
  ((x == .a) || !survived [x,.e] || alphabet.all (fun y => !survived [x,.e,y])) &&
  ((x == .c) || !survived [x,.a,.e]) &&
  ((x == .d) || (x == .e) || !survived [x,.c,.a,.e]) &&
  !survived [x,.d,.c,.a,.e]

theorem checkE : alphabet.all beforeE = true := by decide

theorem checkFour :
    four.all (fun x => four.all (fun y => four.all (fun z => rule x y z))) = true :=
  by decide

#print axioms checkE
#print axioms checkFour
end Langton.Nine
