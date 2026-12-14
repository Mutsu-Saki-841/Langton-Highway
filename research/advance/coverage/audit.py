"""Compare the packed joint menu to the 17 independent intermediate files.

Python 3.10+ and the standard library. See README.md for commands.
"""
from __future__ import annotations
import argparse
from array import array
import csv
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
UNIT = [str(i) for i in range(16)] + ["rays"]
N_SHORT, N_LONG, N_MENU = 3544157, 2452432, 99280


def inactive():
    # Reconstruct the blank orbit. All complex coordinates are small
    # integers. Division by the drift has dyadic real and imaginary parts.
    black = set()
    pos = []
    bits = []
    q, h = 0j, 1j
    t = 9977
    for i in range(t + 104):
        if i == t:
            initial = black.copy()
            heading = h
        pos.append(q)
        b = q in black
        bits.append(str(int(b)))
        black.symmetric_difference_update({q})
        h *= 1j if b else -1j
        q += h
    w = ''.join(bits)
    period = w[t:]
    d = q - pos[t]
    assert d == -2-2j and h == heading and w[t-1] != period[-1]
    footprint = set(pos[t:])

    def on_future(z):
        for p in footprint:
            k = (z-p)/d
            if not k.imag and not k.real % 1 and k.real > 0:
                return True
        return False

    assert all(not on_future(z) for z in black ^ {z+d for z in initial})
    used = set(pos)
    assert -8-7j not in used and not on_future(-8-7j)
    # A normalized anchor need not itself be black. Its entire square
    # lies in this rectangle when the radius is at most seven.
    assert max(pos.index(x+1j*y) for x in range(-7, 11)
               for y in range(-7, 11)) == 8234
    narrow = []
    cyc = period*2
    for r in range(5, 20):
        good = {cyc[i:i+r] for i in range(104)}
        narrow.append(sum(w[i:i+r] not in good for i in range(t)))
    assert narrow[0] == 199 and narrow[5] == 4542
    # Each maximal run of length L contributes one start of each exact
    # match length 20 through L. Invert this by adjacent differences.
    phase = {cyc[i:i+20]: i for i in range(104)}
    assert len(phase) == 104
    hist = Counter()
    for i in range(t):
        j = phase.get(w[i:i+20])
        if j is None:
            continue
        k = 20
        while i+k < len(w) and w[i+k] == period[(j+k) % 104]:
            k += 1
        assert i+k < len(w)
        hist[k] += 1
    terms = []
    for r in range(20, max(hist)+1):
        count = hist[r]-hist[r+1]
        assert count >= 0
        if count:
            terms.extend((r, count))
    rows = [('S', 199, r, v, 1, -8, -7) for r, v in enumerate(narrow, 5)]
    rows.append(('C', 199, 1, -8, -7, t, 0, *terms))
    return ''.join(','.join(map(str, row))+'\n' for row in rows).encode('ascii')


def prefix(line):
    # Independent parser for every cost, radius and short objective.
    a = line.split(b',', 7)
    if a[0] == b'S':
        return int(a[1]), max(abs(int(a[5])), abs(int(a[6]))), int(a[2]), int(a[3])
    assert a[0] == b'C' and 0 <= int(a[6]) <= 6
    return int(a[1]), max(abs(int(a[3])), abs(int(a[4]))), -int(a[6]), 0


def check_base(line, owner):
    f, rho, tag, value = prefix(line)
    g, bound, kind, w = owner
    assert g <= f and bound <= rho and tag == kind and w >= value


def verify_inactive(lines, table, indices):
    assert len(lines) == len(indices) == 16
    for line, i in zip(lines, indices):
        check_base(line, prefix(table[i]))
    left, right = [tuple(map(int, row.split(b',')[1:]))
                   for row in (table[indices[-1]], lines[-1])]
    assert left[5] == right[5] == 0 and left[4] >= right[4]
    points = {20, *(t+1 for row in (left, right) for t in row[6::2])}

    def score(row, r):
        return row[4]-sum(m*max(0, t+1-r) for t, m in zip(row[6::2], row[7::2]))
    assert all(score(left, r) >= score(right, r) for r in points)


def compare_map(folder, table, mapping, blank):
    # Every raw S or C has exactly one little-endian ID. We independently
    # check costs, radii, lengths, short scores, p and exact provenance.
    import sys
    ids = array('I')
    ids.frombytes(mapping)
    if sys.byteorder == 'big':
        ids.byteswap()
    assert ids.itemsize == 4 and len(ids) == N_SHORT + N_LONG + 16
    meta = list(map(prefix, table))
    assert len(meta) == N_MENU and len(set(table)) == N_MENU
    exact = [0]*len(meta)
    inputs = {}
    i = 0
    for unit in UNIT:
        hasher = sha256()
        with (folder/(unit+'.csv')).open('rb') as data:
            for line in data:
                hasher.update(line)
                if not line.startswith((b'S,', b'C,')):
                    continue
                j = ids[i]
                check_base(line, meta[j])
                if line == table[j]:
                    exact[j] += 1
                i += 1
        inputs[unit+'.csv'] = hasher.hexdigest()
    assert i == N_SHORT + N_LONG
    verify_inactive(blank.splitlines(keepends=True), table, ids[i:])
    for line, j in zip(blank.splitlines(keepends=True), ids[i:]):
        if line == table[j]:
            exact[j] += 1
    assert min(exact) == max(exact) == 1
    return inputs, list(ids[i:])


def packed(menu, blank):
    archive = menu.read_bytes()
    decoded = gzip.decompress(archive)
    rows = decoded.splitlines(keepends=True)
    assert len(rows) == N_MENU
    assert Counter(line[:1] for line in rows) == {b'S': 45212, b'C': 54068}
    return rows, dict(menu_sha256=sha256(archive).hexdigest(),
                      decoded_sha256=sha256(decoded).hexdigest(),
                      decoded_bytes=len(decoded), retained_rows=len(rows),
                      inactive_sha256=sha256(blank).hexdigest())


def main():
    if not __debug__:
        raise RuntimeError("run without Python -O")
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--checker', type=Path, help='compiled verify.cpp')
    group.add_argument('--packed-only', action='store_true')
    p.add_argument('--raw', type=Path, default=ROOT/'tmp'/'advance-joint')
    p.add_argument('--menu', type=Path, default=HERE.parent/'joint'/'data'/'menu.csv.gz')
    p.add_argument('--scratch', type=Path, default=ROOT/'tmp'/'advance-coverage')
    p.add_argument('--save-map', type=Path, help='optional new file for the witness IDs')
    p.add_argument('--record', action='store_true', help='regenerate reference results')
    args = p.parse_args()
    blank = inactive()
    table, packed_info = packed(args.menu, blank)
    ref = HERE/'report.json'
    log = HERE/'metrics.csv'
    if args.packed_only:
        if args.record or args.save_map:
            p.error('the full check is required for new files')
        old = json.loads(ref.read_text(encoding='ascii'))
        assert packed_info == old['packed']
        verify_inactive(blank.splitlines(keepends=True), table, old['inactive_owners'])
        print('Packed archive and 16 inactive witnesses verified. Unit rows were not read.')
        return

    raw = args.raw.resolve()
    reduced = (raw/'reduced.csv').read_bytes()
    assert [line for line in reduced.splitlines(keepends=True)
            if line.startswith((b'S,', b'C,'))] == table
    print('Packed S/C rows agree byte for byte with reduced.csv.', flush=True)
    args.scratch.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.scratch, prefix='joint-coverage-') as tmp:
        path = Path(tmp).resolve()/'owners.bin'
        result = subprocess.run([str(args.checker.resolve()), str(raw), str(path)],
                                input=blank, stdout=subprocess.PIPE, check=True)
        metric = result.stdout.decode('ascii').replace('\r\n', '\n')
        mapping = path.read_bytes()
    sampled = {row['group']: row for row in csv.DictReader(io.StringIO(metric))}
    assert int(sampled['all_short']['rows']) == N_SHORT
    assert int(sampled['all_long']['rows']) == N_LONG
    assert int(sampled['all_short']['identical']) == 45212
    assert int(sampled['all_long']['identical']) == 54068
    assert int(sampled['all_long']['onset_checks']) == 2*N_LONG
    hashes, tail = compare_map(raw, table, mapping, blank)
    report = dict(raw_sha256=hashes, reduced_sha256=sha256(reduced).hexdigest(),
                  packed=packed_info, inactive_owners=tail,
                  ordering=UNIT+['inactive'], map_bytes=len(mapping),
                  map_sha256=sha256(mapping).hexdigest())
    if args.record:
        ref.write_text(json.dumps(report, indent=2, sort_keys=True)+'\n',
                       encoding='ascii', newline='\n')
        log.write_text(metric, encoding='ascii', newline='\n')
    assert report == json.loads(ref.read_text(encoding='ascii'))
    assert metric == log.read_text(encoding='ascii')
    if args.save_map:
        with args.save_map.open('xb') as out:
            out.write(mapping)
    print('PASS. Every source record covered. Each retained row has a single exact origin.')
    print('Witness map SHA-256', report['map_sha256'])


if __name__ == "__main__":
    main()

