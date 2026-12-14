"""A second strict pruning rule for the diagonal 52*R-r bounded above.

Read every ordinary-ray ledger and compare its population hash with
harvest.py. Preserve all possible ties for either radius parity.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import heapq
from itertools import accumulate,groupby
from pathlib import Path

from harvest import RAW_SHA,public_curve,ledger,encode
from remote import HERE,CEILING,check,menu

CATALOG=HERE/'side-elites.csv.gz'


def intercepts(row,parity):
    _,_,x,y,a,p,*v=row
    rho=max(-x,-y)
    penalty=52*(rho+(rho-parity)%2)
    return tuple(accumulate([a]+[u-penalty for u in v[:p]]))


def all_leq(x,y):
    return all(a<=b for a,b in zip(x,y))


def archive(square,rim=False):
    """Keep undominated lists of intercepts per cost ceiling and slope."""
    groups=[[[[] for _ in range(CEILING+1)] for _ in range(7)] for _ in range(2)]
    for c in menu.ceiling_group(square)[20]:
        if not c.p or (rim and c.rho>146):continue
        row=public_curve(c)
        check(max(row[6+c.p:],default=0)<=2777,'long stationary loss')
        for parity in (0,1):groups[parity][c.p][c.f].append(intercepts(row,parity))
    for family in groups:
        for row in family:
            before=[]
            for b,added in enumerate(row):
                for v in added:
                    if any(all_leq(v,w) for w in before):continue
                    before=[w for w in before if not all_leq(w,v)]
                    before.append(v)
                row[b]=tuple(before)
    return groups


def collect(paths,rim=False):
    floors=[archive(True,rim),archive(False,rim)]
    digest=hashlib.sha256()
    kept=[]
    count=0
    first_shift=0
    last_shift=0
    radius=0
    last_fixed=0
    raw=heapq.merge(*(ledger(path) for path in paths),key=lambda t:t[1])
    for code,group in groupby(raw,key=lambda t:t[1]):
        tables=floors[int(code>=65536)]
        for t in sorted(group):
            digest.update(encode(t))
            count+=1
            f,_,x,y,a,p,*u=t
            rho=max(-x,-y)
            radius=max(radius,rho)
            first_shift=min(first_shift,52*rho-u[p-1])
            last_shift=max(last_shift,52*(rho+1)-u[0])
            if len(u)>p:last_fixed=max(last_fixed,u[-1])
            for parity in (0,1):
                v=intercepts(t,parity)
                if not any(all(i<j for i,j in zip(v,w)) for w in tables[parity][p][f]):
                    kept.append(t)
                    break
    check(digest.hexdigest()==RAW_SHA,'population mismatch')
    summary=count,radius,first_shift,last_shift,last_fixed,len(kept),sum(t[1]<65536 for t in kept)
    size=(2362,1323) if rim else (2163,1246)
    check(summary==(2192490,219,-890,6712,2777,*size),'ledger',summary)
    print('Count, radius, extreme shifts, fixed threshold, retained, square',summary)
    return sorted(kept)


def load(rim=False):
    with gzip.open(HERE/'rim-rays.csv.gz' if rim else CATALOG,'rt',encoding='ascii') as f:
        data=[tuple(map(int,t)) for t in csv.reader(f)]
    check(len(data)==(2362 if rim else 2163) and data==sorted(set(data)),'catalogue')
    return data


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ledger',nargs='+',type=Path)
    parser.add_argument('--new',type=Path,help='write to a new gzip file')
    parser.add_argument('--rim',action='store_true',help='use only reference roots of radius <=146')
    args=parser.parse_args()
    profiles=collect(args.ledger,args.rim)
    if args.new:
        with args.new.open('xb') as f, gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as h:
            for t in profiles:h.write(encode(t))
    else:check(profiles==load(args.rim),'profiles')
    print('PASS. Diagonal catalogue.')


if __name__=='__main__':main()
