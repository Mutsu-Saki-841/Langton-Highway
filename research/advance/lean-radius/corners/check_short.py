"""Compare the short optimizer with the original independent value menu.

Optionally replay representative actual placements using tools/placement.py.
The Lean exclusion does not use this script or the comparison menu.
"""
from __future__ import annotations

import argparse
import sys

import short
from short import require,HERE

sys.path.insert(0,str(HERE.parents[1]/'joint'))
import solve
sys.path.insert(0,str(HERE.parents[2]/'tools'))
import placement


def matches(row,m,x,y,cost):
    a,b=row['anchor']
    return (row['mask']==m and row['cost']==cost and
            a-x==b-y and (a-x)%2==0 and 0<=a-x<2*row.get('count',1))


def samples():
    regular=[(0,0),(8,1),(199,0),(0,200),(198,22),(199,22),(199,145),(199,146),
             (279,99),(280,135),(281,139),(285,141),(299,143),(309,145),(5348,150),
             (4489,153),(4489,154),(5387,152),(5387,153),
             (3823,1664),(3823,8885),(3823,15449),(8630,15448),(8631,1930),
             (8605,8885),(8716,8886),(8717,1664),(10**40+171,10**52+87)]
    for b,R in regular:
        for r in range(5,11):yield b,R,r
    for r,b0,b1,a0,a1,*_ in short.maxima():
        for b in {b0-1,b0,b1,b1+1}:
            for R in {a0-1,a0,a1,a1+1}:yield b,R,r
    # Low-cost witnesses, several filter breakpoints and ordinary ties.
    for i in range(400):
        yield ((11511*i+227)%(400 if i<150 else 9000),
               (1791*i+7)%(165 if i<275 else 11000),5+i%6)


def replay():
    probes=set()
    for r,b0,b1,a0,a1,v,n,m,x,y in short.maxima():
        for j in (0,n//2,n-1):
            probes.add((m,x-2*j,y-2*j,b0,r,v))
    for b,R,r in [(0,0,5),(0,0,10),(4489,154,5),(5387,153,6),(8716,8886,6),
                  (8717,1664,10),(10**40+171,10**52+87,6)]:
        state=short.query(b,R,r)
        for row in state['placements']:
            probes.add((int(row['mask'],16),*row['anchor'],row['cost'],r,state['value']))
    for m,x,y,b,r,v in sorted(probes):
        result=placement.query(m,x,y,lengths=[r])
        require((result['N5'],result['N'+str(r)])==(b,v),(m,x,y,b,r,v))
    print('Replayed',len(probes),'cost and score pairs.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--replay',action='store_true')
    args=p.parse_args()
    short.self_test()
    reference=solve.Joint()
    tests=sorted(set(samples()))
    seen=0
    for b,R,r in tests:
        result=short.query(b,R,r)
        ref=reference.query(b,R,r)
        require(ref['feasible'] and result['value']==ref['value'],(b,R,r,ref))
        for row in result['placements']:
            require(row['cost']<=b and all(max(abs(q) for q in row[key])<=R
                    for key in ('anchor','last_anchor') if key in row),(b,R,r,row))
        if r<6:continue
        require(any(matches(q,ref['mask'],ref['x'],ref['y'],ref['N5'])
                    for q in result['placements']),(b,R,r,result,ref))
        seen+=1
    print('Compared',len(tests),'values and',seen,'representative placements.')
    if args.replay:replay()
    print('PASS. Short cost queries.')


if __name__=='__main__':main()
