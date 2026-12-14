"""Rebuild the finite ledger and verify the unbounded strip certificate."""
from __future__ import annotations

import argparse
from pathlib import Path
import os
import tempfile

from bands import read_bands
from inverse import geometry
from jumps import certify
from ledger import HERE, generate, read_values, require, simulate
from thresholds import profile


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe',type=Path,default=HERE/('backward.exe' if os.name=='nt' else 'backward'))
    parser.add_argument('--jobs',type=int,default=1,choices=range(1,9))
    parser.add_argument('--proof',type=Path,help='optional raw site list for byte-for-byte comparison')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='ledger-',dir=HERE) as tmp:
        folder=Path(tmp)
        generate(folder,args.proof)
        simulate(folder,args.exe,args.jobs)
        rows,step=read_bands(folder,read_values(folder))
        dest=folder/'thresholds.csv'
        T=profile(rows,step,dest)
        require(dest.read_bytes()==(HERE/'thresholds.csv').read_bytes(),'threshold file')
        geometry(rows,step,T)
        certify()
    print('PASS: every length r >= 5 and target n >= 211 is covered with at most four black sites.')


if __name__=='__main__':
    main()
