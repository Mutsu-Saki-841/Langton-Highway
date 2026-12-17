"""One single-process Cartesian replay, checkpointed by original input shard.
Run from Highway-II. Only the directory passed by --out is ever written.
"""
import argparse
from collections import Counter
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HOME = Path(__file__).resolve().parent
PEAKS = HOME.parent
TRIPLES = PEAKS.parent
sys.path.insert(0, str(PEAKS))
import sections
from sections import families, need

PARTS = ('main', 'deferred', 'extra')
WORK = [(k, i) for k in ('near', 'outer', 'inner', 'planes', 'spaces')
        for i in range(families[k])]
FIELDS = ('leaves P Q A active activeQ activeA flat words rings steps '
          'maxE maxK maxR fallback').split()
EXPECTED = dict(leaves=478307, P=1320973, Q=1013384, A=231337,
                words=4886, rings=315177, maxE=None)
VERSION = 'cartcheck-v1'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def attach(h, name, data):
    label = name.encode('ascii')
    h.update(len(label).to_bytes(4, 'little'))
    h.update(label)
    h.update(len(data).to_bytes(8, 'little'))
    h.update(data)


def code_digest():
    h = hashlib.sha256()
    for file in ('physical.hpp', 'main.cpp', 'run.py', '../sections.py', '../dual.py',
                 '../../spectrum/profiles.py', '../../spectrum/archive.py',
                 '../../spectrum/project.py', '../../all/work.py', '../../all/shapes.py',
                 '../../all/complete.py', '../../all/origin.py'):
        attach(h, file, (HOME / file).read_bytes().replace(b'\r\n', b'\n'))
    return h.hexdigest()


def packet(a, k, i, seen):
    """Authenticate the input split. Pass the raw formula rows on to C++."""
    label = f'{k}-{i:04d}'
    subname = f'{i:04d}.txt'
    digest = hashlib.sha256()
    expected = Counter()
    data = bytearray((label + '\n').encode('ascii'))
    def material(tag, p, required=True):
        if not required and not p.exists():
            attach(digest, 'absent/' + tag, b'')
            return b''
        val = p.read_bytes()
        if p.suffix == '.gz':
            val = gzip.decompress(val)
        val = val.replace(b'\r\n', b'\n')
        attach(digest, tag, val)
        return val

    material('all', a.source / k / subname)
    material('residual', a.source / 'deferred' / (label + '.txt'), False)
    material('archive', a.archive / k / subname, k != 'near')
    material('extra', a.extra / k / (subname + '.gz'))
    short = material('short', a.brief / k / subname).splitlines()
    # No S was retained in this edition. Reject a new edition with any S.
    need(len(short) == 2 and short[1].split()[0] == b'short'
         and int(short[1].split()[3]) == 0, label, 'unhandled S input')
    for number, part in enumerate(PARTS):
        # This includes dual.job for extra and validate for each residual tree.
        leaves = sections.leaves(a, k, i, part)
        need(leaves is not None, label, part)
        raw, head = sections.auth(leaves)
        name = label + '-' + part + '.txt.gz'
        def table(key, folder, wanted):
            p = folder / name
            if not wanted:
                need(not p.exists(), 'unexpected chart archive', p)
                attach(digest, 'absent/' + key + '/' + name, b'')
                return b'', [], 0
            seen[key].add(name)
            u = material(key + '/' + name, p)
            need(u.startswith(head) and u.endswith(b'\n'), label, part, key, 'leaf hash')
            footer = u.rfind(b'\ntotal ')
            need(footer >= len(head) - 1, label, part, key, 'missing footer')
            v = list(map(int, u[footer+7:].split()))
            need(len(v) == 11 and min(v) >= 0 and v[0] == len(leaves), p, v)
            body = u[len(head):footer+1]
            return body, v, body.count(b'\n')

        take = bool(leaves)
        rich = take and part != 'extra'
        p, u, n = table('P', a.directory, take)
        q, v, nq = table('Q', a.ratings, rich)
        form, w, na = table('A', a.folder, rich)
        if rich:
            need(u == w and u[:4] == v[:4] and nq == u[2] == v[4] and na == u[4],
                 label, part, 'P/Q/A sizes')
        elif take:
            need(u[4] == u[5] == 0, label, part, 'unexpected A')
        count = u[2] if take else 0
        expected.update(leaves=len(leaves), P=count, Q=nq, A=na)
        data.extend(f'{number} {len(leaves)} {n} {count} {nq} {na}\n'.encode('ascii'))
        data.extend(raw)
        data.extend(p)
        data.extend(q)
        data.extend(form)
    attach(digest, 'replay', data)
    return label, data, digest.hexdigest(), expected


def canonical(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(',', ':')).encode('ascii')


def validate(record, expected):
    need(set(record) == set(FIELDS) and all(type(x) is int and x >= 0
         for x in record.values()), 'bad counters')
    need(all(record[key] == expected[key] for key in ('leaves', 'P', 'Q', 'A')),
         'chart count mismatch', record, expected)
    need(record['activeA'] <= record['activeQ'] <= record['active'] <= 3*record['P']
         and record['flat'] <= record['active']
         and record['activeA'] <= 3*record['A'] and record['activeQ'] <= 3*record['Q']
         and record['fallback'] <= record['P'] + record['active']
         and record['steps'] >= 104*(record['P'] + record['active']), record)


class Worker:
    def __init__(self, exe):
        self.exe = exe
        self.child = None

    def process(self, label, data):
        if self.child is None:
            self.child = subprocess.Popen([str(self.exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
        h = self.child
        h.stdin.write(str(len(data)).encode('ascii') + b'\n')
        h.stdin.write(data)
        h.stdin.flush()
        answer = h.stdout.readline().decode('ascii').split()
        need(answer[:2] == ['done', label] and len(answer) == len(FIELDS)+2,
             label, 'no successful physical verification', answer)
        return dict(zip(FIELDS, map(int, answer[2:]), strict=True))

    def finish(self, normal):
        h = self.child
        if h is None:
            return
        if normal:
            h.stdin.write(b'0\n')
            h.stdin.close()
            need(not h.stdout.read() and h.wait() == 0, 'worker failed at EOF')
        else:
            h.stdin.close()
            h.wait()


def check(a):
    need(not a.partial and 0 <= a.start < a.stop <= len(WORK), 'bad interval')
    need(a.summary or a.exe is not None, '--exe required for replay')
    a.bank = a.archive
    a.bin = None
    code = code_digest()
    binary = None if a.exe is None else sha(a.exe.read_bytes())
    if not a.summary:
        a.out.mkdir(exist_ok=True, parents=True)
    worker = Worker(a.exe.resolve() if a.exe else None)
    totals = Counter()
    dig = hashlib.sha256()
    seen = {name: set() for name in 'PQA'}
    fresh = 0
    ok = False
    tick = time.monotonic()
    try:
        for idx in range(a.start, a.stop):
            k, i = WORK[idx]
            label, data, ident, sizes = packet(a, k, i, seen)
            path = a.out / f'{idx:04d}-{label}.json'
            header = {'version': VERSION, 'index': idx, 'shard': label, 'input': ident,
                      'source': code, 'exe': binary}
            if path.is_file():
                doc = json.loads(path.read_bytes())
                got = doc.pop('sha256')
                need(got == sha(canonical(doc)), path, 'changed log')
                result = doc.pop('verified')
                if binary is None:
                    binary = doc['exe']
                    need(isinstance(binary, str) and len(binary) == 64, path, 'binary identity')
                    header['exe'] = binary
                need(doc == header, path, 'different input, source or executable')
                validate(result, sizes)
            else:
                need(not a.summary, path, 'missing result')
                result = worker.process(label, data)
                validate(result, sizes)
                doc = {**header, 'verified': result}
                got = sha(canonical(doc))
                temp = path.with_suffix(f'.{os.getpid()}.part')
                temp.write_bytes(canonical({**doc, 'sha256': got}) + b'\n')
                need(not path.exists(), path, 'concurrent writer')
                temp.replace(path)
                fresh += 1
            attach(dig, label, bytes.fromhex(got))
            for key, value in result.items():
                if key.startswith('max'):
                    totals[key] = max(totals[key], value)
                else:
                    totals[key] += value
            if (idx+1-a.start) % a.every == 0 or idx+1 == a.stop:
                print('through', idx, label, 'fresh', fresh, 'P', totals['P'], 'active',
                      totals['active'], 'steps', totals['steps'], 'wall_s', round(time.monotonic()-tick, 2),
                      flush=True)
        ok = True
    finally:
        worker.finish(ok)
    need(code == code_digest() and (not a.exe or sha(a.exe.read_bytes()) == binary), 'code changed')
    full = a.start == 0 and a.stop == len(WORK)
    if full:
        for key, folder in [('P', a.directory), ('Q', a.ratings), ('A', a.folder)]:
            need(seen[key] == {f.name for f in folder.glob('*.txt.gz')}, 'extra archive files', key)
        for key, v in EXPECTED.items():
            if v is not None:
                need(totals[key] == v, key, totals[key], v)
    print('source', code, 'binary', binary)
    print('range', a.start, a.stop, 'shards', a.stop-a.start, 'digest', dig.hexdigest())
    print('base+units', totals['P']+totals['active'], 'totals', dict(totals))
    print('FULL CARTESIAN REPLAY VERIFIED' if full else 'PARTIAL. No global assertion.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sections.arguments(parser)
    parser.add_argument('--ratings', type=Path, default=PEAKS/'ratings')
    parser.add_argument('--brief', type=Path, default=PEAKS/'short')
    parser.add_argument('--exe', type=Path)
    parser.add_argument('--out', type=Path, default=HOME/'logs')
    parser.add_argument('--summary', action='store_true')
    parser.add_argument('--start', type=int, default=0)
    parser.add_argument('--stop', type=int, default=len(WORK))
    parser.add_argument('--every', type=int, default=25)
    args = parser.parse_args()
    need(args.every >= 1, '--every must be positive')
    check(args)