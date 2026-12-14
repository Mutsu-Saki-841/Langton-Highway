import NineLangCore

/-! Small suffix graph excluding the marker. The generator only
suggests data. Each transition is checked against either a shorter
suffix, the marker itself, a failing nine-window or a real collision. -/
namespace Langton.Nine
open Entry
set_option maxRecDepth 50000
set_option maxHeartbeats 120000000
set_option exponentiation.threshold 512

def drift : Word := [false,false,false,false,true,true,false,true,true,false,false,false,false,true,true,false,false,false,false,true,true,false,true,true]

def driftBit (i : Nat) : Bool := drift[i%24]?.getD false

structure Node where
  suffix : Word
  rank : Nat
  phase : Nat
  zero : Nat
  one : Nat

abbrev Index := Fin 111

def node : Nat → Node
  | 0 => ⟨[false,false,false,false,true,false,false,false],13,0,6,111⟩
  | 1 => ⟨[false,false,false,false,true,false,false,true],16,0,7,111⟩
  | 2 => ⟨[false,false,false,false,true,false,true,true],93,0,8,9⟩
  | 3 => ⟨[false,false,false,false,true,true,false,false],49,0,10,15⟩
  | 4 => ⟨[false,false,false,false,true,true,false,true],38,0,16,17⟩
  | 5 => ⟨[false,false,false,false,true,true,true,true],8,0,18,111⟩
  | 6 => ⟨[false,false,false,true,false,false,false,false],12,0,111,19⟩
  | 7 => ⟨[false,false,false,true,false,false,true,false],15,0,20,111⟩
  | 8 => ⟨[false,false,false,true,false,true,true,false],66,0,21,111⟩
  | 9 => ⟨[false,false,false,true,false,true,true,true],28,0,111,23⟩
  | 10 => ⟨[false,false,false,true,true,false,false,false],29,18,11,111⟩
  | 11 => ⟨[false,false,false,true,true,false,false,false,false],29,19,111,12⟩
  | 12 => ⟨[false,false,false,true,true,false,false,false,false,true],29,20,111,13⟩
  | 13 => ⟨[false,false,false,true,true,false,false,false,false,true,true],29,21,14,111⟩
  | 14 => ⟨[false,false,false,true,true,false,false,false,false,true,true,false],29,22,111,29⟩
  | 15 => ⟨[false,false,false,true,true,false,false,true],48,0,38,111⟩
  | 16 => ⟨[false,false,false,true,true,false,true,false],5,0,39,111⟩
  | 17 => ⟨[false,false,false,true,true,false,true,true],37,0,40,111⟩
  | 18 => ⟨[false,false,false,true,true,true,true,false],7,0,111,42⟩
  | 19 => ⟨[false,false,true,false,false,false,false,true],11,0,111,44⟩
  | 20 => ⟨[false,false,true,false,false,true,false,false],14,0,45,111⟩
  | 21 => ⟨[false,false,true,false,true,true,false,false],65,0,111,47⟩
  | 22 => ⟨[false,false,true,false,true,true,false,true],43,0,111,48⟩
  | 23 => ⟨[false,false,true,false,true,true,true,true],27,0,49,111⟩
  | 24 => ⟨[false,false,true,true,false,false,false,false],53,0,111,25⟩
  | 25 => ⟨[false,false,true,true,false,false,false,false,true],52,0,111,26⟩
  | 26 => ⟨[false,false,true,true,false,false,false,false,true,true],51,0,27,111⟩
  | 27 => ⟨[false,false,true,true,false,false,false,false,true,true,false],50,0,28,29⟩
  | 28 => ⟨[false,false,true,true,false,false,false,false,true,true,false,false],49,0,111,15⟩
  | 29 => ⟨[false,false,true,true,false,false,false,false,true,true,false,true],29,23,16,30⟩
  | 30 => ⟨[false,false,true,true,false,false,false,false,true,true,false,true,true],29,0,31,111⟩
  | 31 => ⟨[false,false,true,true,false,false,false,false,true,true,false,true,true,false],29,1,32,111⟩
  | 32 => ⟨[false,false,true,true,false,false,false,false,true,true,false,true,true,false,false],29,2,33,111⟩
  | 33 => ⟨[false,false,true,true,false,false,false,false,true,true,false,true,true,false,false,false],29,3,34,111⟩
  | 34 => ⟨[false,false,true,true,false,false,false,false,true,true,false,true,true,false,false,false,false],29,4,111,35⟩
  | 35 => ⟨[false,false,true,true,false,false,false,false,true,true,false,true,true,false,false,false,false,true],29,5,111,36⟩
  | 36 => ⟨[false,false,true,true,false,false,false,false,true,true,false,true,true,false,false,false,false,true,true],29,6,37,111⟩
  | 37 => ⟨[false,false,true,true,false,false,false,false,true,true,false,true,true,false,false,false,false,true,true,false],29,7,111,79⟩
  | 38 => ⟨[false,false,true,true,false,false,true,false],47,0,111,51⟩
  | 39 => ⟨[false,false,true,true,false,true,false,false],4,0,53,111⟩
  | 40 => ⟨[false,false,true,true,false,true,true,false],36,0,55,111⟩
  | 41 => ⟨[false,false,true,true,true,true,false,false],59,0,111,58⟩
  | 42 => ⟨[false,false,true,true,true,true,false,true],6,0,59,111⟩
  | 43 => ⟨[false,true,false,false,false,false,true,false],98,0,60,61⟩
  | 44 => ⟨[false,true,false,false,false,false,true,true],10,0,111,63⟩
  | 45 => ⟨[false,true,false,false,true,false,false,false],13,0,64,111⟩
  | 46 => ⟨[false,true,false,true,true,false,false,false],34,0,74,111⟩
  | 47 => ⟨[false,true,false,true,true,false,false,true],64,0,111,88⟩
  | 48 => ⟨[false,true,false,true,true,false,true,true],42,0,90,111⟩
  | 49 => ⟨[false,true,false,true,true,true,true,false],26,0,91,111⟩
  | 50 => ⟨[false,true,true,false,false,false,false,true],57,0,111,97⟩
  | 51 => ⟨[false,true,true,false,false,true,false,true],46,0,111,98⟩
  | 52 => ⟨[false,true,true,false,false,true,true,true],62,0,111,100⟩
  | 53 => ⟨[false,true,true,false,true,false,false,false],3,0,101,111⟩
  | 54 => ⟨[false,true,true,false,true,false,true,true],37,0,102,111⟩
  | 55 => ⟨[false,true,true,false,true,true,false,false],35,0,103,111⟩
  | 56 => ⟨[false,true,true,false,true,true,false,true],40,0,104,111⟩
  | 57 => ⟨[false,true,true,true,true,false,false,false],24,0,108,111⟩
  | 58 => ⟨[false,true,true,true,true,false,false,true],58,0,111,109⟩
  | 59 => ⟨[false,true,true,true,true,false,true,false],5,0,110,111⟩
  | 60 => ⟨[true,false,false,false,false,true,false,false],19,0,0,1⟩
  | 61 => ⟨[true,false,false,false,false,true,false,true],94,0,111,2⟩
  | 62 => ⟨[true,false,false,false,false,true,true,false],55,0,3,4⟩
  | 63 => ⟨[true,false,false,false,false,true,true,true],9,0,111,5⟩
  | 64 => ⟨[true,false,false,true,false,false,false,false],12,0,111,19⟩
  | 65 => ⟨[true,false,false,true,false,true,true,false],44,0,111,22⟩
  | 66 => ⟨[true,false,false,true,true,false,false,false],54,0,67,111⟩
  | 67 => ⟨[true,false,false,true,true,false,false,false,false],53,0,111,68⟩
  | 68 => ⟨[true,false,false,true,true,false,false,false,false,true],52,0,111,69⟩
  | 69 => ⟨[true,false,false,true,true,false,false,false,false,true,true],51,0,70,111⟩
  | 70 => ⟨[true,false,false,true,true,false,false,false,false,true,true,false],50,0,28,111⟩
  | 71 => ⟨[true,false,false,true,true,true,true,false],60,0,41,111⟩
  | 72 => ⟨[true,false,true,false,false,false,false,true],1,0,111,111⟩
  | 73 => ⟨[true,false,true,false,true,true,false,false],35,0,46,111⟩
  | 74 => ⟨[true,false,true,true,false,false,false,false],33,0,111,75⟩
  | 75 => ⟨[true,false,true,true,false,false,false,false,true],32,0,111,76⟩
  | 76 => ⟨[true,false,true,true,false,false,false,false,true,true],31,0,77,111⟩
  | 77 => ⟨[true,false,true,true,false,false,false,false,true,true,false],30,0,78,79⟩
  | 78 => ⟨[true,false,true,true,false,false,false,false,true,true,false,false],29,17,10,111⟩
  | 79 => ⟨[true,false,true,true,false,false,false,false,true,true,false,true],29,8,16,80⟩
  | 80 => ⟨[true,false,true,true,false,false,false,false,true,true,false,true,true],29,9,81,111⟩
  | 81 => ⟨[true,false,true,true,false,false,false,false,true,true,false,true,true,false],29,10,82,111⟩
  | 82 => ⟨[true,false,true,true,false,false,false,false,true,true,false,true,true,false,false],29,11,83,111⟩
  | 83 => ⟨[true,false,true,true,false,false,false,false,true,true,false,true,true,false,false,false],29,12,84,111⟩
  | 84 => ⟨[true,false,true,true,false,false,false,false,true,true,false,true,true,false,false,false,false],29,13,111,85⟩
  | 85 => ⟨[true,false,true,true,false,false,false,false,true,true,false,true,true,false,false,false,false,true],29,14,111,86⟩
  | 86 => ⟨[true,false,true,true,false,false,false,false,true,true,false,true,true,false,false,false,false,true,true],29,15,87,111⟩
  | 87 => ⟨[true,false,true,true,false,false,false,false,true,true,false,true,true,false,false,false,false,true,true,false],29,16,78,111⟩
  | 88 => ⟨[true,false,true,true,false,false,true,true],63,0,111,52⟩
  | 89 => ⟨[true,false,true,true,false,true,false,true],38,0,111,54⟩
  | 90 => ⟨[true,false,true,true,false,true,true,false],41,0,111,56⟩
  | 91 => ⟨[true,false,true,true,true,true,false,false],25,0,57,111⟩
  | 92 => ⟨[true,true,false,false,false,false,true,false],21,0,93,111⟩
  | 93 => ⟨[true,true,false,false,false,false,true,false,false],20,0,94,1⟩
  | 94 => ⟨[true,true,false,false,false,false,true,false,false,false],3,0,95,111⟩
  | 95 => ⟨[true,true,false,false,false,false,true,false,false,false,false],2,0,111,96⟩
  | 96 => ⟨[true,true,false,false,false,false,true,false,false,false,false,true],1,0,111,111⟩
  | 97 => ⟨[true,true,false,false,false,false,true,true],56,0,62,111⟩
  | 98 => ⟨[true,true,false,false,true,false,true,true],45,0,65,111⟩
  | 99 => ⟨[true,true,false,false,true,true,false,false],55,0,66,111⟩
  | 100 => ⟨[true,true,false,false,true,true,true,true],61,0,71,111⟩
  | 101 => ⟨[true,true,false,true,false,false,false,false],2,0,111,72⟩
  | 102 => ⟨[true,true,false,true,false,true,true,false],36,0,73,111⟩
  | 103 => ⟨[true,true,false,true,true,false,false,false],34,0,74,111⟩
  | 104 => ⟨[true,true,false,true,true,false,true,false],39,0,111,89⟩
  | 105 => ⟨[true,true,true,false,false,false,false,true],22,0,92,111⟩
  | 106 => ⟨[true,true,true,false,false,true,true,false],56,0,99,111⟩
  | 107 => ⟨[true,true,true,false,true,false,false,false],3,0,101,111⟩
  | 108 => ⟨[true,true,true,true,false,false,false,false],23,0,111,105⟩
  | 109 => ⟨[true,true,true,true,false,false,true,true],57,0,106,111⟩
  | 110 => ⟨[true,true,true,true,false,true,false,false],4,0,107,111⟩
  | _ => ⟨[],0,0,111,111⟩

def seedIndex : Nat → Nat
  | 0 => 74
  | 1 => 50
  | 2 => 97
  | 3 => 62
  | 4 => 4
  | 5 => 17
  | 6 => 40
  | 7 => 55
  | 8 => 103
  | 9 => 74
  | 10 => 50
  | 11 => 97
  | 12 => 62
  | 13 => 3
  | 14 => 10
  | 15 => 24
  | 16 => 50
  | 17 => 97
  | 18 => 62
  | 19 => 4
  | 20 => 16
  | 21 => 39
  | 22 => 53
  | 23 => 101
  | 24 => 72
  | 25 => 43
  | 26 => 61
  | 27 => 2
  | 28 => 9
  | 29 => 23
  | 30 => 49
  | 31 => 91
  | 32 => 57
  | 33 => 108
  | 34 => 105
  | 35 => 92
  | 36 => 60
  | 37 => 1
  | 38 => 7
  | 39 => 20
  | 40 => 45
  | 41 => 64
  | 42 => 19
  | 43 => 44
  | 44 => 63
  | 45 => 5
  | 46 => 18
  | 47 => 42
  | 48 => 59
  | 49 => 110
  | 50 => 107
  | 51 => 101
  | 52 => 72
  | 53 => 43
  | 54 => 60
  | 55 => 0
  | 56 => 6
  | 57 => 19
  | 58 => 44
  | 59 => 63
  | 60 => 5
  | 61 => 18
  | 62 => 42
  | 63 => 59
  | 64 => 110
  | 65 => 107
  | 66 => 101
  | 67 => 72
  | 68 => 43
  | 69 => 61
  | 70 => 2
  | 71 => 8
  | 72 => 21
  | 73 => 47
  | 74 => 88
  | 75 => 52
  | 76 => 100
  | 77 => 71
  | 78 => 41
  | 79 => 58
  | 80 => 109
  | 81 => 106
  | 82 => 99
  | 83 => 66
  | 84 => 24
  | 85 => 50
  | 86 => 97
  | 87 => 62
  | 88 => 3
  | 89 => 15
  | 90 => 38
  | 91 => 51
  | 92 => 98
  | 93 => 65
  | 94 => 22
  | 95 => 48
  | 96 => 90
  | 97 => 56
  | 98 => 104
  | 99 => 89
  | 100 => 54
  | 101 => 102
  | 102 => 73
  | 103 => 46
  | _ => 0

def Node.next (q : Node) (b : Bool) := if b then q.one else q.zero

def Node.valid (q : Node) (b : Bool) : Prop :=
  let w := q.suffix ++ [b]
  let j := q.next b
  let t := node j
  if j < 111 then
    lastBits w t.suffix.length = t.suffix ∧
    (t.rank < q.rank ∨ (t.rank = q.rank ∧ b = driftBit q.phase ∧
      t.phase = (q.phase+1)%24))
  else
    (9 ≤ w.length ∧ accept9 (lastBits w 9) = false) ∨
    lastBits w 8 = mark ∨ clash w (w.length-13) = true ∨
    clash w (w.length-21) = true

instance (q : Node) (b : Bool) : Decidable (q.valid b) := by
  unfold Node.valid
  dsimp only
  split <;> infer_instance

theorem seedNodes : ∀ p : Fin 104, seedIndex p < 111 ∧
    (node (seedIndex p)).suffix = stdWord p 8 := by decide

theorem validNodes : ∀ i : Index, ∀ b : Bool, (node i).valid b := by decide

#print axioms seedNodes
#print axioms validNodes
end Langton.Nine
