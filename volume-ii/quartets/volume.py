"""Exact polytope volumes in four dimensions by pulling triangulation.
No diagonal order/cumulative-coordinate information is used here.
This is also the query engine on the compressed joint law.
"""
import itertools
from functools import lru_cache
from fractions import Fraction as Q
from math import gcd,lcm
from pathlib import Path
def require(x,*t):
    if not x:raise ArithmeticError(t)
def dot(u,v):return sum(a*b for a,b in zip(u,v,strict=True))
def det3(v,w,x):
    a,b,c=v;d,e,f=w;g,h,i=x
    return a*(e*i-f*h)+b*(f*g-d*i)+c*(d*h-e*g)
def det(a,b,c,d):
    return sum((-1)**j*a[j]*det3(b[:j]+b[j+1:],c[:j]+c[j+1:],d[:j]+d[j+1:]) for j in range(4) if a[j])
def dimension(points):
    u,*v=points
    m=[[q-p for p,q in zip(u,t)] for t in v]
    d=0
    for j in range(4):
        r=next((k for k in range(d,len(m)) if m[k][j]),None)
        if r is None:continue
        m[d],m[r]=m[r],m[d]
        for k in range(d+1,len(m)):
            if not m[k][j]:continue
            m[k]=[m[d][j]*x-m[k][j]*y for x,y in zip(m[k],m[d])]
        d+=1
    return d
def vertices(A):
    for b in itertools.combinations(A,4):
        m=[a for a,_ in b]
        d=det(*m)
        if not d:continue
        t=[det(*(a[:j]+(v,)+a[j+1:] for a,v in b)) for j in range(4)]
        if d<0:t=[-x for x in t];d=-d
        if all(dot(a,t)<=d*h for a,h in A):
            yield tuple(x//d if not x%d else Q(x,d) for x in t)
def triangulate(A):
    V=tuple(sorted(set(vertices(A))))
    if not V or dimension(V)!=4:return
    def fan(S,n):
        p=S[0]
        if n==0:
            require(len(S)==1)
            yield (p,)
            return
        seen=set()
        for a,b in A:
            if dot(a,p)==b:continue
            face=tuple(t for t in S if dot(a,t)==b)
            if not face or face in seen:continue
            seen.add(face)
            if len(face)>=n and dimension(face)==n-1:
                for T in fan(face,n-1):yield (p,)+T
        require(seen)
    yield from fan(V,4)
def normalized(simplex):
    p,*tail=simplex
    return abs(det(*(tuple(y-x for x,y in zip(p,t)) for t in tail)))
def integral(a,b):
    D=lcm(*(x.denominator for x in a+(b,)))
    return tuple(int(v*D) for v in a),int(b*D)
POS=[(tuple(-int(i==j) for i in range(4)),0) for j in range(4)]
SIMPLEX=POS+[((1,1,1,1),1)]
@lru_cache(None)
def masks(m):
    a=POS+[(tuple((v>>k)&1 for v in m),1) for k in range(4)]
    ans=[]
    for s in triangulate(a):
        require(all(x in (0,1) for v in s for x in v))
        t=normalized(s);require(t>0)
        ans.append((s,t))
    require(ans)
    return tuple(ans)
def probability(knots,x,y):
    # Barycentric weights (u_1,...,u_4,1-sum u_i). The numerator
    # is the sum of normalized volumes. The denominator is exactly 1.
    a=SIMPLEX.copy()
    for col,h in zip(zip(*knots),(x,y)):
        if h<=min(col):continue
        if h>=max(col):return Q()
        a.append(integral(tuple(col[-1]-t for t in col[:-1]),col[-1]-h))
    if len(a)==len(SIMPLEX):return Q(1)
    p=sum((normalized(s) for s in triangulate(a)),Q())
    require(0<=p<=1)
    return p
def query(data,x,y):
    return sum((v*probability(knots,x,y) for knots,v in data),Q())
def load(path):
    out=[]
    for row in path.read_bytes().splitlines():
        z=tuple(Q(x.decode()) for x in row.split())
        require(len(z)==11 and z[-1]>0)
        out.append((tuple(zip(z[:10:2],z[1:10:2])),z[-1]))
    require(sum(v for k,v in out)==1)
    return out
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('x',type=Q,help='threshold on E/R (integer or rational)')
    p.add_argument('y',type=Q,help='threshold on N9/R (integer or rational)')
    p.add_argument('--input',type=Path,default=Path(__file__).with_name('joint.txt'))
    a=p.parse_args()
    val=query(load(a.input),a.x,a.y)
    print('limiting measure for E/R >=',a.x,'and N9/R >=',a.y)
    print(val,'~',float(val))
