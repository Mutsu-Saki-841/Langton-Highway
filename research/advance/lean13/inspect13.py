"""Independent reconstruction of the seven 13-window collision triples.

No solver or imported ant simulation.  This supplementary check concerns
finite computations; all infinite deductions are proved in Lean.
"""
import ast
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
DIR = ((0, 1), (1, 0), (0, -1), (-1, 0))


def check(condition):
    if not condition:
        raise AssertionError("13-factor cross-check failed")


def literal(file, marker):
    contents = (ROOT / file).read_text(encoding="utf-8").split(marker, 1)[1]
    return ast.literal_eval(re.search(r"\[.*?\]", contents, re.S)[0])


def factors(w, k):
    return {(w+w)[i:i+k] for i in range(len(w))}


def trace(w, h=0):
    x = y = 0
    path = []
    for b in w:
        path.append((x, y))
        h = (h+1-2*int(b)) % 4
        dx, dy = DIR[h]
        x += dx
        y += dy
    return path, (x, y, h)


def conflict(w):
    seen = {}
    for i, z in enumerate(trace(w)[0]):
        if z in seen and w[i] == w[seen[z]]:
            return i+1, int(w[:i+1], 2), seen[z]
        seen[z] = i
    return None


def first_black(w):
    path = trace(w)[0]
    first = {}
    for p, b in zip(path, w):
        first.setdefault(p, b)
    return {p for p, b in first.items() if b == "1"}


def run(tape, count):
    tape = set(tape)
    x = y = h = 0
    w = ""
    for _ in range(count):
        b = int((x, y) in tape)
        w += str(b)
        tape.symmetric_difference_update({(x, y)})
        h = (h+1-2*b) % 4
        dx, dy = DIR[h]
        x += dx
        y += dy
    return w


def main():
    w = ''.join(map(str, literal("../../formal/Standard.lean", "def word : List Nat :=")))
    u = ''.join(map(str, literal("../lean/Axis.lean", "def axis (i : Nat) : Nat :=")))
    u = u[21:]+u[:21]
    check(len(w) == 104 and len(u) == 28)
    good = factors(w, 13)
    longer = factors(w, 14)
    exceptional = {x+b for x in good for b in "01" if x[1:]+b in good} - longer
    check(exceptional == {"01101000010110", "11101000010111"})
    print("F13=%d F14=%d exceptions=%s" % (len(good), len(longer), sorted(exceptional)))
    table = set()
    late = []
    for start in sorted(exceptional):
        words = {start}
        for n in range(15, 113):
            words = {x+b for x in words for b in "01" if x[-12:]+b in good}
            if n == 111:
                late += [x for x in words if conflict(x) is None and x[28:42] in longer]
        modes = [w for w in words if w[:42] == (u+u)[:42]]
        possible = [w for w in words if conflict(w) is None]
        check(set(possible) <= set(modes))
        for x in words-set(modes):
            z = conflict(x)
            check(z is not None)
            table.add(z)
        print(start, "112-bit candidates=%d forced-prefix=%d physical=%d" %
              (len(words), len(modes), len(possible)))
    recorded = literal("Branches13.lean", "def obstructions : List (Nat × Nat × Nat) :=")
    check(sorted(table) == sorted(recorded) and len(table) == 7)
    for n, code, i in sorted(table):
        print("length=%d earlier=%d code=%d" % (n, i, code))
    check(len(late) == 1)
    ex = late[0]
    a = set(literal("Depth13.lean", "def edgeCells : List Point :="))
    check(run(a, 111) == ex and a == first_black(ex) and len(a) == 23)
    check(ex[28:42] == w[65:79] and int(ex, 2) == 2356486041476238059284128241162116)
    print("99 legal starts insufficient: unique 111-bit survivor, %d first black sites" % len(a))
    for h in range(4):
        path, pose = trace(u, h)
        proj = lambda p: (p[0], -p[1], -p[0], p[1])[h]
        check(pose[2] == h and proj(pose) == 4 and max(map(proj, path)) == 4)
        check(u[11] == "1" and proj(path[11]) == 2 and max(map(proj, path[:11])) == 1)
    print("forced 28-block=%s; advance=4, read 11 is fresh black at projection 2" % u)
    ink = set(literal("Period13.lean", "def cells : List Point :="))
    board = {(-1-y, x) for x, y in ink | {(0, -1)}}
    check(len(board) == 14 and run(board, 1+104*5) == "1"+w*5)
    check("1"+w[:11] == w[8:20] and "1"+w[:12] not in good)
    print("normalized sharpness example", sorted(board))
    print("PASS")


if __name__ == "__main__":
    main()
