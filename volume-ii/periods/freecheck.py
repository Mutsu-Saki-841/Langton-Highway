"""Independent low-budget closure. Every round restarts with a frozen library.
No reserved components, no hash pruning, no packed board. Optional first argument
names the C++ executable for comparing every normalized set.
"""
from collections import defaultdict
import hashlib
import subprocess
import sys


def must(ok, message):
    if not ok:
        raise RuntimeError(message)


def standard():
    board = set()
    pos, vec = 0, 1
    word = bytearray()
    for _ in range(12000):
        bit = pos in board
        board ^= {pos}
        word.append(bit)
        vec *= 1j if bit else -1j
        pos += vec
    must(word[9977:-104] == word[10081:], "standard cycle")
    return {bytes(word[j:j + 104]) for j in range(9977, 10081)}


rotations = standard()


def permanent(pos, ink):
    """Probe a future lap in a protected half-plane rather than a previous lap."""
    start, vec = pos, 1
    board = ink.copy()
    word = bytearray()
    for _ in range(104):
        if pos.real < start.real:
            return False
        bit = pos in board
        word.append(bit)
        board ^= {pos}
        vec *= 1j if bit else -1j
        pos += vec
    delta = pos - start
    if vec != 1 or delta.real != 2 or abs(delta.imag) != 2 or bytes(word) not in rotations:
        return False
    return ({z + delta for z in ink if z.real >= start.real} ==
            {z for z in board if z.real >= pos.real})


def canon(ink):
    floor = int(min(z.imag for z in ink)) // 2 * 2
    return frozenset(z - floor * 1j for z in ink)


def compute(axis, maximum):
    prices = {}
    for level in range(maximum + 1):
        waves = calls = 0
        while True:
            waves += 1
            matches = defaultdict(list)
            protect = -1
            for shape, price in prices.items():
                for z in shape:
                    matches[z.real, z.imag % 2].append((shape, price, z))
                    protect = max(protect, z.real)
            found = set()

            def launch(pos, vec, charge, ink, used, clock):
                nonlocal calls
                calls += 1
                while pos.real >= 0:
                    must(clock < 100000, "unclassified branch")
                    if clock > 1600 and vec == 1 and pos.real > max(20, protect):
                        if permanent(pos, ink):
                            return
                    if pos not in used:
                        for shape, price, tag in matches.get((pos.real, pos.imag % 2), ()):
                            if price + charge > level:
                                continue
                            shift = pos - tag
                            moved = {offset + shift for offset in shape}
                            if moved.isdisjoint(used):
                                launch(pos, vec, charge + price,
                                       ink | moved, used | moved, clock)
                    black = pos in ink
                    if black and not pos.real and (vec.real == 0) == (axis == "V"):
                        charge += 1
                        if charge > level:
                            return
                    used.add(pos)
                    ink ^= {pos}
                    vec *= 1j if black else -1j
                    pos += vec
                    clock += 1
                if ink and charge == level:
                    found.add(canon(ink))

            launch(0j, 1, 0, set(), set(), 0)
            novel = found - prices.keys()
            if not novel:
                break
            prices.update((g, level) for g in novel)
        rows = set()
        for shape, price in prices.items():
            if price == level:
                must(all(0 <= z.real < 256 for z in shape), "coordinate conversion")
                rows.add(tuple(sorted(int(z.real + 256 * z.imag) for z in shape)))
        yield level, rows, waves, calls


def run(axis, maximum, exe):
    targets = defaultdict(set)
    if exe:
        data = subprocess.run([exe, str(maximum), axis, "list"],
                              check=True, capture_output=True, text=True)
        for line in data.stdout.splitlines():
            if line.startswith("G "):
                _, cost, *cells = line.split()
                targets[int(cost)].add(tuple(map(int, cells)))
    for k, rows, waves, calls in compute(axis, maximum):
        if exe:
            must(rows == targets[k], f"library mismatch {axis}:{k}")
        encoded = "".join(" ".join(map(str, row)) + "\n" for row in sorted(rows))
        digest = hashlib.sha256(encoded.encode("ascii")).hexdigest()
        print(axis, k, "sets", len(rows), "rounds", waves, "calls", calls,
              "sha256", digest, "compared" if exe else "python", flush=True)


if __name__ == "__main__":
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    for axis in "HV":
        run(axis, limit, sys.argv[1] if len(sys.argv) > 1 else None)

