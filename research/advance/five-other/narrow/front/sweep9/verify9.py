"""Check all last-layer cycles and constants. --run regenerates the full graphs."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess

from sequence import W, P, Q, coefficients, need

HERE = Path(__file__).resolve().parent


def evaluate(layer, start, tokens):
    """Reconstruct each successor directly in the original square coordinates."""
    words, before, after = [], [], []
    lo = 2 if layer % 2 == 0 else 1
    for i, token in enumerate(tokens):
        w, x, y = token.split(",")
        need(1 <= len(w) <= 19 and len(w) % 2 == 1)
        words.append(list(map(int, w)))
        before.append(int(x))
        after.append(int(y))
    need(len(tokens) == 8)
    step = {}
    # (dx,dy) from each crossing's recorded change of (D,F).
    for k in range(8):
        d = k+1
        around = (words[k], words[(k+1) % 8])
        height = list(range(lo+(lo-d) % 2, 10, 2))
        mask = before[k]
        colors = {f: (mask >> (f//2)) & 1 for f in height}
        need(mask == sum(v << (f//2) for f, v in colors.items()))
        if lo == 1:
            need(colors[height[-1]] == 0)
        used = [0, 0]
        side = start
        while used[side] < len(around[side]):
            event = ((k+side) % 8, used[side])
            f = around[side][used[side]]
            used[side] += 1
            bit = colors[f]
            colors[f] ^= 1
            if d % 2:
                dx, dy = 1-2*side, 0
            else:
                dx, dy = 0, 2*side-1
            need(lo <= f-dx-dy <= 9)
            dx, dy = (-dy, dx) if bit else (dy, -dx)
            out = int(dx-dy == 1)
            successor = ((k+out) % 8, used[out])
            need(around[out][used[out]] == f+dx+dy)
            need(lo <= f+dx+dy <= 9)
            used[out] += 1
            need(event not in step)
            step[event] = (successor, out-side, str(bit))
            side = out
        need(used == list(map(len, around)) and side != start)
        new = sum(v << ((f-lo)//2 if lo == 2 else f//2)
                  for f, v in colors.items() if f > lo)
        need(new == after[k])
    # All event occurrences must form a single simple temporal cycle.
    events = {(c, j) for c in range(8) for j in range(len(words[c]))}
    need(set(step) == events)
    event = (0, 0)
    bits, total = "", 0
    while event in step:
        event, delta, bit = step.pop(event)
        total += delta
        bits += bit
    need(not step and event == (0, 0))
    need((bits, total) == ((P, 8) if start == 0 else (Q, -8)))
    print("Layer", layer, "start", start, "visits", len(bits), "shift", total)


def check(lines):
    it = iter(lines)

    def get(name):
        key, *x = next(it).split()
        need(name == key)
        return list(map(int, x))

    cost = 0
    for lo in (1, 2):
        total = 0
        for s in range(2):
            for b in range(2):
                kind, parity, side, n, length = get("cuts")
                need((kind, parity, side) == (lo, b, s))
                need(n > 0 and 0 < length < 100)
                total += n
        kind, v, e, k, vv, ee = get("tile")
        need(kind == lo and total == v and 0 < vv <= v and vv <= ee <= e)
        cost = max(cost, k)
    for r in range(1, 24):
        row = get("stack")
        need(row[0] == r and all(k >= 0 for k in row[1:5]))
        cost += max(row[1:5])
        v, e, active = row[5:8]
        need(0 <= active <= v <= e)
        if r <= 21:
            vv, ee = row[8:]
        else:
            need(len(row) == 8 and v == e and active == (8 if r == 22 else 24))
            layer, empty, circles = get("terminal")
            need(layer == r and empty == 68 and 8*circles == active)
            starts = []
            for _ in range(circles):
                tag, layer, s, *tokens = next(it).split()
                need(tag == "cycle" and int(layer) == r)
                starts.append(int(s))
                evaluate(r, int(s), tokens)
            need(starts == ([1] if r == 22 else [0, 1, 1]))
            layer, vv, ee = get("quotient")
            need(layer == r)
        need(0 < vv <= v and vv <= ee <= e)
        if r >= 21:
            need(vv == ee == 68)
    need(next(it) == f"trim cost {cost}" and list(it) == ["PASS"])
    need(cost == 525 and cost+7+38 <= 580)
    print("Total pruning loss", cost)
    for r in range(1, 39):
        ok = {(W+W)[i:i+r] for i in range(104)}
        u, v = (sum((w+w)[i:i+r] not in ok for i in range(len(w))) for w in (P, Q))
        a = u+v
        need(a == coefficients(r)[0])
        need(116*u-76*a == 40*a-116*v and abs(116*u-76*a) <= 4*8*116)
        if r == 5:
            need(u == v == 2 and 29*a == 116)
        if r == 38:
            need(u == 76 and v == 40)
    # Independent exact arithmetic for the strip bound and the uniform error.
    products = [3**i for i in range(1, 5)]
    height = 2*sum(z-1 for z in products)
    incident = 1+sum(products)
    low = 2+2*sum(products)
    need((height, incident, low) == (232, 121, 242))
    exc = height*581 + incident*(2*19+2)
    weight = 5*exc+2*7*19*5
    need((exc, weight) == (139632, 699490))
    marks = 24*16283+23
    need(marks == 390815 and marks > 24*15858)
    err = weight*marks+5*low+4*25+1
    need(err == 273371185661 < 274_000_000_000)
    need((exc*marks+low, 39*marks) == (54570280322, 15241785))
    need(5*height*marks == 453345400 < 454_000_000)
    need((P.count("1"), Q.count("1")) == (34, 16))
    need(2900*16283+242 == 47220942 < 6872**2)
    print("Weighted error upper bound", err)


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--run", type=Path)
    args = arg.parse_args()
    lines = (HERE / "sweep9.txt").read_text(encoding="ascii").splitlines()
    if args.run:
        out = subprocess.run([str(args.run.resolve())], text=True,
                             stdout=subprocess.PIPE, check=True)
        need(out.stdout.splitlines() == lines, "graph transcript")
        print("Full graph replay")
    else:
        print("Stored transcript and terminal cycles only")
    check(lines)
    print("PASS")


if __name__ == "__main__":
    main()
