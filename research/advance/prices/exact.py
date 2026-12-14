"""Minimum initially black cells for a prescribed TOTAL five-window count.

Coordinates are ordinary x,y. All output cells, including deliberate extra
sites, are eventually read. Python 3.10+. No third-party dependencies.
"""
from pathlib import Path
import csv,gzip,argparse
from functools import cache
from three import W,DATA,ROOT,seed,onset,replay,profile,long,check
from zero import ZERO

@cache
def records(r=5):
    ans={1:{},2:{}}
    with gzip.open(ROOT/'price-bins.txt.gz','rt',encoding='ascii')as f:
        next(f)
        for line in f:
            m,j,k,*x=map(int,line.split())
            if j==r:ans[m][k]=x
            elif j>r and m==2:break
    return ans

@cache
def rates():
    return {int(a['r']):{k:int(v)for k,v in a.items()}for a in
            csv.DictReader((ROOT/'coefficients.csv').read_text(encoding='ascii').splitlines())}

def score(name,b,r):
    if name not in DATA or b<DATA[name][0] or r<1:raise ValueError('outside this family')
    if r<=4:return 0
    if r>=104:return long(name,b,r)
    row=rates()[r]
    return b*row['slope']+row['intercept_'+name]

def least(b):
    if b<0:raise ValueError('price must be nonnegative')
    if b==199:return 0
    if b>7501:return 3
    a=records()
    return 1 if b in a[1]else 2 if b in a[2]else 3

def basic(b):
    m=least(b)
    if not m:return (),9977
    if m==3:
        if not b:return ZERO,451
        check(b>=225)
        return seed('A',b),onset('A',b)
    *_,e,x,y,u,v=records()[m][b]
    return (((x,y),)if m==1 else ((x,y),(u,v))),e

def extend(cells,e,m,b):
    """Add isolated six-legal single hits far along a verified standard tail."""
    q=m-len(cells)
    if q<0:raise ValueError('mass too small for this price')
    if not q:return cells,e
    if len(cells)==3 and b>=225:
        check(cells==seed('A',b))
        p,d,tau=-10+26j,1j,5
    else:
        w,p0,dirs,k,_,_=replay(cells,e)
        tau=(-k)%104
        p,d=p0[e+tau],dirs[e+tau]
    # The first nonstandard slot is e+100 periods out. Every old
    # pre-entry site is within e steps of the origin.
    k=e+100
    ans=list(cells)
    for j in range(q):
        a=-7-2*(k+16*j)
        c=2*(k+16*j)
        dx,dy=int(d.imag),-int(d.real)
        ans.append((int(p.real)+a*dx-c*dy,int(p.imag)+a*dy+c*dx))
    return tuple(ans),e+tau+104*(k+16*(q-1))+32*(q-1)+125

def solve(b,m=None):
    points,e=basic(b)
    if m is None:m=len(points)
    return extend(points,e,m,b)

def confirm(b,points,e):
    w,p,d,k,u,visited=replay(points,e)
    check(all(complex(x,y)in visited for x,y in points))
    check(sum(w[t:t+5]=='01010'for t in range(e))==b)
    return k

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('b',type=int)
    a.add_argument('--mass',type=int,help='a prescribed, possibly larger mass')
    a.add_argument('--family',choices=sorted(DATA))
    a.add_argument('--window',type=int,help='also return N_r (direct replay outside the four families)')
    a.add_argument('--replay',action='store_true',help='explicit simulation through E+104, takes O(E) memory')
    v=a.parse_args()
    if v.b<0 or v.window is not None and v.window<=0:a.error("invalid price or length")
    if v.family:
        if v.mass is not None or v.b<DATA[v.family][0]:a.error('family parameters')
        points,e=seed(v.family,v.b),onset(v.family,v.b)
    else:
        if v.mass is not None and v.mass<least(v.b):a.error('impossible mass, minimum '+str(least(v.b)))
        points,e=solve(v.b,v.mass)
    print('N5',v.b,'minimum mass',least(v.b),'displayed mass',len(points),'E',e)
    print('initial black sites',points)
    if v.window:
        r=v.window
        if v.family:out=score(v.family,v.b,r)
        elif len(points)==3 and v.b>=225:out=score('A',v.b,r)
        else:
            counts,large=profile(replay(points,e)[0])
            out=0 if r<=4 else counts[r]if r<=104 else e-sum(max(0,y-x+1-r)for x,y in large)
        print('N'+str(r),out)
    if v.replay:
        k=confirm(v.b,points,e)
        print('PASS: every cell visited, permanent tail, earliest onset, phase',k)

if __name__=='__main__':main()
