"""Larger independent runs of the connection tree, without sharing binaries.
Use in a separate working copy if the logs already exist.
"""
from pathlib import Path
import sys
import argparse
import concurrent.futures
import shutil
import os

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent / 'connections'))
import tree
tree.ROOT=ROOT
tree.BUILD=ROOT / 'build'
env_flags=getattr(tree.subprocess, 'CREATE_NO_WINDOW', 0)


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--budget',type=int,choices=(20,21,22,23,24),default=22)
    ap.add_argument('--jobs',type=int,choices=(1,2,3),default=1)
    ap.add_argument('--cc',default=shutil.which('gcc') or 'cc')
    ap.add_argument('--parts',type=int,choices=(0,1,2),nargs='+',default=(0,1,2))
    args=ap.parse_args()
    d=ROOT/f'q{args.budget}'
    if len(set(args.parts))!=len(args.parts) or any((d/f'run-{n}.txt').exists() for n in args.parts):
        raise SystemExit("choose each part once and preserve existing logs")
    d.mkdir(exist_ok=True)
    tree.BUILD=ROOT / 'build' / str(args.budget)
    tree.BUILD.mkdir(exist_ok=True,parents=True)
    exe=tree.build(args.budget,False,args.cc)
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        results=[pool.submit(tree.run,exe,d,n) for n in args.parts]
        for r in results:r.result()


if __name__=='__main__':main()
