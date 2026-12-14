"""Independent Python checks for the corridor certificate. Python 3.10+.

Checks all profile lists in the C++ log and redoes the full blank H=10
closure at an earlier cutoff, using original (x,y) moves. The C++ search
is still needed for the nonblank cases.
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path


def need(test, label="failed check"):
    if not test:
        raise ValueError(label)


def step(pose, bit):
    x, y, u, v = pose
    a, b = (-v, u) if bit else (v, -u)
    return x+a, y+b, a, b


def blank_cycle():
    board = set()
    p = (0, 0, 0, 1)
    row = [0] * 11
    w = ""
    for t in range(9977+104):
        x, y = p[:2]
        b = (x, y) in board
        if t >= 9977:
            w += str(int(b))
            d = x-y+28
            need(0 <= d <= 10)
            row[d] ^= 1 << (y % 2)
        board.symmetric_difference_update({(x, y)})
        p = step(p, b)
    return w, tuple(row)


def profiles(h, prefix):
    # Shifting by (1,1) exchanges the two y parities. A half-turn reverses d.
    swap = lambda row: tuple((0,2,1,3)[k] for k in row)
    rows = {prefix, prefix[::-1], swap(prefix), swap(prefix[::-1])}
    need(len(rows) == 4)
    all_cases = set()
    for b in (0,1):
        valid = [a for a in range(-20, 20, 2) if a <= b+h and a+10 >= b]
        # Three starts would need a span of 24, but at most 10+h is available.
        for count in (0,1,2):
            for cuts in combinations(valid, count):
                if count == 2 and cuts[1]-cuts[0] < 12:
                    continue
                for masks in product(rows, repeat=count):
                    row = tuple(sum(m[j-a] for m, a in zip(masks, cuts) if a <= j <= a+10)
                                for j in range(b,b+h+1))
                    all_cases.add((b,row))
    used = set()
    for b,row in all_cases:
        if h > 9:
            # It must be possible to read the required extreme colour at least once.
            if any(all((row[j] >> p) % 2 != (j+b) % 2 for p in (0,1)) for j in (0,h)):
                continue
            if row > swap(row):
                continue
        used.add((b, "".join(map(str,row))))
    return len(all_cases), used


def audit_log(row):
    groups = {h: {} for h in (9,10,11)}
    lines = Path(__file__).with_name("corridor-check.txt").read_text().splitlines()
    need(lines[-1] == "PASS")
    for line in lines:
        if not line[0].isdigit():
            continue
        H,b,c,t,n,m,r,k,l = line.split()
        h = int(H)
        key = (int(b),c)
        need(key not in groups[h] and 0 <= int(t) <= 3)
        groups[h][key] = tuple(map(int, (n,m,r,k,l)))
    for h in groups:
        total, expected = profiles(h,row)
        data = groups[h]
        need(set(data) == expected)
        bound = {9:11,10:12,11:15}[h]
        for key, (n,m,r,k,l) in data.items():
            need(0 < n <= 12000000 and m >= n)
            if h == 10 and key == (0, "0"*11):
                need((r,k,l) == (20,18152,22636))
            else:
                need(r <= bound and not k+l)
        print("profiles", h, total, len(expected), "nonlocking peak at most", bound)


def closure():
    # Before first reaching f=x+y=16 the upper board has a bit at 11*f+d.
    # This deliberately uses a different, redundant encoding.
    def state(f,d,axis):
        return 4*(11*f+d)+axis
    compass = [(0,1),(1,0),(0,-1),(-1,0)]
    graph = [None]*(4*16*11)
    for f in range(16):
        for d in range(f%2,11,2):
            x,y = (f+d)//2, (f-d)//2
            for a in range(f%2,4,2):
                out = [1 << (11*f+d)]
                for bit in (0,1):
                    u,v,dx,dy = step((x,y,*compass[a]),bit)
                    g,j = u+v, u-v
                    if not 0 <= j <= 10:
                        dest = -1
                    elif g < 0:
                        dest = -2
                    elif g >= 16:
                        need((dx,dy) == (0,1))
                        dest = -3-j
                    else:
                        dest = state(g,j,compass.index((dx,dy)))
                    out.append(dest)
                graph[state(f,d,a)] = tuple(out)
    stack = [0]
    seen = {0}
    hits = Counter()
    starts = [state(0,d,0) for d in range(0,10,2)]
    steps = 0
    while stack:
        z = stack.pop()
        for a in starts:
            y = z
            while a >= 0:
                bit, white, black = graph[a]
                a = black if y & bit else white
                y ^= bit
                steps += 1
            if a == -2:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
            elif a < -2:
                # The next proof certifies that rows below 8 are never read again.
                hits[-3-a, y >> 88] += 1
    need((len(seen),steps,len(hits),sum(hits.values())) == (1492019,53146401,3,40788))
    print("blank 16 closure", len(seen), steps, "high signatures", len(hits))
    return hits


def permanent(word, board):
    before = set(board)
    p = (10,6,0,1)  # (f,d)=(16,4), north
    sites = set()
    for c in word:
        x,y = p[:2]
        if not (x+y >= 8 and 0 <= x-y <= 10 and int(c) == int((x,y) in board)):
            return False
        sites.add((x,y))
        board.symmetric_difference_update({(x,y)})
        p = step(p,int(c))
    if p != (12,8,0,1):
        return False
    delta = before ^ {(x-2,y-2) for x,y in board}
    # The comparison region is the whole union of future footprint translates.
    return not any(x-u == y-v and x >= u and (x-u) % 2 == 0
                   for x,y in delta for u,v in sites)


def main():
    w,row = blank_cycle()
    audit_log(row)
    phases = Counter()
    for (d,z), count in closure().items():
        need(d == 4)
        board = {((f+j)//2,(f-j)//2) for f in range(8,16) for j in range(f%2,11,2)
                 if (z >> (11*(f-8)+j)) & 1}
        hit = [r for r in range(104) if permanent(w[r:]+w[:r], set(board))]
        need(len(hit) == 1)
        phases[hit[0]] += count
        print("boundary", d, z, "visits", count, "phase", hit[0])
    need(phases == {45:37252,55:3536})
    print("PASS")


if __name__ == "__main__":
    main()
