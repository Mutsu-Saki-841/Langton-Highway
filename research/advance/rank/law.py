"""Sharp defect minima and delay thresholds for arbitrary finite black seeds.

    python law.py 9 16 4 --periods 3
    python law.py 5 4 0 --periods 10000000000000000
    python law.py 21 100 150 --order 5

The first three arguments are window length, mass limit and defect budget.
Only Python 3.10+ and the standard library are required. See RANK.md.
"""
from __future__ import annotations
import argparse
from collections import Counter
from functools import cache
from itertools import combinations_with_replacement
from pathlib import Path
import json
import sys
import gzip

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'normal'))
sys.path.insert(0,str(HERE/'audit'))
import gaps
import seams

@cache
def changes(m):
    rows=[]
    for line in (HERE/'data'/f'm{m}.txt').read_text('ascii').splitlines():
        if line.startswith('CLOSED'):
            break
        t,k,b,e,*sites=line.split()
        assert int(t)==m
        rows.append((int(k),int(b),tuple(tuple(map(int,s.split(','))) for s in sites)))
    assert rows and rows[0][0]==5
    return rows

@cache
def blank():
    return gaps.lift([],[],*gaps.trace([],limit=11000))

@cache
def base(m,k):
    """Minimum N_k and a witness seed. Mass is an upper bound."""
    if m<0 or k<1:
        raise ValueError('require m>=0, k>=1')
    if k<=4:
        return 0,()
    if not m:
        return blank().count(k),()
    if m>=11:
        return 0,tuple(sorted(gaps.highway(4,0)[2]))
    for r,b,sites in reversed(changes(m)):
        if r<=k:
            return b,sites
    raise AssertionError()

def cost(k,t):
    if k<1 or t<1:
        raise ValueError('positive window length and new mass required')
    if k<=6:
        return 0
    if k==7:
        return 4 if t==1 else 2 if t<8 else 1 if t==8 else 0
    if k==8:
        return 8 if t==1 else 4 if t<8 else 2 if t<10 else 1 if t==10 else 0
    if t>=11:
        return k-8
    if t==10:
        return k-7
    if t==1:
        return 3*k-16 if k<=12 else min(2*k-4,k+35)
    if k==9 and t==9:
        return 5
    return k-3 if k<=12 else 11 if k==13 else k-1

@cache
def remainders(k):
    end=9 if k==7 else 11
    inner=[i for i in range(3,end) if cost(k,i)<cost(k,i-1)]
    assert all(cost(k,1)-cost(k,2)>=cost(k,i-1)-cost(k,i)
               for i in range(3,end+1))
    assert all((end-2)*cost(k,i)>=(end-i)*cost(k,2)+(i-2)*cost(k,end)
               for i in range(2,end+1))
    return [(p,sum(p),sum(cost(k,t) for t in p))
            for a in range(end-2)
            for p in combinations_with_replacement(inner,a)]

@cache
def hops(k,m,j):
    """Minimum cost of j remote departures using at most m added sites."""
    if j<0 or m<j:
        return None
    if not j:
        return 0,()
    if k<=6:
        return 0,((1,j),)
    if m<2*j:
        return ((2*j-m)*cost(k,1)+(m-j)*cost(k,2),((1,2*j-m),(2,m-j)))
    end=9 if k==7 else 11
    if m>=j*end:
        return j*cost(k,end),((end,j),)
    winner=None
    for inside,s,c in remainders(k):
        i=j-len(inside)
        if i<0 or m-s<2*i:
            continue
        q=min(i,(m-s-2*i)//(end-2))
        val=c+cost(k,end)*q+cost(k,2)*(i-q)
        if winner is None or val<winner[0]:
            winner=val,((2,i-q),(end,q),*Counter(inside).items())
    assert winner is not None
    return winner

@cache
def plan(k,m,j):
    """Minimum budget for order j and a compressed optimizing allocation."""
    if k<1 or m<0 or j<0:
        raise ValueError('require k>=1, m,j>=0')
    if j>m:
        return None
    winner=None
    for i in range(min(11,m-j)+1):
        a=base(i,k)[0]
        b,steps=hops(k,m-i,j)
        if winner is None or a+b<winner[0]:
            winner=a+b,i,tuple((t,n) for t,n in steps if n)
    return winner

def price(k,m,j):
    z=plan(k,m,j)
    return None if z is None else z[0]

def order(k,m,B):
    """Greatest nonempty derivative order in the eventual-standard subspace."""
    if price(k,m,0)>B:
        return -1
    lo,hi=0,m+1
    while hi>lo+1:
        r=(lo+hi)//2
        if price(k,m,r)<=B:
            lo=r
        else:
            hi=r
    return lo

@cache
def bridge(t,k):
    for a,p,s,q in sorted(seams.BRIDGES):
        if a>t:
            continue
        e=seams.right_start(p,s,q)
        v=k+e-p-1 if k>=e-p+39 else seams.charge(k,p,s,q)
        if v!=cost(k,t):
            continue
        prior=seams.W*32
        before=seams.replay(prior,seams.START)[0]
        after=seams.replay(prior+seams.W[:p]+s+seams.W[q:]+seams.W*6,seams.START)[0]
        extra=tuple(sorted((int(z.real),int(z.imag)) for z in after-before))
        assert len(extra)==a
        return p,s,q,e,extra
    raise AssertionError('missing bridge')

def rotate(x,y,h):
    for _ in range(h):
        x,y=y,-x
    return x,y

def family(k,m,n=0):
    """Witness for the first threshold with arbitrary nonnegative delay n."""
    if n<0 or m<1:
        raise ValueError('positive mass and nonnegative delay required')
    d,i,((t,j),)=plan(k,m,1)
    assert j==1
    b,seed=base(i,k)
    w,p=gaps.trace(seed,limit=20000)
    front=w+gaps.phase(p,(-p)%104)
    path=list(gaps.actual(front))
    (x,y),h,_=path[-1]
    a,s,q,e,extra=bridge(t,k)
    # Leave the pre-tail history strictly below -116 in the new frame.
    def height(z):
        u,v=rotate(z[0]-x,z[1]-y,(-h)%4)
        return v-u
    margin=max(height(z) for z,_,_ in path)
    start=max(32,(k+103)//104,(margin+120)//4)
    dx,dy=rotate(-2,2,h)
    x+=dx*(n+start)
    y+=dy*(n+start)
    added=sorted((x+u,y+v) for u,v in (rotate(X,Y,h) for X,Y in extra))
    assert not set(added)&set(seed)
    assert len(added)+len(seed)<=m and b+cost(k,len(added))==d
    return dict(base_seed=seed,added=added,seed=sorted([*seed,*added]),
                mass=len(added)+len(seed),shift_per_period=[dx,dy],
                period_index=n,first_difference=len(front)+104*(n+start)+a,
                entry=len(front)+104*(n+start)+e,entry_increment=104,
                N_k=d,base_count=b,increase=d-b,
                departure_phase=a,bridge=s,return_phase=q,
                entry_phase=(q+e-a-len(s))%104)

def finite_counts(k,m,B):
    """Read a subcritical census, with the number of distinct streams."""
    if not m:
        return (1,9977) if B>=base(0,k)[0] else (0,None)
    if k not in range(5,9) or B>=price(k,m,1):
        return None
    path=HERE/'data'/f'f{k}.txt.gz'
    if not path.is_file():
        return None
    n,e=0,None
    with gzip.open(path,'rt',encoding='ascii') as f:
        for row in f:
            if row.startswith('CLOSED'):
                break
            a,b,c,d=map(int,row.split()[:4])
            if a<=m and b<=B:
                n+=c
                e=max(d,e or 0)
    return n,e

def answer(k,m,B,j=1,n=None):
    if B<0:
        raise ValueError('nonnegative budget required')
    b,sites=base(m,k)
    d=price(k,m,1)
    H=order(k,m,B)
    out=dict(window=k,mass_limit=m,budget=B,minimum=b,minimizing_seed=sites,
             feasible=B>=b,first_unbounded_budget=d,
             entry_unbounded=bool(H>=1),highest_nonempty_order=H,
             derivative_space='eventually standard' if k<9 else 'all admitted streams',
             order_requested=j,minimum_for_order=price(k,m,j))
    if H<1:
        small=finite_counts(k,m,B)
        if small is not None:
            out['distinct_streams'],out['max_entry']=small
        elif H<0:
            out['distinct_streams']=0
        elif B==0 and k>=9:
            out['max_entry']=0 if k>=13 else 12*m-(97 if m%2 else 106)
    if n is not None and H>=1:
        out['family']=family(k,m,n)
    return out

def main():
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    if hasattr(sys,'set_int_max_str_digits'):
        sys.set_int_max_str_digits(0)
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('k',type=int)
    cli.add_argument('m',type=int)
    cli.add_argument('B',type=int)
    cli.add_argument('--order',type=int,default=1)
    cli.add_argument('--periods',type=int)
    u=cli.parse_args()
    print(json.dumps(answer(u.k,u.m,u.B,u.order,u.periods),indent=2))

if __name__=='__main__':
    main()

