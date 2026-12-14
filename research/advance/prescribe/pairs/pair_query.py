"""All placements of at most two black sites, inverted for exact targets.

witness(r,n) returns a minimum-mass witness or None for r>=11.
The allowed window length and target can be arbitrarily large integers.
For lengths 5..10 the lighter short-window solver is in ../../prices/triples.
"""
from bisect import bisect_right
from functools import lru_cache
from itertools import product
from math import gcd
from pathlib import Path
import json,lzma,struct,sys

HERE=Path(__file__).resolve().parent
SPAN=267794
BLANK=(5190,5793,6392,6862,7261,7582,7845,8076,8280,8461,8634,8775,8905,9020,
       9131,9235,9323,9410,9486,9540,9584,9628,9671,9713,9749,9781,9811,9838,
       9858,9877,9893,9904,9912,9920,9927,9934,9939,9943,9946,9949,9952,9954,
       9956,9958,9960,9961,9962,9963,9964,9965,9966,9967,9968,9969,9970,9971,
       9972,9973,9974,9975,9976,9977)
DIRECTIONS={1:(2,2),-1:(-2,-2),2:(2,-2),-2:(-2,2)}
ENTRY=struct.Struct('<IIi')
SEG=struct.Struct('<iIII')
ROW=struct.Struct('<11I')
UINT=struct.Struct('<I')


def ceildiv(a,b):return -((-a)//b)


def require(a,msg='invalid pair index'):
    if not a:raise RuntimeError(msg)


@lru_cache(maxsize=3)
def blob(name):
    return lzma.decompress((HERE/(name+'.xz')).read_bytes())


@lru_cache(maxsize=5)
def early(r):
    with (HERE/'early.xzpack').open('rb')as f:
        sizes=struct.unpack('<94I',f.read(376))
        f.seek(376+sum(sizes[:r-11]))
        b=lzma.decompress(f.read(sizes[r-11]))
    require(len(b)==SPAN*4)
    return b


@lru_cache(maxsize=1)
def blocks():
    out={}
    p=0
    b=blob('segments')
    for m in (1,2):
        for h in range(9):
            count=UINT.unpack_from(b,p)[0];p+=4
            out[m,h]=(p,count)
            p+=count*SEG.size
    require(p==len(b))
    return out


def point(i):
    a,b,c=ENTRY.unpack_from(blob('points'),ENTRY.size*(i-1))
    def read(u):return ((u&65535)-8192,(u>>16)-8192)
    return [read(a)]+([read(b)]if b else []),c>>7,c&127


def root(r,n,m):
    # The constant segments have no upper endpoint. All other ends are <=9848.
    if n>=SPAN:return 0
    data,keys=blob('segments'),blocks()
    t=min(r,1000000)
    for h in range(9):
        b=n-h*t
        if b < -160:break
        pos,size=keys[m,h]
        lo,hi=0,size
        while lo<hi:
            k=(lo+hi)//2
            a,j,_,_=SEG.unpack_from(data,pos+k*SEG.size)
            if (a,j)<=(b,t):lo=k+1
            else:hi=k
        if lo:
            a,j,k,i=SEG.unpack_from(data,pos+(lo-1)*SEG.size)
            if a==b and j<=t<=k:return i
    return 0


def linear(a,b,t,x,y,s):
    """Solve a*i+b*j=t with box bounds x,y and bounds s on i+j."""
    if t<0:return None
    if not a and not b:
        if t:return None
        k=max(s[0],x[0]+y[0])
        if k>min(s[1],x[1]+y[1]):return None
        i=max(x[0],k-y[1])
        return i,k-i
    g=gcd(a,b)
    if t%g:return None
    a,b,t=a//g,b//g,t//g
    if b:
        i=(t*pow(a,-1,b))%b if b>1 else 0
        j=(t-a*i)//b
    else:i,j=t,0
    # i+b*z,j-a*z is the complete family of integral solutions.
    lo=hi=None
    for base,rate,(l,h)in ((i,b,x),(j,-a,y),(i+j,b-a,s)):
        if rate<0:base,rate,l,h=-base,-rate,-h,-l
        if rate:
            u,v=ceildiv(l-base,rate),(h-base)//rate
            lo=u if lo is None else max(u,lo)
            hi=v if hi is None else min(v,hi)
        elif not l<=base<=h:return None
    return None if lo>hi else (i+b*lo,j-a*lo)


def pieces(u,K):
    """Affine pieces of sum(min(104*t,c) for c in u) on 0..K."""
    edges=sorted({0,K+1,*(ceildiv(c,104) for c in u)})
    for l,h in zip(edges,edges[1:]):
        if l> K:break
        fixed=[c for c in u if c<=104*l]
        yield (l,min(K,h-1)),sum(fixed),104*(len(u)-len(fixed))


def increments(active,t):
    """active=(caps depending only on i, on j, and on i+j)."""
    if t<0:return None
    if not t:return (0,0)
    a,b,c=active
    total=sum(a)+sum(b)+sum(c)
    if t>total:return None
    K=ceildiv(max(a+b+c),104)
    if not b and not c:
        if t==total:return K,0
        left=len(a)
        for w in sorted(a):
            if t<left*w:
                q,z=divmod(t,104*left)
                return None if z else (q,0)
            t-=w;left-=1
        raise RuntimeError('one-variable inversion')
    for (x,f,A),(y,g,B),(s,h,C) in product(pieces(a,K),pieces(b,K),pieces(c,2*K)):
        if x[1]+y[1]<s[0] or x[0]+y[0]>s[1]:continue
        ans=linear(A+C,B+C,t-f-g-h,x,y,s)
        if ans is not None:return ans
    return None


@lru_cache(maxsize=2)
def motions(m):
    b=blob('rays')
    k=UINT.unpack_from(b,0)[0]
    p=4
    if m==2:
        p+=ROW.size*k
        k=UINT.unpack_from(b,p)[0];p+=4
        require(p+k*ROW.size==len(b))
    out=[]
    raw=blob('points')
    for i,a,c,*v in ROW.iter_unpack(b[p:p+ROW.size*k]):
        e=ENTRY.unpack_from(raw,ENTRY.size*(i-1))[2]>>7
        fixed=tuple(t+1 for t in v if 0<t<65536)
        moving=tuple((t>>16,(t&65535)+1) for t in v if t>=65536)
        out.append((i,e,a,c,fixed,moving,min(x for _,x in moving)))
    return tuple(out)


def lift(m,r,n):
    if r<=789:return None
    for i,e,a,b,z,w,leave in motions(m):
        if r<=leave or n>e+len(w)*(r-leave):continue
        base=e-sum(l-r for l in z if l>r)
        if not b and len(w)==1:
            d=n-base
            if d<=0 or d>r-leave:continue
            if d==r-leave:u=ceildiv(d,104)
            elif d%104:continue
            else:u=d//104
            return i,a,0,u,0,104*u
        fixed_loss=sum(l-r for _,l in w if l>r)
        d=n-base+fixed_loss
        if d<=0:continue
        active=([],[],[])
        for j,l in w:
            if l<r:active[j-1].append(r-l)
        z= increments(active,d)
        if z is None:continue
        u,v=z
        ext=sum(104*((u if j&1 else 0)+(v if j&2 else 0))for j,l in w)
        return i,a,b,u,v,ext
    return None


def best(r,n):
    if n==BLANK[min(r,72)-11]:return 0,0,0,0,0,0
    if r<105:
        if n>=SPAN:return None
        i=UINT.unpack_from(early(r),4*n)[0]
        return (i,0,0,0,0,0)if i else None
    if n>max(267793,250574+3*r,62481+5*r):return None
    for m in (1,2):
        i=root(r,n,m)
        if i:return i,0,0,0,0,0
        z=lift(m,r,n)
        if z is not None:return z
    return None


def witness(r,n):
    if type(r)!=int or r<11 or type(n)!=int or n<0:raise ValueError('r>=11, n>=0')
    z=best(r,n)
    if z is None:return None
    i,a,b,u,v,ext=z
    if not i:return dict(r=r,n=n,mass=0,entry=9977,phase=0,sites=[])
    cells,e,k=point(i)
    for code,t in ((a,u),(b,v)):
        if not t:continue
        x,y=DIRECTIONS[(code>>2)-2]
        for j,(p,q) in enumerate(cells):
            if code & (1<<j):cells[j]=(p+t*x,q+t*y)
    return dict(r=r,n=n,mass=len(cells),entry=e+ext,phase=k,sites=cells)


if __name__=='__main__':
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    if len(sys.argv)!=3:raise SystemExit('usage: python -B pair_query.py R N')
    print(json.dumps(witness(*map(int,sys.argv[1:]))))
