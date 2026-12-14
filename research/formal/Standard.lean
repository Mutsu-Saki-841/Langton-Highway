import Std

/-! The classical 104-read word, in the phase first realized at time 9977
on the initially white grid (right on white). Digits are in reading order. -/
namespace Langton

def word : List Nat :=
  [1, 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 
   1, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 
   1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 1, 
   0, 0, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1, 1, 0]

def letter (j : Nat) : Nat := word[j % 104]?.getD 0

/-- The ten cyclic reads starting at offset j, most significant bit first. -/
def window10 (j : Nat) : Nat :=
  (List.range 10).foldl (fun w i => 2*w + letter (j+i)) 0

def dictionary : List Nat := (List.range 104).map window10

def illegal (j : Nat) : Nat := if dictionary.contains j then 0 else 1

theorem length_word : word.length = 104 := by decide

theorem dictionary_size : dictionary.eraseDups.length = 84 := by native_decide

theorem letter_period (j : Nat) : letter (j+104) = letter j := by
  simp [letter]

end Langton
