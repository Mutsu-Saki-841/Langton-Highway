"""Counts of different attainable totals with one or two black sites at large widths.

Use pair_query.py for a particular target, and last.py for eventual agreement
at a fixed target. This file counts ALL targets that work, once per target.
"""
from pathlib import Path
from functools import lru_cache
from fractions import Fraction
import gzip,json,argparse,sys

HERE=Path(__file__).resolve().parent
TABLE=HERE/'scale.txt.gz'
BASE=312000
PERIOD=6240
START=(0,96247,217974)
SLICES=(0,106258,250574)
GAP=142320

@lru_cache(maxsize=1)
def tables():
    with gzip.open(TABLE,'rb')as f:
        return tuple(tuple(map(int,b.split()))for b in f)

def forecast(r,m):
    """Extension of the affine formula. Public functions check the domain."""
    q,j=divmod(r-BASE,PERIOD)
    t=tables()[j]
    ix=1+12*(m-1)
    return tuple(t[k]+q*t[k+1]for k in range(ix,ix+12,2))

def count(r,m=2):
    if type(m)!=int or m not in (1,2):raise ValueError('expected budget 1 or 2')
    if type(r)!=int or r<START[m]:raise ValueError(f'formula requires r>={START[m]}')
    return sum(forecast(r,m))

def blocks(r,m=2):
    """Results for j*r < n <= (j+1)*r, j from 0 to 5."""
    if type(m)!=int or m not in (1,2):raise ValueError('expected budget 1 or 2')
    if type(r)!=int or r<SLICES[m]:raise ValueError(f'block formulas require r>={SLICES[m]}')
    return forecast(r,m)

def gap(r):
    """Smallest n>=955 not attainable at this width with two sites."""
    if type(r)!=int or r<GAP:raise ValueError(f'formula requires r>={GAP}')
    return 2*r+tables()[r%PERIOD][-1]

def slope(s,m=2):
    """Leading coefficient in the class of r modulo 208."""
    if type(s)!=int or type(m)!=int or m not in (1,2):raise ValueError('bad class or budget')
    ix=2+12*(m-1)
    return Fraction(sum(tables()[s%208][ix:ix+12:2]),PERIOD)

def report(r):
    if type(r)!=int or r<START[1]:raise ValueError(f'expected an integer width >= {START[1]}')
    a=dict(r=r)
    for m in (1,2):
        if r>=START[m]:
            t=dict(totals=count(r,m),change_to_next=count(r+1,m)-count(r,m),
                   asymptotic_slope_in_class=str(slope(r,m)))
            if r>=SLICES[m]:t['blocks']=blocks(r,m)
            a['at_most_'+str(m)]=t
    if r>=GAP:a['first_missed_from_955']=gap(r)
    return a

if __name__=='__main__':
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('width',type=int)
    arg=parser.parse_args()
    if arg.width<START[1]:parser.error(f'width must be at least {START[1]}')
    print(json.dumps(report(arg.width),separators=(',',':')))

