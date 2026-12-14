"""Build or verify the portable research archive. Python 3.10+ standard library.

Only documented source, data, audit and paper files enter the archive.
No raw worker directories, compiled programs, downloaded papers or caches.
"""
import argparse
from hashlib import sha256
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT/'output'/'langton-research.zip'
SUMS = ROOT/'SHA256SUMS'
PLAIN = ('README.md','REPRODUCE.md','QUERY.md','LONGWINDOWS.md','SHARP.md',
         'literature.md','census.cpp','cycles.cpp','peaks.cpp','output/pdf/langton.pdf',
         'formal/check.py','formal/README.md','formal/audit.txt','output/seven.py',
         'paper/langton.tex','paper/cut.pdf','paper/frozen.pdf','paper/patches.pdf',
         'paper/residues.pdf','paper/thresholds.pdf','paper/scaling.pdf',
         'counts/README.md','counts/match.cpp','counts/blank.txt','counts/verify.py')
GLOBS = ('formal/*.lean','tools/*.py','counts/*.csv','counts/*/*.csv',
         'audit/*.cpp','audit/*.md','audit/*.json','audit/*.csv','audit/*.cjs',
         'data/*.json','data/*.csv','data/*.csv.gz','data/*.json.gz')
MUST = ('data/shapes.csv.gz','data/branches.csv.gz','data/windows.csv.gz','data/maxima.csv',
        'data/peaks.csv','data/sharp.json','data/long-law.csv','data/cyclic-words.csv',
        'data/cycles.csv','data/results.json','data/factor-types.csv','data/spectrum.csv',
        'data/intercepts.csv','data/exceptional-branches.csv','data/radius.csv',
        'audit/summary.json','audit/published.json','audit/verified.csv','audit/window-check.cpp',
        'audit/WINDOWS.md','audit/window-report.cjs','audit/probes.csv','formal/Audit.lean',
        'formal/Blank.lean','tools/reproduce.py','tools/sharp.py','tools/wordruns.py',
        'tools/units.py','data/units.json.gz','audit/window-high.cpp','audit/window-high.csv',
        'audit/window-units.csv','audit/window-growth.csv','audit/window-maxima.csv',
        'audit/window-margins.csv')


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def collect():
    files = set(PLAIN)
    for glob in GLOBS:
        files.update(x.relative_to(ROOT).as_posix() for x in ROOT.glob(glob))
    check(set(MUST)<=files, 'missing release items '+str(set(MUST)-files))
    check(len([z for z in files if z.endswith('.lean')])==34,'Lean module count')
    for s in files:
        path = ROOT/s
        check(path.is_file() and path.stat().st_size and path.resolve().is_relative_to(ROOT),s)
    return sorted(files)


def checksum(path):
    h=sha256()
    with path.open('rb') as f:
        for piece in iter(lambda:f.read(1<<20),b''):
            h.update(piece)
    return h.hexdigest()


def verify():
    used = set()
    for line in SUMS.read_text(encoding='ascii').splitlines():
        dg, name = line.split('  ',1)
        p = PurePosixPath(name)
        check(not p.is_absolute() and '..' not in p.parts and '\\' not in name and
              (ROOT/p).resolve().is_relative_to(ROOT) and name not in used, name)
        check(checksum(ROOT/p)==dg, 'SHA-256 mismatch for '+name)
        used.add(name)
    check(used==set(collect()), 'source and manifest have different file lists')
    print(f'PASS. Verified {len(used)} SHA-256 digests.')


def build():
    names = collect()
    lines = [checksum(ROOT/n)+'  '+n+'\n' for n in names]
    SUMS.write_bytes(''.join(lines).encode('ascii'))
    verify()
    with ZipFile(DEST,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for n in names+[SUMS.name]:
            zi=ZipInfo('langton-three/'+n,date_time=(2026,12,13,0,0,0))
            zi.create_system=3
            zi.external_attr=0o100644<<16
            zi.compress_type=ZIP_STORED if n.endswith('.gz') else ZIP_DEFLATED
            z.writestr(zi,(ROOT/n).read_bytes())
    with ZipFile(DEST) as z:
        check(z.testzip() is None and len(z.namelist())==len(names)+1,'archive verification')
        for n in names+[SUMS.name]:
            check(sha256(z.read('langton-three/'+n)).hexdigest()==checksum(ROOT/n),n)
    digest = checksum(DEST)
    DEST.with_suffix('.zip.sha256').write_bytes((digest+'  '+DEST.name+'\n').encode('ascii'))
    print(f'PASS. {len(names)+1} archive entries, {DEST.stat().st_size:,} bytes.')
    print(digest,DEST.name)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    op = parser.add_mutually_exclusive_group(required=True)
    op.add_argument('--verify',action='store_true')
    op.add_argument('--build',action='store_true')
    args=parser.parse_args()
    build() if args.build else verify()
