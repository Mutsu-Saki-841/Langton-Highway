"""Verify exact SHA-256 hashes, with a decompressed-data portability mode."""
from pathlib import Path
import argparse
import hashlib
import gzip

HERE = Path('advance/budget')
SURFACE = [Path('advance/global/data')/s for s in
           ('index.csv','profiles.csv','short.csv')]
INPUTS = [Path(s) for s in (
    'advance/global/surface.cpp',
    'advance/strips/budget-coefficients.csv', 'advance/strips/check_strips.py',
    'advance/strips/short-roots.csv',
    'audit/check.cpp', 'audit/window-growth.csv', 'audit/window-units.csv',
    'census.cpp', 'counts/blank.txt', 'data/branches.csv.gz', 'data/maxima.csv',
    'data/results.json', 'data/shapes.csv.gz', 'data/windows.csv.gz',
    'tools/placement.py', 'tools/witness.py', 'tools/wordruns.py')]


def digest(path, logical):
    h = hashlib.sha256()
    op = gzip.open if logical and path.suffix == '.gz' else open
    with op(path, 'rb') as f:
        for block in iter(lambda: f.read(1<<20), b''):
            h.update(block)
    return h.hexdigest()


def produce(paths, name, logical, write):
    rows = [f'{digest(path,logical)}  {path.as_posix()}\n'
            for path in sorted(paths,key=lambda p:p.as_posix())]
    text = ''.join(rows).encode('ascii')
    target = HERE / name
    if write:
        target.write_bytes(text)
    elif target.read_bytes() != text:
        expected = set(target.read_text(encoding='ascii').splitlines())
        changes = sorted(expected.symmetric_difference(s.rstrip() for s in rows))
        raise ValueError(f'{name} differs: {changes}')
    print('PASS.', name, len(rows), 'entries')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    p.add_argument('--logical', action='store_true', help='ignore gzip encoding differences')
    p.add_argument('--surface', action='store_true', help='include optional cross-check inputs')
    a = p.parse_args()
    outputs = [p for p in (HERE/'data').iterdir() if p.is_file() and p.suffix in {'.csv','.gz','.json'}]
    sources = [*HERE.glob('*.cpp'), *HERE.glob('*.py'), *HERE.glob('*.md')]
    if not a.logical or a.write:
        produce(outputs+sources, 'SHA256SUMS', False, a.write)
    produce(outputs+sources, 'SHA256-PLAIN', True, a.write)
    produce(INPUTS, 'SHA256-INPUTS', False, a.write)
    if a.surface:
        produce(SURFACE, 'SHA256-SURFACE', False, a.write)
