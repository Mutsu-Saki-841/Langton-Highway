"""Reconstruct the small language certificates from binary words.

No repository-specific inputs or solver are needed. The resulting Lean data
are checked by kernel reduction. The generation algorithm is not a premise.
"""
from __future__ import annotations
import argparse
from collections import Counter
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
T = "000011011000011000011011"
M = "01000010"
TOK = dict(
    A="000111101000010",
    B="010000111101000010",
    C="1111000010010000111101000010",
    D="1100111100110000110010110110101100001101000010",
    E="1100111100110000110010110110101100001101100001100001101000010",
)
GOOD = {(W+W)[i:i+9] for i in range(104)}
DIR = [(0,1),(1,0),(0,-1),(-1,0)]


def collision(word):
    """First offset of a consecutive same-site, same-colour pair."""
    seen = {}
    x = y = h = 0
    for i, c in enumerate(word):
        if (x,y) in seen and seen[x,y][0] == c:
            return seen[x,y][1]
        seen[x,y] = c,i
        h = (h+1-2*int(c)) % 4
        u,v = DIR[h]
        x,y = x+u,y+v
    return None


def word(s):
    return "["+",".join(("false","true")[int(b)] for b in s)+"]"


def graph():
    # Enumerate minimal physical collisions on nine-legal marker-free
    # words of length at most 21. Only seven cuts are required.
    active = [s for s in GOOD if M not in s]
    cuts = []
    for size in range(10,22):
        new = []
        for w in active:
            for b in "01":
                t = w+b
                if t.endswith(M) or t[-9:] not in GOOD:
                    continue
                j = collision(t)
                if j is None:
                    new.append(t)
                elif j == 0:
                    cuts.append(t)
        active = new
    assert Counter(map(len,cuts)) == {13:5,21:2}
    states = sorted({s[:8] for s in GOOD} |
                    {w[:i] for w in cuts for i in range(9,len(w))})
    index = {w:i for i,w in enumerate(states)}
    size = len(states)
    assert size == 111
    edges = {s:{} for s in states}
    for s in states:
        for b in "01":
            t = s+b
            if t[-9:] not in GOOD or t.endswith(M) or t.endswith(tuple(cuts)):
                continue
            while t not in index:
                t = t[1:]
            edges[s][b] = t

    def rank(s):
        seen, todo = {s},[s]
        while todo:
            for j in edges[todo.pop()].values():
                if j not in seen:
                    seen.add(j)
                    todo.append(j)
        return len(seen)

    ranks = {s:rank(s) for s in states}

    def phase(s):
        u = ""
        for _ in range(24):
            eq = [(b,t) for b,t in edges[s].items() if ranks[s] == ranks[t]]
            if not eq:
                assert not u
                return 0
            assert len(eq) == 1
            b,s = eq[0]
            u += b
        return (T+T).index(u)

    lines = ["""import NineLangCore

/-! Small suffix graph excluding the marker. The generator only
suggests data. Each transition is checked against either a shorter
suffix, the marker itself, a failing nine-window or a real collision. -/
namespace Langton.Nine
open Entry
set_option maxRecDepth 50000
set_option maxHeartbeats 120000000
set_option exponentiation.threshold 512

def drift : Word := """+word(T)+"""

def driftBit (i : Nat) : Bool := drift[i%24]?.getD false

structure Node where
  suffix : Word
  rank : Nat
  phase : Nat
  zero : Nat
  one : Nat

abbrev Index := Fin 111

def node : Nat → Node"""]
    for i,s in enumerate(states):
        x,y = [index.get(edges[s].get(b),size) for b in "01"]
        lines.append(f"  | {i} => ⟨{word(s)},{ranks[s]},{phase(s)},{x},{y}⟩")
    lines.append("  | _ => ⟨[],0,0,111,111⟩\n\ndef seedIndex : Nat → Nat")
    for p in range(104):
        lines.append(f"  | {p} => {index[(W+W)[p:p+8]]}")
    lines.append("""  | _ => 0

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
""")
    print("Marker-free graph:",size,"vertices,",sum(map(len,edges.values())),"edges")
    print("Short collision cuts:",sorted(cuts))
    return "\n".join(lines)


def check_markers():
    histories = [M]
    for _ in range(11):
        histories = [b+w for w in histories for b in "01"
                     if (b+w)[:9] in GOOD and collision(b+w) is None]
    assert len(histories) == 4
    print("Realizable 19-bit histories ending at M:",len(histories))
    offsets = {}
    reverse = {w:t for t,w in TOK.items()}
    assert len(reverse) == 5
    for w in sorted(histories):
        todo = [""]
        found = []
        while todo:
            old = todo.pop()
            assert len(old) < 61
            for b in "01":
                new = old+b
                long = w+new
                if long[-9:] not in GOOD:
                    continue
                j = collision(long)
                if j is not None:
                    assert offsets.setdefault(len(new),j) == j
                elif long.endswith(M):
                    assert new in reverse
                    found.append(reverse[new])
                else:
                    todo.append(new)
        text = "".join(sorted(found))
        print(" ",w,"->", text)
        assert text == ("ABCDE" if w == "0010000111101000010" else "ABC")
    branch = (ROOT/"NineLangParse.lean").read_text(encoding="utf-8")
    for length, offset in offsets.items():
        assert f"  | {length} => some {offset}" in branch.splitlines()
    cycle = M+TOK["E"]+TOK["C"]+TOK["A"]
    assert len(cycle) == 112 and cycle == (W+W)[68:180]


def check_alphabet(live):
    src = (ROOT/"NineAlphabet.lean").read_text(encoding="utf-8").splitlines()
    assert "def mark : Entry.Word := "+word(M) in src
    for key,val in TOK.items():
        assert f"  | .{key.lower()} => {word(val)}" in src
    actual = [row for row in src if row.endswith("=> true")]
    expected = ["  | "+",".join("."+t.lower() for t in w)+" => true" for w in sorted(live)]
    assert actual == expected


def rules():
    """Locate one genuine collision for each rejected token word."""
    def fail(s):
        return collision(M+"".join(TOK[t] for t in s))

    def triples():
        return {"".join(q) for q in product("ABCD", repeat=3)}

    age, hints = {},{}

    def reject(s):
        j = fail(s)
        assert j is not None
        hints[s] = j

    all3 = triples()
    live = {w for w in all3 if fail(w) is None}
    for w in all3-live:
        age[w] = 0
        reject(w)
    sizes = [len(live)]
    for i in range(1,4):
        keep = set()
        for w in live:
            left = [t+w for t in "ABCD" if t+w[:2] in live]
            right = [w+t for t in "ABCD" if w[1:]+t in live]
            if all(fail(v) is not None for v in left):
                why = left
            elif all(fail(v) is not None for v in right):
                why = right
            else:
                keep.add(w)
                continue
            age[w] = i
            for v in why:
                reject(v)
        live = keep
        sizes.append(len(live))
    assert sizes == [49,37,36,33]
    for w in ("DE","EE"):
        reject(w)
    for t in TOK:
        for w in ("BE"+t,"CE"+t,t+"DCAE"):
            reject(w)
        if t != "C":
            reject(t+"AE")
        if t not in "DE":
            reject(t+"CAE")

    def list_names(w):
        return ",".join("."+t.lower() for t in w)

    check_alphabet(live)
    print("Triple survivor counts:",sizes)
    print("Number of collision hints for token strings:",len(hints))
    lines = ["""import NineLangChain

/-! A suggested collision offset never rules out a word by itself.
The checks run the actual walk until the next visit. -/
namespace Langton.Nine
open Entry
set_option maxRecDepth 60000
set_option maxHeartbeats 150000000

def locate : List Token → Option Nat"""]
    for w,j in sorted(hints.items()):
        lines.append(f"  | [{list_names(w)}] => some {j}")
    lines += ["""  | _ => none

def survived (xs : List Token) : Bool :=
  match locate xs with
  | none => true
  | some i => !clash (mark ++ spell xs) i

theorem Carries.passes {xs : List Token} (h : Carries xs) : survived xs = true := by
  unfold survived
  split <;> simp [h.safe]

def age : Token → Token → Token → Nat"""]
    for w,i in sorted(age.items()):
        if i != 0:
            lines.append(f"  | {list_names(w)} => {i}")
    lines += ["""  | _,_,_ => 0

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
"""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true",
                        help="regenerate the data files instead of checking them")
    args = parser.parse_args()
    check_markers()
    outputs = {"NineLangGraph.lean":graph(),"NineLangRules.lean":rules()}
    for name, body in outputs.items():
        file = ROOT/name
        if args.write:
            file.write_text(body, encoding="utf-8", newline="\n")
        else:
            assert file.read_text(encoding="utf-8") == body, name
    print("Language certificates:",len(outputs),"files", "written" if args.write else "matched")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main()
