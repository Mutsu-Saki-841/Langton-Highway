"""Independent numerical check of all reported additional collisions.

No imports from either inverse solver. Expand each profile by integer forward
differences, compare the two values at every length through saturation of
both, then compare their constant limits. Inputs are the checked profiles,
positive-ray coefficients and collision tables, all distributed as text.
"""
from __future__ import annotations
import argparse
from array import array
from collections import defaultdict
import csv
import gzip
from itertools import chain,combinations,repeat
from pathlib import Path

HERE=Path(__file__).resolve().parent


def check(test,label):
    if not test:raise ValueError(label)


def records(path):
    op=gzip.open if path.suffix=='.gz' else open
    with op(path,'rt',encoding='ascii',newline='') as f:
        yield from csv.DictReader(f)


def identity(row,suffix=''):
    return tuple(int(row[k+suffix]) for k in ('mask','x','y'))


def interval(row):
    return int(row['first_r']),int(row['last_r_inclusive']) if row['last_r_inclusive'] else None


def expand(e,small,lens):
    # At length r the forward difference is the number of legal intervals
    # whose length is at least r, so the difference first falls at L+1.
    a=array('I',small)
    L=sorted(lens)
    d=len(L)
    r=104
    for t in L:
        stop=t+1
        check(stop>=r and d>0,'forward difference')
        start=a[-1]+d
        a.extend(range(start,start+d*(stop-r),d))
        r=stop
        d-=1
    check(len(a)==r-5 and d==0 and a[-1]==e,'eventual value')
    return a


def vector(row):
    return expand(int(row['E']),[int(row[f'N{r}']) for r in range(6,105)],
                  map(int,row['matches_104_plus'].split()))


def ties(x,y):
    k=max(len(x),len(y))
    a=chain(x,repeat(x[-1],k-len(x)))
    b=chain(y,repeat(y[-1],k-len(y)))
    equal=False
    found=[]
    for r,(u,v) in enumerate(zip(a,b,strict=True),6):
        if u==v:
            if not equal:first=r
            equal=True
        elif equal:
            found.append((first,r-1))
            equal=False
    if equal:found.append((first,None))
    return found,k


def check_equal(data):
    cases={identity(z):vector(z) for z in records(data/'equal-profiles.csv.gz')}
    claims=defaultdict(list)
    for z in records(data/'equal-lengths.csv'):claims[int(z['pair'])].append(interval(z))
    total=0
    pairs=list(records(data/'equal-onsets.csv'))
    for i,z in enumerate(pairs):
        x,y=cases[identity(z,'_a')],cases[identity(z,'_b')]
        check(x[-1]==y[-1]==int(z['E']),'equal onset')
        out,n=ties(x,y)
        check(out==claims.pop(i),('onset match intervals',i))
        total+=n
    check(not claims,'extra equal length claim')
    print('PASS. Equal-onset pairs:',len(pairs),'pointwise comparisons:',total)


def check_finite(data):
    claims=defaultdict(list)
    for z in records(data/'finite-pairs.csv'):
        group=int(z['N5']),identity(z,'_a'),identity(z,'_b')
        claims[group].append(interval(z))
    fixed=defaultdict(list)
    for z in records(data/'finite-profiles.csv.gz'):fixed[int(z['N5'])].append(z)
    long=[z for z in records(data/'inverse-bases.csv') if z['k']=='10']
    gains={int(z['r']):int(z['dG']) for z in records(HERE.parent/'strips'/'budget-coefficients.csv')}
    check(len(long)==10 and set(gains)==set(range(6,105)),'long roots')
    pairs=total=0
    for b,group in sorted(fixed.items()):
        candidates={identity(z):vector(z) for z in group}
        for z in long:
            n,r=divmod(b-int(z['N5']),63)
            if n<0 or r:continue
            m,x,y=identity(z)
            e=int(z['E'])+6912*n
            vals=[int(z[f'N{r}'])+n*gains[r] for r in range(6,105)]
            lengths=[1040*n+int(a) for a in z['moving_lengths'].split()]
            lengths.extend(map(int,z['fixed_lengths'].split()))
            candidates[m,x-20*n,y-20*n]=expand(e,vals,lengths)
        for i,j in combinations(sorted(candidates),2):
            out,n=ties(candidates[i],candidates[j])
            check(out==claims.pop((b,i,j),[]),('finite match intervals',b,i,j))
            pairs+=1
            total+=n
    check(not claims,'extra finite length claim')
    print('PASS. Finite-fibre lower pairs:',pairs,'pointwise comparisons:',total)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data',type=Path,default=HERE/'data')
    args=p.parse_args()
    check_equal(args.data)
    check_finite(args.data)
