"""Check all ordinary-ray ledgers, preserve every possible large-width tie.

The C++ extractor may be split by mask residue. Supply every output file
as a positional argument in any order. Without --new, compare to the
release. The largest intermediate objects are the two candidate tables.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import gzip
import hashlib
import heapq
import itertools
from pathlib import Path

from remote import HERE,HOME,CEILING,check,menu

FIRST=663
ELITES=HERE/'remote-elites.csv.gz'
RAW_SHA='019bcb11580e6b624552a49640a7dc3ebae980ed186bbc4df180fc339c50b624'


def public_curve(c):
    a=tuple(sorted(t+1 for t,n in zip(c.terms[::2],c.terms[1::2]) if t>=FIRST
                   for _ in range(n)))
    return (c.f,c.m,c.x,c.y,c.base,c.p,*c.mobile,*a)


def lower(table):
    a=[[-10**9]*(CEILING+1) for _ in range(7)]
    expected=set()
    for c in table[20]:
        if not c.p:continue
        score=c.score(FIRST,c.end(None,FIRST))
        a[c.p][c.f]=max(a[c.p][c.f],score-c.p*FIRST)
        expected.add(public_curve(c))
    for row in a:
        for b in range(1,len(row)):row[b]=max(row[b],row[b-1])
    return a,expected


def ledger(file):
    with file.open(encoding='ascii',newline='') as f:
        for row in csv.reader(f): yield tuple(map(int,row))


def expected_fees(name):
    path=HOME/('budget/data/counts.csv.gz' if not name else 'extension/data/extra_counts.csv.gz')
    with gzip.open(path,'rt',encoding='ascii') as f:
        reader=csv.reader(f)
        if not name:next(reader)
        return Counter({int(b):int(n) for b,j,n,*_ in reader if int(n)})


def encode(t):
    return (','.join(map(str,t))+'\n').encode('ascii')


def collect(paths):
    lo,expected=zip(*[lower(menu.ceiling_group(s)) for s in (True,False)])
    digest=hashlib.sha256()
    totals=[0]*7
    fees=[Counter(),Counter()]
    saved=[]
    last=-1
    ordered=heapq.merge(*(ledger(path) for path in paths),key=lambda x:x[1])
    for m,rows in itertools.groupby(ordered,key=lambda x:x[1]):
        check(last<m,m,'out of order')
        last=m
        group=m//65536
        check(0<=group<=6,group)
        ext=int(group!=0)
        lanes=set()
        for t in sorted(rows):
            f,code,x,y,a,p,*terms=t
            check(m==code and 0<=f<=CEILING and x<0 and y<0 and
                  1<=p<=6 and len(terms)>=p and min(terms)>FIRST and
                  terms[:p]==sorted(terms[:p]) and terms[p:]==sorted(terms[p:]),t)
            lane=(x-y,x%2)
            check(lane not in lanes,'overlap',t)
            lanes.add(lane)
            digest.update(encode(t))
            totals[group]+=1
            fees[ext][f]+=1
            expected[ext].discard(t)
            if a>=lo[ext][p][f]:saved.append(t)
    check(totals==[1832942,85808,85808,91424,91424,2542,2542],totals)
    for i in range(2):
        gold=expected_fees(i)
        check(fees[i]==gold,'exact fee mismatch',i)
        check(not expected[i],len(expected[i]),'omitted menu entry',i)
    print('Checked all roots by exact fee and all mobile menu entries.',totals)
    print('SHA256',digest.hexdigest())
    print('Kept',len(saved),'including',sum(t[1]<65536 for t in saved),'square roots.')
    return digest.hexdigest(),sorted(saved)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',nargs='+',type=Path)
    p.add_argument('--new',type=Path,help='optional new gzip file')
    args=p.parse_args()
    digest,kept=collect(args.ledger)
    if args.new:
        with args.new.open('xb') as f, gzip.GzipFile(filename='',mode='wb',fileobj=f,mtime=0) as h:
            for t in kept:h.write(encode(t))
    else:
        check(digest==RAW_SHA,'wrong population hash')
        with gzip.open(ELITES,'rt',encoding='ascii') as f:
            check(kept==[tuple(map(int,t)) for t in csv.reader(f)],'wrong candidate list')
    print('PASS')


if __name__=='__main__':main()
