"""Audit both disjoint searches. Recheck each longest word by a quadratic
calculation from the definition, with no recurrence from either search."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import re


def check(ok, message):
    if not ok:
        raise ValueError(message)


def readings(w):
    # North is +y. Use a complex point, one unit step after every turn.
    pos, heading = 0j, 1j
    path = []
    for x in w:
        path.append(pos)
        heading *= (-1j if x == '0' else 1j)
        pos += heading
    return path


def literal(w):
    sites = readings(w)
    seed = set()
    values = []
    for i in range(len(w) + 1):
        first = {}
        for t in range(i, len(w)):
            if sites[t] not in first:
                first[sites[t]] = w[t]
        cut = {p for p, x in first.items() if x == '1'}
        if i == 0:
            seed = cut
        values.append(len(cut))
    board = set(seed)
    for z, bit in zip(sites, w):
        check((z in board) == (bit == '1'), ('physics', w))
        board.symmetric_difference_update([z])
    return max(values), sorted((int(z.real), int(z.imag)) for z in seed), values


def audit(folder, cap, parts, kind):
    files = [folder / f'{j:03d}.txt' for j in range(parts)]
    check(set(files) == set(folder.glob('[0-9]*.txt')), ('coverage', folder))
    hist = {}
    nums = [0] * (cap + 1)
    height = [-1] * (cap + 1)
    ways = [0] * (cap + 1)
    sample = [''] * (cap + 1)
    steps = 0
    jobs = set()
    split = 14 if kind == 'back' else 13
    for j, file in enumerate(files):
        lines = file.read_text(encoding='ascii').splitlines()
        check(len(lines) == cap + 3, ('format', file))
        match = re.fullmatch(kind + r' (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) done', lines[-1])
        check(match, ('missing successful end', file))
        m, piece, p, tasks, used, total = map(int, match.groups())
        jobs.add(tasks)
        check((m, piece, p, used) == (cap, j, parts, len(range(j, tasks, parts))), ('assignment', file))
        h = lines[-2].split()
        check(h[0] == 'length', ('histogram', file))
        lengths = list(map(int, h[1:]))
        check(sum(lengths) == total and min(lengths) >= 0 and len(lengths) <= 1536, ('lengths', file))
        # Each word has at most two children. Starting from the root,
        # the first oversized length counter could not have wrapped.
        check(lengths[0] <= 1 and total < 2**62, ('word-count bound', file))
        check(all(nxt <= 2*prev for prev,nxt in zip(lengths[split:], lengths[split+1:])),
              ('branching after shard assignment', file))
        steps += total
        for t, cnt in enumerate(lengths):
            hist[t] = hist.get(t, 0) + cnt
        local = 0
        for i, line in enumerate(lines[:-2]):
            q = re.fullmatch(r'peak (\d+) (\d+) (\d+) (\d+) ([01]*)', line)
            check(q and int(q[1]) == i, ('row', file, i))
            count, high, n = map(int, q.groups()[1:4])
            word = q[5]
            local += count
            nums[i] += count
            check(0 <= n <= count and len(word) == high and high < len(lengths), ('height', file, i))
            if not count:
                check(n == high == 0, ('empty', file, i))
                continue
            check(n > 0 and lengths[high] >= n and literal(word)[0] == i, ('witness', file, i))
            if high > height[i]:
                height[i], ways[i], sample[i] = high, n, word
            elif high == height[i]:
                ways[i] += n
                sample[i] = min(word, sample[i])
        check(local == total, ('totals', file))
    check(len(jobs) == 1, ('split totals', folder))
    check(hist.get(split, 0) == next(iter(jobs)), ('split layer', folder))
    check(hist[0] == 1 and max(height) == max(hist) and min(hist.values()) > 0, ('hist totals', folder))
    check(all(hist[t+1]<=2*hist[t] for t in range(len(hist)-1)), ('global branching', folder))
    check(max(hist[t] for t in hist)<2**62 and steps<2**62, ('integer range',folder))
    check(min(nums) > 0 and min(ways) > 0, ('missing budget', folder))
    print(kind, 'parts', parts, 'cut', split, 'tasks', next(iter(jobs)), 'words', steps, 'incl empty')
    return (nums, height, ways, [hist[t] for t in range(len(hist))]), sample


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('backward', type=Path)
    ap.add_argument('forward', type=Path)
    ap.add_argument('budget', type=int)
    ap.add_argument('parts', type=int)
    ap.add_argument('--forward-parts', type=int)
    ap.add_argument('--witnesses', action='store_true')
    args = ap.parse_args()
    m = args.budget
    tables, a = audit(args.backward, m, args.parts, 'back')
    other, b = audit(args.forward, m, args.forward_parts or args.parts, 'forward')
    check(tables == other, 'disagreement between the two algorithms')
    counts, maximum, ways, hist = tables
    check(all(i < j for i, j in zip(maximum, maximum[1:])), 'non-strict budgets, recalculate cumulative peaks')
    print('budget | words of exact peak | cumulative | longest | number of longest')
    for i in range(m + 1):
        print(i, counts[i], sum(counts[:i+1]), maximum[i], ways[i])
    print('sha256(length histogram)', sha256(' '.join(map(str, hist)).encode('ascii')).hexdigest())
    print('Both enumerations agree on all peak counts, maxima, multiplicities and all lengths.')
    if args.witnesses:
        for i in range(m+1):
            w = min(a[i], b[i])
            high, seed, values = literal(w)
            check(high == i and len(w) == maximum[i], ('extremal', i))
            print('peak', i, 'witness', w)
            print('initial black cells', seed)
            print('first peak cut', values.index(i))


if __name__ == '__main__':
    main()
