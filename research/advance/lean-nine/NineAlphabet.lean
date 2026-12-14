import EntryFrame

/-! Shared alphabet, return words and the strict-descent interface.
All words are chronological and include the final copy of the marker.
A state supplied to Descent is at the first bit of the initial marker. -/
namespace Langton.Nine

inductive Token | a | b | c | d | e deriving Repr, DecidableEq, BEq

def mark : Entry.Word := [false,true,false,false,false,false,true,false]

def tok : Token → Entry.Word
  | .a => [false,false,false,true,true,true,true,false,true,false,false,false,false,true,false]
  | .b => [false,true,false,false,false,false,true,true,true,true,false,true,false,false,false,false,true,false]
  | .c => [true,true,true,true,false,false,false,false,true,false,false,true,false,false,false,false,true,true,true,true,false,true,false,false,false,false,true,false]
  | .d => [true,true,false,false,true,true,true,true,false,false,true,true,false,false,false,false,true,true,false,false,true,false,true,true,false,true,true,false,true,false,true,true,false,false,false,false,true,true,false,true,false,false,false,false,true,false]
  | .e => [true,true,false,false,true,true,true,true,false,false,true,true,false,false,false,false,true,true,false,false,true,false,true,true,false,true,true,false,true,false,true,true,false,false,false,false,true,true,false,true,true,false,false,false,false,true,true,false,false,false,false,true,true,false,true,false,false,false,false,true,false]

def ok : Token → Token → Token → Bool
  | .a,.a,.b => true
  | .a,.b,.a => true
  | .a,.b,.b => true
  | .a,.b,.c => true
  | .b,.a,.a => true
  | .b,.a,.b => true
  | .b,.b,.a => true
  | .b,.b,.b => true
  | .b,.b,.c => true
  | .b,.b,.d => true
  | .b,.c,.a => true
  | .b,.c,.b => true
  | .b,.c,.c => true
  | .b,.c,.d => true
  | .b,.d,.b => true
  | .c,.a,.a => true
  | .c,.a,.b => true
  | .c,.b,.a => true
  | .c,.b,.b => true
  | .c,.b,.c => true
  | .c,.b,.d => true
  | .c,.c,.a => true
  | .c,.c,.b => true
  | .c,.c,.c => true
  | .c,.c,.d => true
  | .c,.d,.b => true
  | .c,.d,.c => true
  | .d,.b,.a => true
  | .d,.b,.b => true
  | .d,.b,.c => true
  | .d,.c,.a => true
  | .d,.c,.b => true
  | .d,.c,.c => true
  | _,_,_ => false

def Descent : Prop :=
  ∃ F : State → Token → Token → Nat, ∀ (s : State) (x y z : Token),
    Thirteen.FiniteInk s → ok x y z = true →
    Entry.Block s (mark ++ tok x ++ tok y ++ tok z) →
    F (run (tok x).length s) y z < F s x y

end Langton.Nine
