"""Bind archived U lines to independently reconstructed third contacts.

Default: replay just the pair parents with U and all their indicated contacts.
--all-parents also replays the other pair parents and checks the per-shard
third-contact counts. No triple is followed past its third initial black site.
This does not establish closure of the subsequent trajectory. See CONTACT_CHECK.md.
"""
import argparse
import hashlib
import os
from pathlib import Path
import struct
import subprocess
from collections import defaultdict

HERE = Path(__file__).resolve().parent
FAMILIES = ('near', 'outer', 'inner', 'planes', 'spaces')
PARTS = (1024, 768, 768, 1024, 46)
DIMS = (0, 0, 1, 1, 2)
PARENTS = (2274567, 82675, 506)
PLAN_SHA256 = (
    'f2885d5c388e17f7db71d387f0f0f0e4165c1884ff3f159e055c20449f9d682c',
    '313a0a713da4f3db2ce8c124d3a9f1bc27713ea4cab5568ec74f23f438ef3628',
    'fade68f3e55434f8e81a4ed8f7e39493510c163b03e48571a185d9221ce9eea9',
)
RELEASE_U = (0, 157, 13002, 2289, 523)


def require(condition, *why):
    if not condition:
        raise ValueError(why)


def sample(text):
    try:
        name, number = text.split(':')
        f, j = FAMILIES.index(name), int(number)
        if 0 <= j < PARTS[f]:
            return f, j
    except ValueError:
        pass
    raise argparse.ArgumentTypeError('expected FAMILY:SHARD, for example inner:0')


def read_shard(src, f, j, tasks):
    path = src / FAMILIES[f] / f'{j:04d}.txt'
    lines = path.read_text(encoding='ascii').splitlines()
    d = DIMS[f]
    expected = (['points'] if f == 0 else ['sweep' if f <= 2 else 'surface', str(d)])
    expected += [str(j), str(PARENTS[d]), str(PARTS[f])]
    last = lines[-1].split()
    require(last[:len(expected)] == expected, path, 'wrong progression')
    terms = [v.split('=', 1) for v in last[len(expected):]]
    fields = dict(terms)
    require(len(fields) == len(terms), path, 'duplicate field')
    values = {k: int(v) for k, v in fields.items() if k != 'at'}
    require(min(values.values()) >= 0, path, 'negative count')
    require(values['rows'] == len(range(j, PARENTS[d], PARTS[f])), path, 'row count')
    allowed = set() if f == 0 else {'F', 'exposure', 'hist' if f <= 2 else 'dim'}
    serial = 0
    for line in lines[:-1]:
        tag, *v = line.split()
        if tag in allowed:
            continue
        require(tag == 'U' and line.startswith('U '), path, line)
        a = tuple(map(int, v))
        require(a and a[0] in range(j, PARENTS[d], PARTS[f]), path, line)
        tasks[d][a[0]].append((f, serial, len(a), *a))
        serial += 1
    require(values['unresolved'] == serial, path, 'U count')
    return values


def stream(pipe, args, selected, tasks):
    pipe.write(f'CONTACT1 {int(args.all_parents)}\n'.encode('ascii'))
    total = 0
    row = struct.Struct('<10h')
    for d, size in enumerate(PARENTS):
        keys = [(f, j) for f, j in selected if DIMS[f] == d]
        if not keys:
            continue
        tab = (args.plans / f'd{d}.bin').read_bytes()
        require(len(tab) == row.size * size and hashlib.sha256(tab).hexdigest() == PLAN_SHA256[d],
                'wrong parent table', d)
        if not args.all_parents:
            ids = sorted(tasks[d])
        elif args.sample:
            ids = sorted({g for f, j in keys for g in range(j, size, PARTS[f])})
        else:
            ids = range(size)
        print(f'd{d}  parents selected {len(ids):,}', flush=True)
        for rank, g in enumerate(ids, 1):
            pending = tasks[d].get(g, ())
            header = (d, g, len(pending), *row.unpack_from(tab, row.size * g))
            pipe.write((' '.join(map(str, header)) + '\n').encode('ascii'))
            for case in pending:
                pipe.write((' '.join(map(str, case)) + '\n').encode('ascii'))
            if args.progress and rank % args.progress == 0:
                print(f'd{d}  sent {rank:,}/{len(ids):,}', flush=True)
        total += len(ids)
        del tab
    pipe.write(b'-1\n')
    return total


def check_counts(key, stats, archived):
    f, j = key
    rows, pre, outside, slab, far = stats
    val = archived[key]
    require(rows == val['rows'] and far == 22 * rows, FAMILIES[f], j, stats, 'parents or far')
    if f in (0, 3, 4):
        require(pre == val['pre'], FAMILIES[f], j, 'parent prefix length', pre, val['pre'])
    elif f == 1:
        extra = val['pre'] - pre
        require(0 <= extra <= 104 * 64 * rows and extra % 104 == 0, 'outer prefix', j)
    else:
        require(pre <= val['pre'], 'inner prefix', j)
    if f == 0:
        require(slab == 0 and val['cases'] == outside, 'near count', j)
    elif f <= 2:
        require(val['near'] == outside + slab, FAMILIES[f], j, 'near count')
        require(val['roots'] == (far if f == 1 else outside), FAMILIES[f], j, 'ray roots')
    else:
        require((val['near'], val['slab'], val['outer']) == (outside, slab, far),
                FAMILIES[f], j, 'surface classes', stats)


def verify_output(output, args, archived, nparents, expected_u):
    agg, cases = {}, {}
    lines = output.decode('ascii').splitlines()
    require(lines and lines[-1].startswith('OK '), 'no completion line')
    parents, steps, size, reads, last = map(int, lines[-1].split()[1:])
    require(parents == nparents and size == sum(expected_u), 'wrong total', lines[-1])
    for line in lines[:-1]:
        tag, f, j, *payload = line.split()
        key = int(f), int(j)
        if tag == 'A':
            require(args.all_parents and key not in agg, 'repeated aggregate', line)
            agg[key] = tuple(map(int, payload))
            continue
        require(tag == 'H' and key in archived, 'unknown response', line)
        i, d, *v = map(int, payload)
        require(0 <= d <= 3 and len(v) == 6 + 3 * d, 'bad handoff shape', line)
        require(0 <= i < archived[key]['unresolved'] and (*key, i) not in cases, 'bad ordinal', line)
        cases[*key, i] = (' '.join(map(str, (i, d, *v))) + '\n').encode('ascii')
    require(len(cases) == size, 'missing handoff')
    proofs = 0
    for key, source in archived.items():
        f, j = key
        if args.all_parents:
            check_counts(key, agg[key], archived)
        if source['unresolved']:
            proof = args.deferred / f'{FAMILIES[f]}-{j:04d}.txt'
            inputs = b''.join(cases[f, j, k] for k in range(source['unresolved']))
            with proof.open('rt', encoding='ascii') as file:
                require(file.readline().rstrip('\r\n') == 'input ' + hashlib.sha256(inputs).hexdigest(),
                        'residual handoff', proof)
            proofs += 1
    print(('SAMPLE' if args.sample else 'COMPLETE') +
          (' / all pair parents' if args.all_parents else ' / U-bearing pair parents only'))
    print(f'parents {parents}  pair steps {steps}  U contacts {size}  '
          f'three-site reads to contact {reads}  latest third contact {last}')
    print(f'matched deferred input headers {proofs}')
    if args.all_parents:
        print(f'matched independent contact counts for {len(archived)} main shards')
    print('No trajectory after the third contact was checked here.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, default=HERE, help='five main shard directories')
    p.add_argument('--deferred', type=Path, help='default <source>/deferred')
    p.add_argument('--plans', type=Path, default=Path('bin/all'), help='directory of d0.bin, d1.bin, d2.bin')
    p.add_argument('--exe', type=Path, required=True, help='standalone C++ contact checker')
    p.add_argument('--sample', type=sample, action='append', metavar='FAMILY:SHARD',
                   help='restrict to named shard, repeatable, always labels the result SAMPLE')
    p.add_argument('--all-parents', action='store_true',
                   help='also check counts on all selected pair parents (large job without --sample)')
    p.add_argument('--progress', type=int, default=0, metavar='N', help='print after sending each N parents')
    a = p.parse_args()
    require(a.progress >= 0, 'invalid progress interval')
    if a.deferred is None:
        a.deferred = a.source / 'deferred'
    selected = sorted(set(a.sample)) if a.sample else [(f, j) for f, n in enumerate(PARTS) for j in range(n)]
    tasks = [defaultdict(list) for _ in PARENTS]
    archived = {(f, j): read_shard(a.source, f, j, tasks) for f, j in selected}
    expected_u = [sum(s['unresolved'] for (k, _), s in archived.items() if k == f) for f in range(5)]
    if not a.sample:
        require(tuple(expected_u) == RELEASE_U, 'unexpected root totals for this release', expected_u)
    print('U by family', dict(zip(FAMILIES, expected_u)), flush=True)
    flags = subprocess.IDLE_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
    with subprocess.Popen([str(a.exe.resolve())], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          creationflags=flags) as child:
        try:
            n = stream(child.stdin, a, selected, tasks)
            child.stdin.close()
            output = child.stdout.read()
            require(child.wait() == 0, 'contact checker rejected its input')
        except BaseException:
            if child.poll() is None:
                child.kill()
            child.wait()
            raise
    verify_output(output, a, archived, n, expected_u)


if __name__ == '__main__':
    main()
