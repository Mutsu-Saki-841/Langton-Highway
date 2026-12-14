"""Construct a finite seed with exactly n defects of length r, for all r>=5,n>=0.

The default returns proved minimum mass except on explicitly listed
progressions. There it returns a witness and both proven bounds.
Use --certificate to select the independent geometric construction.
"""
import sys,argparse,json
from functools import cache
from pathlib import Path
from ribbons import ROOT,base,read,locate as long_case
from finite import locate as grid_case
from three import check,replay,profile
from exact import solve,records

for sub in ('small','tiny','triples'):
    sys.path.insert(0,str(ROOT.parent/'prices'/sub))
from lookup import uniform as short_uniform
from tiny_lookup import witness as small
from short import solve as short_case
sys.path.insert(0,str(ROOT.parent/'spectrum'))
from query import best as entry_minimum
sys.path.insert(0,str(ROOT/'pairs'))
from pair_query import witness as pair_case
sys.path.insert(0,str(ROOT/'triple'))
import three_case,supplements

CUTS={4:137,5:79,6:58,7:47,8:40,9:36,10:32,11:14,12:7,13:0}


def budget(n):
    return min(m for m,c in CUTS.items()if c<=n)


@cache
def phase_of(points,e):
    return replay(points,e)[3]


@cache
def two():
    return frozenset(map(int,(ROOT/'two.txt').read_text(encoding='ascii').split()))


def uniform(n):
    """Sharp uniform mass or an interval with the only window still open."""
    if type(n)!=int or n<0:raise ValueError('need n>=0')
    if n<=210:
        row=short_uniform(n)
        q=row.pop('minimum')
        return dict(**row,lower=q,upper=q,unresolved_windows=[])
    low=2 if n in two()else 3
    todo=supplements.remaining(n)
    check(len(todo)<=1,'overlap of exceptional progressions')
    return dict(n=n,entry_minimum=entry_minimum(n)['minimum'],lower=low,
                upper=4 if todo else low,unresolved_windows=todo)


def finite_case(r,n):
    sites,e,k,i=grid_case(r,n)
    return dict(r=r,n=n,mass=len(sites),entry=e,phase=k,sites=list(sites),row=i,method='finite')


def geometric(r,n):
    if n<base(r):return finite_case(r,n)
    points,e,i,t=long_case(r,n)
    a=read()[i]
    return dict(r=r,n=n,mass=len(points),entry=e,phase=phase_of(a.sites,a.E),
                sites=list(points),method='strip',row=i,copies=t)


def diagonal(r,n):
    row=entry_minimum(n)
    points=tuple(row['sites'])
    k=phase_of(tuple(row.get('base',points)),row.get('base_entry',n))
    return dict(r=r,n=n,mass=len(points),phase=k,entry=n,sites=list(points),method='entry')


def construct(r,n,certificate=False):
    if type(n)!=int or n<0 or type(r)!=int or r<5:
        raise ValueError('need integers r >= 5, n >= 0')
    proved=True
    if n<=210:
        row=dict(small(r,n),method='small')
    elif certificate:
        row=geometric(r,n)
        proved=False
    elif r>=n-155:
        row=diagonal(r,n)
    elif r==5:
        sites,e=solve(n)
        phase=99 if len(sites)==3 else phase_of(sites,e)
        row=dict(r=r,n=n,mass=len(sites),sites=list(sites),entry=e,phase=phase,method='exact-five')
    elif r<=10:
        row=dict(short_case(r,n),method='short')
    elif three_case.uncertain(r,n):
        check(n>267793+5*r and r<=1412)
        row=supplements.witness(r,n)
        if row is None:
            row=geometric(r,n)
            proved=False
    else:
        row=pair_case(r,n)
        if row is not None:row['method']='pair-index'
        else:
            row=finite_case(r,n)if n<base(r)else three_case.witness(r,n)
            check(row is not None and row['mass']==3,('coverage mismatch',r,n))
    m=row['mass']
    check(len(row['sites'])==len(set(row['sites']))==m<=budget(n))
    row['minimum_proved']=proved
    if not certificate:
        row['lower_bound']=m if proved else 3
        row['upper_bound']=m
    return row


def simulate(row):
    # The longest possible queried window is unbounded. The finite-word
    # match histogram avoids materializing even one such window.
    e,r=row['entry'],row['r']
    w,_,_,k,_,first=replay(row['sites'],e)
    check(row['phase']==k)
    tab,lt=profile(w)
    v=tab[r]if r<=104 else e-sum(max(0,l-j+1-r)for j,l in lt)
    check(v==row['n'],(v,row))
    return dict(check='PASS',steps=e+104,visited_initial=sum(complex(*z)in first for z in row['sites']))

def main():
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('r',type=int,help='window length')
    a.add_argument('n',type=int,help='total number of bad starts')
    a.add_argument('--replay',action='store_true',help='literal verification, uses memory proportional to entry time')
    a.add_argument('--certificate',action='store_true',help='use the witnesses in the geometric bounds')
    a.add_argument('--uniform',action='store_true',help='also report bounds on the maximum of the minimum masses')
    v=a.parse_args()
    if v.r<5 or v.n<0:a.error('need r>=5 and n>=0')
    row=construct(v.r,v.n,v.certificate)
    print(json.dumps(row,ensure_ascii=False))
    if v.uniform:print(json.dumps(uniform(v.n)))
    if v.replay:print(json.dumps(simulate(row)))

if __name__=='__main__':main()
