"""Independent seam and cost checks for the q=22 double phase shift.

No DFS or classification result is used to predict the answer here.  We
do check the exact overlap of this construction with the first closures.
"""
import gzip
from pathlib import Path
from reverse_limit import W, step, check


D = W[:14]
C = W[64:] + W*40
HERE = Path(__file__).resolve().parent


def test(k, ell):
    y = C + W*k + D
    j1 = len(y)
    y += W*ell + D
    j2 = len(y)
    y += W*10
    # Coordinates relative to the phase 0 just before the first D, facing N.
    x = 2*(40+k); y0 = -x
    # Choose the correct initial offset by walking the last 40 letters
    # backwards starting at the first incoming phase 0.
    h = 0
    unit = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    for b in reversed(W[64:]):
        a, d = unit[h]
        x, y0, h = x-a, y0-d, (h-1+2*int(b)) % 4
    first, history = {}, []
    for t, c in enumerate(y):
        if t == j1-14:
            check((x, y0, h) == (0, 0, 0), "normalization")
        if t == j1:
            check((x, y0, h) == (-1, 3, 0), "first seam")
        if t == j2:
            check((x, y0, h) == (-2-2*ell, 6+2*ell, 0), "second seam")
        p = (x, y0)
        first.setdefault(p, (t, int(c)))
        history.append((p, int(c)))
        x, y0, h = step(x, y0, h, int(c))

    # Recover the minimal actual finite initial colouring and simulate.
    parts = [set(), set(), set()]
    for p, (t, b) in first.items():
        if b:
            parts[int(t >= j1)+int(t >= j2)].add(p)
    board = set.union(*parts)
    sizes = tuple(map(len, parts))
    check(sizes == ((22, 11, 11) if ell else (22, 5, 13)), "seed counts")
    for p, b in history:
        check((p in board) == bool(b), "physical")
        board.symmetric_difference_update([p])
    peak = 0
    live = set()
    for p, b in reversed(history):
        if b:
            live.add(p)
        else:
            live.discard(p)
        peak = max(peak, len(live))
    check(peak == len(live) == sum(sizes), "peak")
    bad = {}
    for r in (8, 9, 21):
        good = {(W*2)[i:i+r] for i in range(104)}
        bad[r] = [i for i in range(len(y)-r+1) if y[i:i+r] not in good]
    check(not bad[8] and bad[9] == [j1-8, j2-8] and len(bad[21]) == 26, "defects")
    last = max(i for i, b in enumerate(y) if b != W[(i-j2)%104])
    check(last+1 == j2-7 and last+1-j1 == 104*ell+7, "entry")
    return sizes, last+1-j1, tuple(sorted(parts[1])), tuple(sorted(parts[2]))


def main():
    prefix = {}
    for path in sorted((HERE/"q22").glob("leaves-*.txt.gz")):
        with gzip.open(path, "rt", encoding="ascii") as source:
            for line in source:
                phase, h, q, t, w = line.split()
                if phase == "14":
                    check(w not in prefix, "duplicate")
                    prefix[w] = int(q)
    check(prefix.get(7*W) == 11, "first closure")
    print("ell  first-black increments  E-j1   first closure")
    for ell in range(10):
        w = W*ell + D + W*7
        candidates = [q for r, q in prefix.items() if w.startswith(r)]
        check(candidates == [11 if ell>=7 else (22 if ell else 18)], "tree overlap")
        parts, delay, _, _ = test(0, ell)
        print(ell, parts, delay, candidates[0])
    _, _, base, _ = test(0, 7)
    for k in (0, 1, 5, 40):
        for ell in (1, 2, 6, 7, 8, 17, 59):
            _, _, a, b = test(k, ell)
            check(a == base, "first seeds")
            check(b == tuple((x-1-2*ell,y+3+2*ell) for x,y in a), "second seeds")
    print("first displacement set relative to phase zero", base)
    print("all seam tests passed: N8=0 N9=2 N21=26")


if __name__ == "__main__":
    main()
