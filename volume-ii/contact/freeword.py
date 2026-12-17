"""Exact rational upper test for the Laplace integral of simple bridges."""
from pathlib import Path
from math import factorial,lcm,prod
from fractions import Fraction as F
import argparse, gzip, hashlib
from law import need
ROOT=Path(__file__).resolve().parent

def read(path):
    groups=[];tab=[];n=0
    raw=path.read_bytes()
    if path.suffix=='.gz':raw=gzip.decompress(raw)
    raw=raw.replace(b'\r\n',b'\n')
    print('normalized sha256',hashlib.sha256(raw).hexdigest())
    for line in raw.decode('ascii').splitlines():
        tag,*s=line.split()
        if tag=='T':
            i,r,*key=map(int,s)
            need(i==len(groups) and 1<=r and sorted(key)==key)
            m=len(key)
            need(all(0<abs(l)<=m and (l>0 or l%2) for l in key))
            groups.append((key,r))
        elif tag=='W':
            i,j,val=map(int,s)
            need(0<val<=groups[i][1]*groups[j][1])
            tab.append((i,j,val))
        else:
            need(tag=='end' and n==0)
            m,n,num=map(int,s)
    need(n==factorial(m+1)==sum(q for v,q in groups))
    need(num==sum(z for i,j,z in tab) and all(len(v)==m for v,q in groups))
    need(len({tuple(v) for v,q in groups})==len(groups))
    need(len({(i,j) for i,j,z in tab})==len(tab))
    return m,groups,tab

def block(data,d):
    m,groups,tab=data
    # At d=p/q, multiply each gap rate by R=2*q.
    need(0<=d<F(13,2))
    p=d.numerator;q=d.denominator
    g=[prod(13*q*abs(z)-2*p*(z%2)*(1 if z>0 else -1) for z in row)
       for row,n in groups]
    K=lcm(*g)
    coef=[K//v for v in g]
    # Without self-avoidance the integral separates over individual legs.
    full=sum(c*n for c,(v,n) in zip(coef,groups))
    need(F(full*(2*q)**m,K)==(1/(F(13,2)-d)+1/(F(13,2)+d))**m)
    total=0
    for i,j,n in tab:total+=n*coef[i]*coef[j]
    return F(total*(35*q*q)**m,K*K)

def locate(path):
    data=read(path)
    m,groups,tab=data
    print('legs',2*m,'order pairs',sum(z for i,j,z in tab),'of',factorial(m+1)**2,'weight terms',len(tab))
    scale=10**6;low=0;high=4*scale
    need(block(data,F(low))<1<block(data,F(4)))
    while high-low>1:
        mid=(low+high)//2
        if block(data,F(mid,scale))<1:low=mid
        else:high=mid
    x=block(data,F(low,scale));y=block(data,F(high,scale))
    need(x<1<=y)
    print('root times 10^6 bracket',low,high,'Q(left)*10^12 rounded up',-((-x*10**12)//1))
    return low

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tables',nargs='*',type=Path)
    a=parser.parse_args()
    for p in a.tables or [ROOT/'pieces.txt.gz']:locate(p)
    print('OK')
