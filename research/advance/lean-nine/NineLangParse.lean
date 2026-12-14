import NineLangCore

/-! Enumerate eleven earlier bits before the marker and then at most
61 future bits. Both gates only reject physically impossible extensions.
The optional collision offset merely suggests a cheap direct check. -/
namespace Langton.Nine
open Windows Entry
set_option maxRecDepth 80000
set_option maxHeartbeats 160000000
set_option exponentiation.threshold 512

def alphabet : List Token := [.a,.b,.c,.d,.e]
def accepted (u : Word) := alphabet.any (fun x => u == tok x)

def hint : Nat → Option Nat
  | 15 => some 21
  | 20 => some 26
  | 21 => some 27
  | 33 => some 7
  | 41 => some 47
  | 46 => some 52
  | 47 => some 37
  | 48 => some 38
  | 49 => some 47
  | 50 => some 56
  | 55 => some 61
  | 58 => some 0
  | _ => none

def forwardOK (h u : Word) :=
  let w := h++u
  accept9 (lastBits w 9) &&
    match hint u.length with
    | none => true
    | some i => !clash w i

def grow (h : Word) : Nat → Word → Bool
  | 0, u => accepted u
  | n+1, u => accepted u ||
    ((!forwardOK h (u++[false]) || grow h n (u++[false])) &&
     (!forwardOK h (u++[true]) || grow h n (u++[true])))

def backwardOK (w : Word) := accept9 (w.take 9) && !clash w 0

def back : Nat → Word → Bool
  | 0, w => grow w 61 []
  | n+1, w =>
    (!backwardOK (false::w) || back n (false::w)) &&
    (!backwardOK (true::w) || back n (true::w))

theorem allReturns : back 11 mark = true := by decide

theorem tokenEnds (x : Token) : (mark++tok x).drop (tok x).length = mark := by
  cases x <;> decide

#print axioms allReturns
end Langton.Nine
