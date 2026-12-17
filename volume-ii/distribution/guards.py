"""Follow the two 'stopped' items in the high-dimensional direct check.

Python 3.11+. No compiler or imports from either simulator. This checks
the correspondence to the two rays, their 44 isolated points and the two
infinite classes. It uses the one-empty-strip extension lemma of Chapter 3.
This does not reprove coverage of the parent family.
"""
import argparse
from hashlib import sha256
from pathlib import Path

CAP = 800_000


def need(condition, *detail):
    if not condition:
        raise ValueError(detail)


def lines(path):
    return path.read_text(encoding="ascii").splitlines()


def receipts(root):
    """Compare the shifted U lines with the H records in both high families."""
    stops = []
    for family, number, count in [("planes", 3, 1024), ("spaces", 4, 46)]:
        total = 0
        for index in range(count):
            file = Path(family)/f"{index:04}.txt"
            primary = lines(root/"all"/file)
            receipt = lines(root/"replay/direct"/file)
            marker, f, i, *fields = receipt[2].split()
            need((marker, int(f), int(i)) == ("DIRECT", number, index), file)
            data = dict(zip(fields[::2], map(int, fields[1::2]), strict=True))
            rows = [line for line in primary if line.startswith("U ")]
            need(len(rows) == data["deferred"] == len(receipt)-5, file)
            body = []
            guarded = []
            for k, record in enumerate(rows):
                group, parent, reason, dim, *values = map(int, record.split()[1:])
                need(reason in (1, 2) and len(values) == 6+2*dim, file, k)
                shifted = values[:6]
                axes = values[6:]
                for a, mask in zip(axes[::2], axes[1::2], strict=True):
                    shifted.extend((a, mask, 1))
                row = " ".join(map(str, [k, dim, *shifted]))
                need(receipt[3+k] == f"H {number} {index} {row}", file, k)
                body.append(row + "\n")
                if reason == 1:
                    guarded.append((file, k, group, parent, values))
            need(data["stopped"] == len(guarded), file, guarded)
            stops.extend(guarded)
            if body:
                tree = lines(root/"all/deferred"/(family+"-"+file.name))
                digest = sha256("".join(body).encode("ascii")).hexdigest()
                need(tree[0] == "input "+digest, file, "tree header")
            total += len(body)
        print(f"{family}: {count} shards, {total} U/H pairs, all associated tree inputs match.")
        need(total == (2289 if number == 3 else 523), family)
    need([(p.as_posix(), k, g, r) for p, k, g, r, _ in stops] ==
         [("spaces/0000.txt", 1, 138, 1415), ("spaces/0000.txt", 66, 138, 1419)], stops)
    return stops


def walk(sites, t, band=False):
    """Literal walk in the infinite plane. No encoded coordinates or step guard."""
    cells = set(sites)
    history = bytearray()
    seen = {}
    x = y = 0
    u, v = 0, 1
    low, high = [], []
    volume = 0
    extent = 0
    for i in range(t):
        z = (x, y)
        if z in sites and z not in seen:
            seen[z] = i
        black = z in cells
        history.append(black)
        if black:
            cells.remove(z)
            u, v = -v, u
        else:
            cells.add(z)
            u, v = v, -u
        if t > CAP and i < CAP:
            extent = max(extent, abs(x), abs(y))
        if band:
            d = -x-y
            volume += 200 <= d < 204
            if (d < 200) != (d-u-v < 200):
                low.append((x-2, y-2, u, v))
            if (d < 204) != (d-u-v < 204):
                high.append((x, y, u, v))
        x += u
        y += v
    return cells, (x, y, u, v), history, seen, extent, low, high, volume


def cycle(cells, state):
    x, y, u, v = state
    path = []
    word = bytearray()
    for _ in range(104):
        z = (x, y)
        path.append(z)
        word.append(z in cells)
        if z in cells:
            cells.remove(z)
            u, v = -v, u
        else:
            cells.add(z)
            u, v = v, -u
        x += u
        y += v
    return (x, y, u, v), word, path


def check_tail(cells, state, before, standard):
    # At copy k, all reads are above the old black set at the cut and the
    # whole of copy zero. Only copies 1 to k-1 can have changed them. The
    # same translated history gives copy k+1, and hence all subsequent copies.
    x, y, u, v = state
    later, w, path = cycle(cells.copy(), state)
    dx, dy = later[0]-x, later[1]-y
    need(later[2:] == (u, v) and abs(dx) == abs(dy) == 2 and w == standard, "phase or drift")

    def h(z):
        return (dx*z[0]+dy*z[1])//2

    floor = min(map(h, path))
    need(h((x, y)) == floor >= 5, "height")
    top = max(max(map(h, path)), max(map(h, cells), default=floor))
    k = (top-floor)//4 + 1
    for j in range(k+1):
        need(state == (x+j*dx, y+j*dy, u, v), j)
        state, reads, _ = cycle(cells, state)
        need(reads == w, "cycle", j)
    e = len(before)
    before.extend(w)
    while e and before[e-1] == before[e+103]:
        e -= 1
    return e, path, dx, dy


def ray(root, item, standard):
    file, k, group, parent, values = item
    need(len(values) == 8 and values[6:] == [-1, 3], values)
    tree = lines(root/"all/deferred"/("spaces-"+file.name))
    rows = [(i, line.split()) for i, line in enumerate(tree, 1)
            if line.split()[0] in {"B", "L", "P", "X"} and line.split()[1] == str(k)]
    need([i for i, _ in rows] == list(range(rows[0][0], rows[-1][0]+1)), k)
    first = {1: 20, 66: 24}[k]
    need(len(rows) == 2*first+1, k)
    print(f"spaces/0000 U#{k} parent ({group},{parent}), tree lines {rows[0][0]}-{rows[-1][0]}")
    for j in range(first+1):
        band = j == first
        row = rows[2*j][1]
        if band:
            need(row[:2] == ["B", str(k)] and row[3:] == ["1", "-1", "-203", "1", "832"], row)
            t = int(row[2])
        else:
            need(row[:3] == ["L", str(k), "0"] and len(row) == 4, row)
            need(rows[2*j+1][1] == ["P", str(k), row[3]], row)
            t = int(row[3])
        a, b, c = [(values[2*i]-2*j, values[2*i+1]-2*j) if i<2 else tuple(values[4:6])
                   for i in range(3)]
        cells, state, word, contacts, extent, low, high, vol = walk((a, b, c), t, band)
        need(list(contacts) == [a, b, c], k, j, contacts)
        entry, path, dx, dy = check_tail(cells, state, word, standard)
        if j == 0:
            need(entry > CAP and extent < 1000, k, entry, extent)
            print(f"  j=0: first reads {list(contacts.values())}, radius before cap {extent}, E={entry}, T={t}")
        if band:
            # D=-x-y. The two moving seeds have D>=204, the fixed seed
            # and origin have D<200. The continued tail never re-enters.
            need(-sum(c) < 200 and min(-sum(a), -sum(b)) >= 204, a, b, c)
            lower, upper = min(-sum(p) for p in path), max(-sum(p) for p in path)
            need((lower >= 204 and dx+dy <= 0) or (upper < 200 and dx+dy >= 0), k)
            need(low == high and low and vol == 832, k, j, len(low), len(high), vol)
            print(f"  0 <= j < {first}: {first} points. For j={first}+n, T={t}+832n, n>=0.")
            print(f"  At n=0: E={entry}. Empty strip 200<=D<204: {len(low)} paired crossings, {vol} visits.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1],
                    help="directory containing triples/ (e.g. the extracted Highway-II)")
    root = ap.parse_args().root/"triples"
    standard = walk((), 9977+104)[2][9977:]
    for item in receipts(root):
        ray(root, item, standard)
    print("GUARD CHECK PASS. Both capped examples have their own proof subtrees.")
    print("44 points and 2 strip representatives verified. Extension uses the one-strip lemma.")


if __name__ == "__main__":
    main()
