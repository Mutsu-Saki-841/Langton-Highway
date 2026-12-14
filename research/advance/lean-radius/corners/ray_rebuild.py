"""Rebuild all ordinary-ray fee and large-window profiles from the public roots.

Requires the original project tree, Python 3.10+ and a C++17 compiler.
No archive is modified. Intermediate files live in a private directory.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
import gzip
from pathlib import Path
import subprocess
import sys
import tempfile

from remote import HERE,HOME,BOXES,check

ARCHIVE=HOME.parent/'data'/'branches.csv.gz'


def extract(where):
    with gzip.open(ARCHIVE,'rb') as stream, ExitStack() as stack:
        targets={group:stack.enter_context((where/(group+'.rays')).open('xb'))
                 for group in ['4x4',*BOXES]}
        label,header=next(stream).split(b',',1)
        check(label==b'group','archive label')
        for out in targets.values():out.write(header)
        for line in stream:
            group,row=line.split(b',',1)
            targets[group.decode('ascii')].write(row)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tmp-root',type=Path)
    p.add_argument('--jobs',type=int,default=1)
    cmd=p.add_mutually_exclusive_group()
    cmd.add_argument('--compiler',default='c++',help='GNU-compatible C++ compiler')
    cmd.add_argument('--zig',help='Zig executable for zig c++')
    cmd.add_argument('--exe',type=Path,help='existing remote_rays executable')
    p.add_argument('--diagonal',action='store_true',help='also check side-elites.csv.gz')
    p.add_argument('--rim',action='store_true',help='also check rim-rays.csv.gz')
    args=p.parse_args()
    if args.jobs<1:p.error('Require positive jobs.')
    with tempfile.TemporaryDirectory(prefix='ant-ties-',dir=args.tmp_root) as tmp:
        path=Path(tmp).resolve()
        exe=path/('rays.exe' if sys.platform=='win32' else 'rays')
        if args.exe:
            exe=args.exe.resolve(strict=True)
        else:
            driver=[args.zig,'c++'] if args.zig else [args.compiler]
            subprocess.run([*driver,'-O3','-std=c++17',str(HERE/'remote_rays.cpp'),
                            '-o',str(exe)],check=True)
        extract(path)
        def worker(shard):
            name=path/f'{shard}.csv'
            subprocess.run([str(exe),str(path/'4x4.rays'),str(path),str(name),
                            str(shard),str(args.jobs)],check=True)
            return str(name)
        with ThreadPoolExecutor(args.jobs) as pool:
            names=list(pool.map(worker,range(args.jobs)))
        subprocess.run([sys.executable,'-B',str(HERE/'harvest.py'),*names],check=True)
        if args.diagonal:
            subprocess.run([sys.executable,'-B',str(HERE/'side_catalog.py'),*names],check=True)
        if args.rim:
            subprocess.run([sys.executable,'-B',str(HERE/'side_catalog.py'),'--rim',*names],check=True)
    print('PASS. All ledgers rebuilt and compared.')


if __name__=='__main__':main()
