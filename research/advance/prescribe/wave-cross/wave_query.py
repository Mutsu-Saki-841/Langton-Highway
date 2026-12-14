"""Exact queries on the archived bank of three-site travelling waves, r >= 201.

No experiment files, compiled binary or third-party Python packages are needed.
The answer None means no witness *in the selected bank*.
"""
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple
import gzip

HERE=Path(__file__).resolve().parent
ROOTS=HERE/'roots.txt.gz'
MATCHES=HERE/'matches.txt.gz'
CAPS=HERE/'caps.txt.gz'
DIRECTION=((-1,-1),(-1,1),(1,1),(1,-1))


def require(test,why):
    if not test:
        raise ValueError(why)


def _length(r):
    require(type(r) is int and r>=201,'need an integer r >= 201')


def _target(n):
    require(type(n) is int and n>=0,'need an integer n >= 0')


def _lines(path):
    with gzip.open(path,'rb') as f:
        for t in f:
            yield tuple(map(int,t.split()))


def expand(row,q):
    """Expand one standard certificate, leaving its angle and cut unchanged."""
    _target(q)
    E,angle,c,m=row[6:10]
    h,k=DIRECTION[angle]
    out=[]
    for x,y in zip(row[0:6:2],row[1:6:2],strict=True):
        if h*x+k*y>=c+24:
            x+=12*h*q
            y+=12*k*q
        out.extend((x,y))
    out.extend((E+q*(1780+624*(m-1)),angle,c,m))
    shift=0
    for i in range(10,len(row),3):
        s,t,P=row[i:i+3]
        out.append(s+shift)
        shift+=P*q
        out.extend((t+shift,P))
    return tuple(out)


class Root(NamedTuple):
    row: tuple[int,...]
    phase: int
    X: tuple[int,...]       # moving match lengths PLUS ONE, descending
    fixed: tuple[int,...]   # all remaining lengths >=201, unshifted

    @property
    def step(self):
        return 1780+624*len(self.X)

    def cost(self,r,q=0):
        _length(r)
        _target(q)
        return (self.row[6]+q*self.step
                -sum(max(0,b+624*q-r) for b in self.X)
                -sum(max(0,l+1-r) for l in self.fixed))

    def invert(self,r,n):
        """At most one q can work, since the minimum stride is 1780."""
        a=self.row[6]
        for l in self.fixed:
            if l>=r:
                a-=l+1-r
        x=self.X
        # A set of j active matches is a prefix in descending order.
        if r<=x[-1]:
            q,t=divmod(n-a+sum(x)-len(x)*r,1780)
            return q if q>=0 and not t else None
        step=self.step
        for j in range(len(x)+1):
            q,t=divmod(n-a,step)
            if (q>=0 and not t and (j==0 or x[j-1]+624*q>=r) and
                    (j==len(x) or x[j]+624*q<=r)):
                return q
            if j<len(x):
                a+=r-x[j]
                step-=624
        return None


@lru_cache(maxsize=2)
def bank(original=False):
    roots=[]
    for row,meta in zip(_lines(ROOTS),_lines(MATCHES),strict=True):
        phase,c,q,num,*fixed=meta
        require(len(row)==10+3*row[9] and len(fixed)==num,'archived row shape')
        require(0<=phase<104 and all(l>=201 for l in fixed),'archived labels')
        if original:
            row=expand(row,q)
            row=row[:8]+(c,)+row[9:]
        x=tuple(sorted((t-s+1 for s,t,p in zip(row[10::3],row[11::3],row[12::3],strict=True)
                        if p==624),reverse=True))
        require(len(x)==row[9]-1 and min(x)>1412,'unexpected crossing set')
        roots.append(Root(row,phase,x,tuple(fixed)))
    require(len(roots)==42376,'wrong bank size')
    return tuple(roots)


@lru_cache(maxsize=1)
def _thresholds():
    t=tuple(_lines(CAPS))
    require(len(t)==32254-200 and all(i==a[0] for i,a in enumerate(t,201)),'threshold index')
    return t


def conditions(r,original=False):
    """Finite-residue cutoff and the tuple of absent residue classes modulo 1780."""
    _length(r)
    t=_thresholds()
    row=t[min(len(t)-1,r-201)]
    return row[2 if original else 1],row[3:]


def threshold(r,original=False):
    """Smallest T with all n>=T attainable, or None for an infinite gap class."""
    t,gaps=conditions(r,original)
    return None if gaps else t


def arithmetic(r,original=False):
    """Recompute a fixed-length threshold without reading the threshold table.

    The finite part is a union of bounded progressions. For each of the
    1780 terminal classes, start immediately below its least terminal point
    and descend until the first miss. Large r use the proved finite cutoff.
    """
    _length(r)
    roots=bank(original)
    if r>=99278:
        hit=bytearray(290426)
        for p in roots:
            e=p.row[6]
            if e<len(hit):
                num=(len(hit)-1-e)//p.step+1
                hit[e::p.step]=b'\x01'*num
        return hit.rfind(b'\x00')+1,()
    terminal=[None]*1780
    finite=set()
    for p in roots:
        c=p.row[6]-sum(max(0,l+1-r) for l in p.fixed)
        b=p.step
        left=0
        for x in p.X:
            right=max(0,(r-x+623)//624)
            if left<right:
                finite.update(range(c+b*left,c+b*right,b))
            c+=r-x
            b-=624
            left=right
        require(b==1780,'terminal increment')
        u=c+b*left
        idx=u%1780
        if terminal[idx] is None or u<terminal[idx]:
            terminal[idx]=u
    gaps=[]
    worst=-1
    for d,u in enumerate(terminal):
        if u is None:
            gaps.append(d)
        else:
            n=u-1780
            while n in finite:
                n-=1780
            worst=max(worst,n)
    require(not gaps or not finite,'an incomplete residue needs separate finite data')
    return worst+1,tuple(gaps)


@lru_cache(maxsize=2)
def _large(original):
    hi=[None]*3028
    lo=[None]*1780
    for i,p in enumerate(bank(original)):
        if len(p.X)!=2:
            continue
        x,y=p.X
        E=p.row[6]
        require(all(l<12537 for l in p.fixed),'late fixed interval')
        if 156*E-757*x>=6100000:
            d=E%3028
            if hi[d] is None or E<hi[d][0]:
                hi[d]=(E,i)
        if 156*(E-x)-601*y<=6100000:
            d=(E-x-y)%1780
            if lo[d] is None or E<lo[d][0]:
                lo[d]=(E,i)
    require(all(v and v[0]<=290426 for v in hi+lo),'large-cone certificate')
    return hi,lo


def locate(r,n,original=False):
    """Return the zero-based root index and its nonnegative multiplier, or None."""
    _length(r)
    _target(n)
    roots=bank(original)
    if r>=12537 and n>=290426:
        hi,lo=_large(original)
        if 156*n-757*r<=6100000:
            _,i=hi[n%3028]
        else:
            _,i=lo[(n-2*r)%1780]
        q=roots[i].invert(r,n)
        require(q is not None,'large-cone inversion')
        return i,q
    for i,p in enumerate(roots):
        q=p.invert(r,n)
        if q is not None:
            return i,q
    return None


def witness(r,n,original=False):
    """Return a physical three-site witness, with its full crossing certificate."""
    found=locate(r,n,original)
    if found is None:
        return None
    i,q=found
    root=bank(original)[i]
    require(root.cost(r,q)==n,'price verification')
    cert=expand(root.row,q)
    sites=list(zip(cert[:6:2],cert[1:6:2],strict=True))
    return dict(r=r,n=n,mass=3,sites=sites,entry=cert[6],phase=root.phase,
                radius=max(map(abs,cert[:6])),root=i,q=q,original=bool(original),
                certificate=cert)


if __name__=='__main__':
    import argparse
    import json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('r',type=int)
    parser.add_argument('n',type=int,nargs='?')
    parser.add_argument('--original',action='store_true',help='use the uncontracted bank')
    parser.add_argument('--recompute',action='store_true',help='recompute the fixed-length threshold')
    a=parser.parse_args()
    if a.n is None:
        t,missing=(arithmetic if a.recompute else conditions)(a.r,a.original)
        answer=dict(r=a.r,original=a.original,threshold=None if missing else t,
                    threshold_on_present_residues=t,missing_mod_1780=missing)
    else:
        if a.recompute:
            parser.error('--recompute applies to a threshold query with r only')
        answer=witness(a.r,a.n,a.original)
        if answer is None:
            answer=dict(r=a.r,n=a.n,original=a.original,status='no witness in this bank')
    print(json.dumps(answer,separators=(',',':')))
