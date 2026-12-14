"""Single entry point for the translated-patch experiments, Python >= 3.10.

Without arguments run the inexpensive Python checks. Use --tri or
--full with --exe PATH for the C++ calculation. A fresh directory is required
for a new calculation so incomplete or stale worker files cannot mix.
"""
import argparse
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SLIM = ('1x12','12x1','2x6','6x2','3x5','5x3')

def run(*args):
    print('+', ' '.join(str(z) for z in args), flush=True)
    subprocess.run(args, check=True, cwd=ROOT)

def small():
    run(sys.executable, ROOT/'tools'/'witness.py')
    run(sys.executable, ROOT/'tools'/'cycles.py')
    run(sys.executable, ROOT/'tools'/'markers.py')
    run(sys.executable, ROOT/'counts'/'verify.py', '--slim','--seven')
    run(sys.executable, ROOT/'tools'/'sharp.py')

def digest(path):
    # Compare the data, independent of gzip implementations and timestamps.
    load = gzip.open if path.suffix=='.gz' else open
    h = hashlib.sha256()
    with load(path,'rb') as f:
        for part in iter(lambda:f.read(1<<20), b''):
            h.update(part)
    return h.hexdigest()

def compare(folder):
    for p in sorted(folder.iterdir()):
        if not p.is_file():
            continue
        expect = ROOT/'data'/p.name
        if p.suffix=='.json':
            same=json.loads(expect.read_text())==json.loads(p.read_text())
        else:
            same=digest(p)==digest(expect)
        if not same:
            raise RuntimeError(f'output mismatch for {p.name}')
        print('Matches', p.name)

def tri_test(folder):
    rows=[]
    for p in folder.glob('stats-*.csv'):
        with p.open() as f:
            rows.extend(csv.DictReader(f))
    def total(key): return sum(int(v[key]) for v in rows)
    if not (len(rows)==6 and total('direct')-total('extra')==18333
            and total('rays')==152 and not total('missing')
            and max(int(v['maxD']) for v in rows)==50522):
        raise ValueError('triomino regression failed')
    for p in folder.glob('rays-*.csv'):
        with p.open() as f:
            if any(int(v['extra']) for v in csv.DictReader(f)):
                raise ValueError('positive slope in triomino test')
    print('PASS. All translated triominoes.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--tri',action='store_true',help='small C++ regression')
    mode.add_argument('--full',action='store_true',help='rerun the entire census')
    mode.add_argument('--report',action='store_true',help='aggregate a completed raw directory')
    p.add_argument('--exe',type=Path,help='path to the compiled census executable')
    p.add_argument('--cycles',type=Path,help='also replay all excursion cycles with this executable')
    p.add_argument('--threads',type=int,default=min(8,os.cpu_count() or 2))
    p.add_argument('--raw',type=Path,default=Path('run'),help='output directory for raw files')
    p.add_argument('--output',type=Path,help='save rebuilt tables here, default RAW/report')
    p.add_argument('--no-compare',action='store_true',help='do not compare with the included data/')
    args=p.parse_args()
    raw=args.raw.absolute()
    if args.tri or args.full:
        if not args.exe or not args.exe.is_file():
            p.error('--exe must point to the census executable')
        if raw.exists() or not 1<=args.threads<=64:
            p.error('--raw must be a fresh directory and --threads must lie in 1..64')
        exe=args.exe.absolute()
        def chunk(group,mode,dest,begin=1,end=65535):
            dest.mkdir(exist_ok=False,parents=True)
            more=['--save'] if mode!='direct' else []
            run(exe,'--group',group,'--mode',mode,'--H','256','--limit','1200',
                '--threads',str(args.threads),'--begin',str(begin),'--end',str(end),
                '--out',dest,*more)
        if args.tri:
            chunk('tri','both',raw)
            tri_test(raw)
            return
        chunk('4x4','rays',raw/'full')
        for i in range(16):
            chunk('4x4','direct',raw/'direct'/f'chunk{i:02d}',max(1,4096*i),4096*i+4095)
        for group in SLIM:
            for mode in ('rays','direct'):
                chunk(group,mode,raw/'slim'/(group+'-'+mode))
    if args.full or args.report:
        folder=args.output.absolute() if args.output else raw/'report'
        if folder.exists():
            p.error('specify a fresh --output directory')
        run(sys.executable,ROOT/'counts'/'verify.py','--direct',raw/'direct',
            '--rays',raw/'full','--slim',raw/'slim','--seven',raw/'slim')
        run(sys.executable,ROOT/'tools'/'report.py',raw,folder)
        run(sys.executable,ROOT/'tools'/'windows.py',raw,folder,'--shapes',folder/'shapes.csv.gz')
        if not args.no_compare:
            run(sys.executable,ROOT/'tools'/'units.py','--compare',raw)
        if args.cycles:
            run(sys.executable,ROOT/'tools'/'cycles.py','--raw',raw,'--out',folder,
                '--exe',args.cycles.absolute(),'--threads',str(args.threads),'--save')
            run(sys.executable,ROOT/'tools'/'markers.py','--out',folder,'--save')
        if not args.no_compare:
            compare(folder)
    small()

if __name__=='__main__':
    main()
