"""Black-box checks of the two C++ binaries on 25 masks.

Uses fresh private scratch subdirectories, never edits the input files.
The independent replay must reject a shifted sidecar count, a corrupted
onset, a deleted co-winner, and a fictitious extra co-winner.
"""
from collections import defaultdict
from pathlib import Path
import argparse
import os
import shutil
import subprocess
import tempfile


def link_or_copy(src,dst):
    try:
        os.link(src,dst)
    except OSError:
        shutil.copyfile(src,dst)


def require(flag,label):
    if not flag:raise ValueError(label)


def run_tests(base,source,threads):
    exe = '.exe' if os.name=='nt' else ''
    def probe(binary,bad=None,rows=None,mutate=False,k=threads):
        with tempfile.TemporaryDirectory(dir=base) as name:
            folder=Path(name)
            if binary=='review':
                dest=folder/'roots.csv'
                if mutate:
                    with (source/'roots.csv').open('rb') as f,dest.open('wb') as g:
                        first=f.readline().decode('ascii').rstrip().split(',')
                        first[14]=str(int(first[14])+1)
                        g.write((','.join(first)+'\n').encode('ascii'))
                        shutil.copyfileobj(f,g)
                else:
                    link_or_copy(source/'roots.csv',dest)
                if not rows:
                    link_or_copy(source/'finalists.csv',folder/'finalists.csv')
                else:
                    with (folder/'finalists.csv').open('w',encoding='ascii',newline='') as f:
                        for row in rows:f.write(','.join(map(str,row))+'\n')
            program=base/(binary+exe)
            if binary=='review' and (base/('reviewer'+exe)).is_file():
                program=base/('reviewer'+exe)
            p=subprocess.run([str(program.resolve()),str(k),name,'bench'],
                             capture_output=True,text=True)
            if bad:
                require(p.returncode and bad in p.stderr and not (folder/'bench.csv').exists(),
                        (bad,p.returncode,p.stdout,p.stderr))
                print('PASS. Rejected',bad,flush=True)
                return
            require(p.returncode==0,(p.stdout,p.stderr))
            return (folder/'bench.csv').read_bytes()

    a=probe('budget',k=1)
    require(a==probe('budget'),'first replay is not deterministic')
    print('PASS. Primary replay is byte-identical across worker counts.',flush=True)
    baseline=probe('review')
    require(baseline.strip().splitlines()[-1].startswith(b'T,25,'),'verification footer')
    print('PASS. Normal certificate accepted.',flush=True)
    probe('review','sidecar root mismatch',mutate=True)
    with (source/'finalists.csv').open(encoding='ascii') as f:
        rows=sorted(tuple(map(int,s.split(','))) for s in f)
    masks={m for m in range(1,36) if m&15 and m&0x1111}
    require(len(masks)==25,'bench masks')
    selected=next(z for z in rows if z[0] in masks)
    changed=[selected[:3]+(selected[3]+1,)+selected[4:] if z==selected else z for z in rows]
    probe('review','finalist mismatch',changed)
    groups=defaultdict(list)
    for z in rows:groups[z[4],z[10]].append(z)
    spare=None
    for z in rows:
        if z[0] not in masks:continue
        rivals=[k for k in groups[z[4],z[10]] if z!=k]
        if rivals and all(z[i]<=max(k[i] for k in rivals) for i in range(5,10)):
            spare=z;break
    if spare is None:
        # The first 25 masks need not contain a redundant co-winner. Move
        # a real maximizer to a ghost coordinate, retaining its cap exactly.
        incomplete=[(z[0],888,887,*z[3:]) if z==selected else z for z in rows]
    else:
        incomplete=[z for z in rows if z!=spare]
    probe('review','missing co-winner',incomplete)
    probe('review','spurious co-winner',rows+[(1,999,999,*selected[3:])])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',type=Path,default=Path('tmp/advance-budget'))
    p.add_argument('--source',type=Path)
    p.add_argument('--threads',type=int,default=2)
    a=p.parse_args()
    run_tests(a.base,a.source or a.base/'review',a.threads)
