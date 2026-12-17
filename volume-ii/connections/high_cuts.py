"""Small independent replay for high_cuts.md. No pressure or legality assumption.

The open search starts on the first layer s=0 and permits arbitrary lower
colours except for H,L,Y and the elementary test on layer -2.  It
enumerates arrivals at s=2 up to a time bound.
This is a cross-check, not an exhaustion of late records.
"""
from collections import Counter
import sys


MOVE = ((0, 1), (1, 0), (0, -1), (-1, 0))
SHORT = "000010000111101"
LONG = SHORT + "000010"
S_END = "10011"
S_START = "000011001"


def need(value, detail):
    if not value:
        raise ValueError(detail)


def next_pose(pos, bit):
    x, y, h = pos
    k = (h + 1 - 2*bit) % 4
    dx, dy = MOVE[k]
    return x+dx, y+dy, k


def new_n(board, pose):
    """Check both extensions at an N record, allowing either lower colour."""
    x0, y0, h0 = pose
    need(h0 == 0 and x0+y0 == 2, pose)
    x, y, h = pose
    w = ""
    mask = dict(board)
    dx = dy = 0
    if mask.get((x0-1, y0), 0):
        shift = 10
        dx = dy = 1
    elif mask.get((x0-2, y0+1), 0) and mask.get((x0-2, y0), 0):
        shift = 20
        dy = 2
    else:
        shift = 0
    for k in range(shift+21):
        if k == shift:
            need((x, y, h) == (x0+dx, y0+dy, 0), (k, w, x, y, h))
            need(not any(a+b >= x+y and bit for (a,b), bit in mask.items()), mask)
            need(mask.get((x-2, y), 0) == 0, "U")
            dark = mask.get((x-2, y+1), 0)
            end = shift + (17 if dark else 21)
        p = x, y
        need(p in mask or x+y >= 0, ("unspecified", w, p))
        bit = mask.get(p, 0)
        w += str(bit)
        mask[p] = 1-bit
        x, y, h = next_pose((x, y, h), bit)
        if k >= shift and k+1 == end:
            need(w[shift:] == (SHORT+"10" if dark else LONG), (shift, w))
            return "N2" if dark else "N1", shift
    raise ValueError("unreachable")


def find_s(w, walk, hit):
    """Find the predicted cut in the observed word without backward recursion."""
    n = len(w)
    f, y, h = hit
    need(h == 0 and f+y == 2 and w.endswith(S_END), (w, hit))
    at = {}
    for t, (x, y, _) in enumerate(walk):
        at.setdefault((x, y), []).append(t)
    for u in range(n-len(LONG)+1):
        x, y, h = walk[u]
        d = x-f
        if h or x+y or d < 1 or not w.startswith(LONG, u):
            continue
        cells = [(x+z, y+s-z)
                 for s, right in ((1,1), (0,0), (-1,-1), (-2,-2))
                 for z in range(-d-1, right+1)]
        if any(at.get(p, [u])[0] < u for p in cells):
            continue
        if any(p not in at or w[at[p][0]] != "0" for p in cells if p[0]+p[1] >= -1):
            continue
        if u and (u < 2 or w[u-2:u] != "01"):
            continue
        p = x-2, y+2
        q = x-1, y+2
        if len(at[p]) < 2 or not (at[p][1] <= n-2):
            continue
        if d == 1:
            if at[p] != [u+16, n-2] or at[q] != [u+17, n-1]:
                continue
        elif at[q] != [u+17] or walk[at[p][1]][2] != 0:
            continue
        if w.startswith(S_START):
            need(u > 0 and (f >= 3 or f <= -2), (w, hit, u))
        return d, u
    raise ValueError(("missing S witness", w, hit))


def check(bound):
    words, poses, count, examples = [], [], Counter(), {}
    board = {}

    def walk(pos):
        x, y, _ = pos
        t = len(words)
        if t+2-x-y > bound:
            return
        count["nodes"] += 1
        if x+y == 2:
            word = "".join(words)
            first = {}
            for (a,b,_), bit in zip(poses, word):
                if a+b in (-1,-2):
                    first.setdefault((a,b), bit)
            if any(bit == "1" and a+b == -2 and a not in (-1,0) and
                   first.get((a+1,b)) == first.get((a,b+1)) == "0"
                   for (a,b), bit in first.items()):
                count["prehistory rejection"] += 1
                return
            if word[-2] == "0":
                key = new_n(board, pos)
            else:
                d, u = find_s(word, poses, pos)
                key = ("S", d)
                if word.startswith(S_START):
                    count["S-prefix to S"] += 1
                    ex = len(words), x, u, word
                    examples["S-prefix"] = min(ex, examples.get("S-prefix", ex))
            count[key] += 1
            return
        p = x, y
        old = board.get(p)
        options = (old,) if old is not None else ((0,) if x+y >= 0 else (0, 1))
        poses.append(pos)
        for b in options:
            board[p] = 1-b
            words.append(str(b))
            walk(next_pose(pos, b))
            words.pop()
        poses.pop()
        if old is None:
            del board[p]
        else:
            board[p] = old

    for l, y in ((0,1), (1,0), (1,1)):
        board = {(0,-1):0, (-1,0):l, (-1,-1):y}
        walk((0,0,0))
    print("bound", bound)
    for key in sorted(count, key=repr):
        print(key, count[key])
    for key, value in sorted(examples.items()):
        print(key, *value)


if __name__ == "__main__":
    check(int(sys.argv[1]) if len(sys.argv)>1 else 42)
