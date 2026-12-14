"""Reproduce both short-list theorems. All checks run with -O as well."""
from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path
import gzip

from atlas import certify, check, decode, read
from hypergraph import verify
from onecell import TRIPLES, triples
from one_family import COUNTS, prove


def compare_dual(file):
    with gzip.open(COUNTS,'rb') as a, file.open('rb') as b:
        for k,line in enumerate(a):
            check(line==b.readline(),('dual discrepancy at line',k+1))
            tail=line.split(b',',1)[1]
        last=int(line.split(b',',1)[0])
        check(last==21282)
        for r in range(last+1,106280):
            check(b.readline()==str(r).encode('ascii')+b','+tail,('dual tail',r))
        check(not b.read())
    print('Agreement with forward, unpruned C++ count for every maximum 5..106279.')


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--physical',type=Path,help='stem used by project.cpp')
    p.add_argument('--roots',type=Path,help='text written by one.cpp')
    p.add_argument('--dual',type=Path,help='CSV written by dual.cpp')
    p.add_argument('--write',action='store_true',help='rebuild archived tables from both fresh inputs')
    a=p.parse_args()
    if a.write and not (a.physical and a.roots):
        p.error('--write requires --physical and --roots')
    table=decode(a.physical,a.write) if a.physical else read()
    one,two=certify(table)
    forced=verify(two,one)
    triples(one,a.roots,a.write)
    internal=[(i,j,t) for line in TRIPLES.read_bytes().splitlines()
              for i,j,a,b in [tuple(map(int,line.split()))]
              if {i,j}<=forced for t in forced if a<=t and (b<0 or t<=b)]
    check(len(internal)==len(set(internal))==458 and min(internal)==(5,21,22))
    print('One-cell triples among compulsory two-cell lengths:',len(internal))
    prove(one,a.write)
    if a.dual:
        compare_dual(a.dual)
    print('PASS')


if __name__=='__main__':
    main()
