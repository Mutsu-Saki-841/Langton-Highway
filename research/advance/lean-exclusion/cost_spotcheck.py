"""Independent Python checks of the examples printed in COST.md.

No Lean source or trajectory files are read. The imported set-based ant
and infinite-tail test use only the explicit word printed in PROOF.md.
This does not replace the exhaustive upper-bound computation.
"""
from pathlib import Path
from spotcheck import Ant, certify, cyclic, decode, inputs, require, shifted


def table():
    doc = Path(__file__).with_name("COST.md").read_text(encoding="utf-8")
    rows = []
    for line in doc.splitlines():
        if not line.startswith("| ") or "`0x" not in line:
            continue
        w, m, pos, e, phase, f, g = [s.strip(" `") for s in line.split("|")[1:-1]]
        x, y = map(int, pos[1:-1].split(","))
        rows.append((int(w), int(m, 16), (x, y), int(e), int(phase), int(f), int(g)))
    require(len(rows) == 6, "expected six rows in COST.md")
    return rows


def evaluated(cells, e, W, record=False):
    ant = Ant(cells)
    bits, path = ant.walk(e, positions=record)
    if record:
        path.append((ant.x, ant.y))
    phase, suffix, tile, velocity = certify(ant, W)
    require(e and bits[-1] != W[(phase-1) % 104], "claimed onset is not the first")
    full = bits + suffix
    values = []
    for r in (5, 10):
        legal = cyclic(W, r)
        values.append(sum(full[i:i+r] not in legal for i in range(e)))
    return (phase, *values), (path, bits, tile, velocity)


def timing(rows, W):
    seen = set()
    for width, mask, pos, e, phase, f, g in rows:
        shape = {(i % width, i // width) for i in range(16) if (mask >> i) & 1}
        cells = shifted(shape, pos)
        require(len(shape) == mask.bit_count(), "mask size")
        if width == 12:
            require(min(x for x, y in shape) == 0 and max(x for x, y in shape) == 10
                    and all(y == 0 for x, y in shape), "strip width")
        else:
            require(width == 4, "square encoding")
        require(min(x for x, y in cells) > -120, "outside the exceptional half-lines")
        require(frozenset(cells) not in seen and 8012 <= f <= 8630 and g <= 173750, "isolates")
        seen.add(frozenset(cells))
        result, _ = evaluated(cells, e, W)
        require(result == (phase, f, g), f"isolated board {mask:04X} returned {result}")
    require(max(row[-2] for row in rows) == 8630 and max(row[-1] for row in rows) == 173750
            and max(row[3] for row in rows) == 320197, "three isolated maxima")
    print("Six isolated boards passed the exact onset, phase, N5 and N10 checks.")


def ledger(W, record):
    path, bits, tile, velocity = record
    legal = cyclic(W, 21)
    visits = 0
    logs = {22: [], 26: []}
    for i, ((x, y), (u, v)) in enumerate(zip(path, path[1:])):
        if 22 <= -x-y < 26:
            require(i >= 20 and bits[i-20:i+1] in legal, f"nonzero strip fee at {i}")
            visits += 1
        cut = max(-x-y, -u-v)
        if cut in logs:
            d = -2 if cut == 22 else 0
            logs[cut].append((u+d, v+d, u-x, v-y, bits[i-19:i+1]))
    require(visits == 312 and logs[22] == logs[26] and logs[22], "crossings or strip length")
    require(sum(velocity) <= 0 and min(-x-y for x, y in tile) >= 26, "unsafe terminal side")
    print(f"The 8011 ray has two equal {len(logs[22])}-entry logs and 312 free strip visits.")


def fibres(rows, W, data):
    """Check the high-price arithmetic and recover the ten deep residues by walking."""
    short = [r for r in data if r[0] != 0x4238]
    require(len({e-220*f for _, _, _, e, f, g in short}) == 17, "short times")
    require(len({g-47*f for _, _, _, e, f, g in short}) == 17, "short tens")
    _, _, anchor, *_ = next(r for r in data if r[0] == 0x4238)
    deep = {}
    for k in range(10):
        cells = shifted(decode(0x4238), anchor, k)
        stream, _ = Ant(cells).walk(200000)
        # The last mismatch proposes a time. evaluated() certifies it.
        e = 1+max(i for i in range(len(stream)-104) if stream[i] != stream[i+104])
        (_, f, g), _ = evaluated(cells, e, W)
        require(f%63 not in deep, "deep residues")
        deep[f%63] = (e,f,g)
    residues = {0,12,16,23,26,33,36,37,38,54}
    require(set(deep) == residues, "deep residue list")
    require(all({(i+d)%63 for i in residues} != residues for d in range(1,63)), "period")
    for box in (False, True):
        maxprice = []
        for f in range(8012, 8694):
            entries = [(e+220*(f-a), g+47*(f-a)) for _, _, _, e,a,g in short]
            if f%63 in residues:
                e,a,g = deep[f%63]
                n = (f-a)//63
                entries.append((e+6912*n,g+1324*n))
            entries.extend((e,g) for w,_,_,e,_,a,g in rows if a == f and (not box or w == 4))
            require(len({e for e,g in entries}) == len(entries) ==
                    len({g for e,g in entries}), "duplicate time or ten-count")
            require(max(entries) == (220*f-37653,47*f-5463), "simultaneous maximum")
            require(max(g for e,g in entries) == 47*f-5463, "ten-count maximum")
            require(17 <= len(entries) <= 19, "size")
            if len(entries) == 19:
                maxprice.append(f)
        require(maxprice == [8605], "multiplicity 19")
    print("Ten deep residues recovered. Both inverse lists passed at costs 8012..8693.")


def main():
    word, data = inputs()
    rows = table()
    timing(rows, word)
    fibres(rows, word, data)
    obstruction = shifted(decode(0xBD9F), (-11, 6))
    result, _ = evaluated(obstruction, 16148, word)
    require(result == (103, 279, 7701) and 7701+5463 > 47*280, "last ten-letter failure")
    print("The example at exact cost 279 also violates the claimed line at budget 280.")
    for f in [*range(280, 289), 8012]:
        p = 425-2*f, 454-2*f
        q = p[0], p[1]+1
        cells = shifted(decode(0x453A), p)
        result, _ = evaluated(cells, 220*f-37653, word)
        require(result[1:] == (f, 47*f-5463), f"winning board failed at {f}")
        require(q in cells and max(map(abs, q))+425 == 2*f
                and sum(map(abs, q))+880 == 4*f, "winning black site")
    print("Ten winning translations passed, including f = 280, 281, 288 and 8012.")
    for i in range(10):
        cells = shifted(decode(0x8FB5), (-127, -104), i)
        result, rec = evaluated(cells, 300854+312*i, word, i == 8)
        require(result == (0, 8011, 157967), f"critical translate {i}")
        if i == 8:
            ledger(word, rec)
    print("Ten critical translates passed through the 8th and 9th increments.")
    print("PASS: small examples only. Run cost_check.py --mode all for the exclusion.")


if __name__ == "__main__":
    main()
