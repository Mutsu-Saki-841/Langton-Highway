"""Replay and query stationary positive certificates in the larger range."""
from functools import lru_cache
from pathlib import Path
from collections import Counter
from tempfile import TemporaryDirectory
import argparse,gzip,subprocess

HERE=Path(__file__).resolve().parent
ARCHIVE=HERE/'positive.txt.gz'


def check(v,*why):
    if not v:raise ValueError(why)


def unpack(line):
    e,h,t,m,*xs=map(int,line.split())
    sites=tuple(zip(xs[0:2*m:2],xs[1:2*m:2]))
    k=xs[2*m]
    pairs=tuple(zip(xs[2*m+1::2],xs[2*m+2::2],strict=True))
    check(1<=m<=3 and len(set(sites))==m and e>0 and 0<=h<104 and len(pairs)==k and k>0)
    return e,h,t,sites,pairs


@lru_cache(maxsize=1)
def directory():
    data=gzip.decompress(ARCHIVE.read_bytes()).splitlines()
    hits=[{}for _ in range(202)]
    for i,line in enumerate(data):
        e,phase,longest,sites,pairs=unpack(line)
        for r,n in pairs:
            check(11<=r<=201 and n not in hits[r] and 0<n<=e,r,n)
            if r==201:check(n==e and longest<201,r,n)
            hits[r][n]=i
    check(len(data)==119778 and sum(map(len,hits))==284670)
    return data,hits


def locate(r,n):
    return directory()[1][min(r,201)].get(n)


def witness(r,n):
    i=locate(r,n)
    if i is None:return None
    e,p,_,sites,_=unpack(directory()[0][i])
    return dict(r=r,n=n,entry=e,phase=p,mass=len(sites),sites=list(sites),row=i,method='stationary')


def compare(exe,jobs):
    data,hits=directory()
    with TemporaryDirectory()as tmp:
        path=Path(tmp)/'sites.txt'
        out=Path(tmp)/'check.txt'
        with path.open('wb')as f:
            for v in data:f.write(v.split(b' ',3)[3]+b'\n')
        subprocess.run([str(Path(exe).resolve()),str(path),str(jobs),str(out)],check=True)
        check(out.read_bytes()==gzip.decompress(ARCHIVE.read_bytes()),'replay mismatch')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('executable')
    p.add_argument('--jobs',type=int,default=2)
    p.add_argument('--pack',help='create the archive from the indicated positive.cpp output before rechecking')
    args=p.parse_args()
    if args.pack:ARCHIVE.write_bytes(gzip.compress(Path(args.pack).read_bytes(),mtime=0))
    compare(args.executable,args.jobs)
