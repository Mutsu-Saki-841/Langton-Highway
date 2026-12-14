"""Finite positive certificates for intermediate exact targets, 211 and above.

For a fresh verification, extract the sites once, run grid.cpp on that file,
then use --compare on the same output stem. See README.md for commands.
"""
from pathlib import Path
import gzip,sys,zipfile,struct,argparse
from functools import cache
from ribbons import ROOT,HIGH,START,base,check

LOW=211
POINTS=ROOT/'points.txt.gz'
ADDRESS=ROOT/'pointers.zip'

def raw(stem):
    return Path(str(stem)+'.txt').read_bytes(),Path(str(stem)+'.bin').read_bytes()

def blocks(b):
    j=0
    for r in range(5,START+1):
        k=j+4*(base(r)-LOW)
        yield r,b[j:k]
        j=k
    check(j==len(b)==4*5882633)

def build(stem):
    text,pack=raw(stem)
    POINTS.write_bytes(gzip.compress(text,mtime=0))
    with zipfile.ZipFile(ADDRESS,'w')as f:
        for r,v in blocks(pack):
            m=zipfile.ZipInfo(str(r))
            f.writestr(m,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)

@cache
def lines():
    return gzip.decompress(POINTS.read_bytes()).splitlines()

def export(name):
    with Path(name).open('wb')as file:
        for row in lines():file.write(row.split(b' ',3)[3]+b'\n')
    print('Exported',len(lines()),'seeds')

def compare(stem):
    text,pack=raw(stem)
    check(text==gzip.decompress(POINTS.read_bytes()),'profile list mismatch')
    check(len(lines())==160055)
    with zipfile.ZipFile(ADDRESS)as f:
        check(f.namelist()==[str(i)for i in range(5,START+1)])
        for r,v in blocks(pack):
            check(f.read(str(r))==v,('pointer mismatch',r))
    print('PASS: 160055 physical seeds and 5882633 addresses')

@cache
def pointers(r):
    with zipfile.ZipFile(ADDRESS)as f:return f.read(str(r))

def locate(r,n):
    r=min(START,r)
    if not LOW<=n<base(r):raise ValueError('outside finite grid')
    i=struct.unpack_from('<I',pointers(r),4*(n-LOW))[0]
    e,k,m,q,*v=map(int,lines()[i].split())
    check(2*q==len(v))
    if r==START:check(m<START and e==n)
    return tuple(zip(v[::2],v[1::2])),e,k,i

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--extract',type=Path)
    g.add_argument('--compare',type=Path)
    g.add_argument('--write',type=Path)
    a=p.parse_args()
    if a.extract:export(a.extract)
    else:
        if a.write:build(a.write)
        compare(a.write or a.compare)
