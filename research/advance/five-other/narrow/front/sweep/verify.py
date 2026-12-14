"""Check the B=7 local sweep constants. Supply --run to recompute all graphs."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent


def need(condition):
    if not condition:
        raise ValueError("sweep consistency check failed")


def check(lines):
    it = iter(lines)

    def take(key, n):
        head, *values = next(it).split()
        need(head == key and len(values) == n)
        return tuple(map(int, values))

    trim = 0
    for lo in (0, 1):
        words = 0
        for b in (0, 1):
            for s in (0, 1):
                kind, parity, start, count, length = take("cuts", 5)
                need((kind, parity, start) == (lo, b, s))
                need(count > 0 and 0 < length < 100)
                words += count
        k, vertices, edges, cost, v, e = take("tile", 6)
        need(k == lo and words == vertices and 0 < v <= vertices)
        need(v <= e <= edges and cost > 0)
        trim = max(trim, cost)
    active = []
    for depth in range(1, 10):
        r, v0, e0, cost, v1, e1, a, v2, e2 = take("stack", 9)
        need(r == depth and 0 <= cost < 160)
        need(0 < v2 <= v1 <= v0 and v2 <= e2 <= e1 <= e0)
        need(0 <= a <= v1)
        active.append(a)
        trim += cost
    need(next(it) == f"trim cost {trim}" and list(it) == ["PASS"])
    need(trim + 5 + 4 <= 160 and active[-2:] == [0, 0])
    print("Trim cost", trim, "active", active)
    # Row bound, using X_i <= A+4+4X_(i+1) or the analogous other direction.
    slopes = [4**k for k in range(1, 5)]
    intercepts = [(v-1)//3 for v in slopes]
    scale, low = 2*sum(intercepts), 1+sum(slopes)
    need((scale, low) == (224, 341))
    radius, layers = 160, 9
    one = scale*((radius+1)*(layers+1)+4)
    fee = scale*(radius+1)*layers + low
    need((one, fee) == (361536, 324917))
    B, width, C = 7, 18, 87+12
    h0 = (3*width-2)*C + 2*B + 1
    h1 = 3*width*C + B
    need((h0, h1) == (5163, 5353))
    result = one*h0, one*h1+fee
    need(result == (1866610368, 1935627125))
    print("Time coefficients", *result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path)
    args = parser.parse_args()
    archived = (HERE / "sweep.txt").read_text(encoding="ascii").splitlines()
    check(archived)
    if args.run:
        fresh = subprocess.run([str(args.run.resolve())], text=True,
                               stdout=subprocess.PIPE, check=True)
        need(fresh.stdout.splitlines() == archived)
        print("Cut words, one-layer tiles and nine products recomputed")
    else:
        print("Stored statistics only")
    print("PASS")


if __name__ == "__main__":
    main()
