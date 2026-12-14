"""Quadratic certificate for an upper bound on confinement of Langton's ant.

Run with Python 3.10+, assertions enabled, no third-party libraries.
The only input is a list of 29 binary direction strings. In this file
1 means a positive step in x+y, 0 a negative step, not a read color.
"""
from collections import deque
from pathlib import Path
from math import isqrt, lcm
from fractions import Fraction

# Values (a,b) represent a+b*q, with q=(3+sqrt(17))/4, q^2=(3q+1)/2.
# All operations are exact. The leading labels have dyadic coefficients.
Q = (Fraction(0),Fraction(1))
Z = (Fraction(0),Fraction(0))
def add(x,y):return (x[0]+y[0],x[1]+y[1])
def neg(x):return (-x[0],-x[1])
def delta(x,y):return add(x,neg(y))
def const(a):return (Fraction(a),Fraction(0))
def times(k,x):return (k*x[0],k*x[1])
def shift(x,b):
    a,c=x
    if b==1:return (c/2,a+3*c/2)
    assert b==-1
    return (c-3*a,2*a)
def power(x,n):
    for _ in range(abs(n)):x=shift(x,1 if n>0 else -1)
    return x
def floorQ(x):
    a,b=x
    d=lcm(a.denominator,b.denominator)
    assert d%a.denominator==0 and d%b.denominator==0
    i,j=int(a*d),int(b*d)
    # If j<0, j sqrt(17) is nonintegral.
    k=isqrt(17*j*j)
    return (4*i+3*j+(k if j>=0 else -1-k))//(4*d)
def ge(x,y=Z):return floorQ(delta(x,y))>=0

def conflicts(s):
    # The axes of the successive steps alternate. Swapping them does
    # not change which pairs of positions coincide.
    x=y=0
    last={}
    for i in range(len(s)-1):
        a,b=s[i:i+2]
        z=(x,y)
        same=a==b
        if last.get(z)==same:return True
        last[z]=same
        if i%2:x+=2*int(b)-1
        else:y+=2*int(b)-1
    return False

def build():
    bad=set(Path(__file__).with_name('blocked.txt').read_text(encoding='ascii').split())
    assert len(bad)==29
    assert all(set(w)=={'0','1'} and conflicts(w) for w in bad)
    # No shorter forbidden word is hidden in a stored suffix.
    assert all(x==y or x not in y for x in bad for y in bad)
    states={'0','1'}|{s[:i] for s in bad for i in range(2,len(s))}
    names=sorted(states,key=lambda s:(len(s),s))
    index={s:i for i,s in enumerate(names)}
    adj=[{} for _ in names]
    for i,s in enumerate(names):
        for b in (-1,1):
            t=s+str((b+1)//2)
            if any(t.endswith(w) for w in bad):continue
            while t not in index:t=t[1:]
            adj[i][b]=index[t],(2*int(s[-1])-1)*b
    return adj

def leading(adj):
    # Find h_i <= q^b h_j - ab. Only the final inequalities matter.
    h=[None]*len(adj)
    for i,line in enumerate(adj):
        if line.get(-1)==(i,1):h[i]=(Fraction(-1,2),Fraction(-1))
    for r in range(100):
        changed=False
        for i,line in enumerate(adj):
            for b,(j,g) in line.items():
                if h[j] is None:continue
                candidate=delta(shift(h[j],b),const(g))
                if h[i] is None or not ge(candidate,h[i]):
                    h[i]=candidate
                    changed=True
        if not changed:break
    assert all(ge(x,const(Fraction(-5,2))) and ge(const(Fraction(7,2)),x) for x in h)
    res=[]
    for i,line in enumerate(adj):
        res.append({})
        for b,(j,g) in line.items():
            z=delta(shift(h[j],b),add(h[i],const(g)))
            assert ge(z)
            res[-1][b]=(j,g,z)
    print('Leading states, edges, tight edges and passes',len(h),sum(map(len,res)),
          sum(z==Z for line in res for j,g,z in line.values()),r+1)
    return res,h

def paired(g):
    # Simultaneously scan the signs and their negatives.
    starts=[(0,1),(1,0)]
    ids={p:i for i,p in enumerate(starts)}
    todo=deque(starts)
    graph=[]
    while todo:
        i,j=todo.popleft()
        row=[]
        for b,(k,a,z) in g[i].items():
            if -b not in g[j]:continue
            l,v,y=g[j][-b]
            assert v==a
            if (k,l) not in ids:
                ids[k,l]=len(ids)
                todo.append((k,l))
            row.append((ids[k,l],b,a,z,y))
        graph.append(row)
    print('Paired states and edges',len(graph),sum(map(len,graph)))
    return graph,list(ids)

# Field f(s)=q^s+q^{-s}-B[min(7,|s|)]/500.
B=(1000,837,407,-93,-265,-35,265,175)
D=3000
R=len(B)-1

def correction(graph):
    n=len(graph)
    arcs=[]
    for s in range(-R,R+1):
        for i,row in enumerate(graph):
            u=n*(s+R)+i
            for j,b,g,z,y in row:
                base=(D//500)*B[abs(s)]*g-D//3
                # Exact-height case, including the move from an endpoint
                # toward the center. A lower integer bound suffices.
                if abs(s+b)<=R:
                    d=add(power(z,s),power(y,-s))
                    arcs.append((u,n*(s+b+R)+j,base+floorQ(times(D,d))))
                # Beyond a clipped endpoint. Retain the growing term only.
                if abs(s)==R:
                    a=R+int(s*b<0)
                    d=power(z if s>0 else y,a)
                    arcs.append((u,n*(s+R)+j,base+floorQ(times(D,d))))
    h=[0]*(n*(2*R+1))
    for r in range(500):
        changed=False
        for u,v,d in arcs:
            if h[u]>h[v]+d:
                h[u]=h[v]+d
                changed=True
        if not changed:break
    assert min(h)>=-9*D and max(h)<=0
    assert all(h[u]<=d+h[v] for u,v,d in arcs)
    print('Finite corrections, inequalities, passes, range',
          len(h),len(arcs),r+1,min(h),max(h))
    return h

def triangle(n):
    ds=[(0,1),(1,0),(0,-1),(-1,0)]
    last={}
    states=0
    def walk(x,y,h):
        nonlocal states
        if x<0 or y<0 or x+y>=n:return 0
        states+=1
        old=last.get((x,y));best=0
        for b in (0,1) if old is None else (1-old,):
            last[x,y]=b
            d=(h+1-2*b)&3
            a,c=ds[d]
            best=max(best,1+walk(x+a,y+c,d))
        if old is None:del last[x,y]
        else:last[x,y]=old
        return best
    val=max(walk(i,j,h) for i in range(n) for j in range(n-i) for h in range(4))
    return val,states

def bounds():
    # Check both the small cases and the transition to the uniform estimate.
    sizes=[triangle(i) for i in range(1,7)]
    print('Corner triangle exits and search nodes',sizes)
    exits=[0]+[s[0] for s in sizes]
    assert exits==[0,1,3,7,17,27,45]
    def Qp(n):return power(const(1),n)
    def symmetric(n):return add(Qp(n),Qp(-n))
    def field(s):
        return delta(symmetric(s),const(Fraction(B[min(abs(s),R)],500)))
    assert all(ge(field(s)) for s in range(R+1))
    # head range <= 6*(q^M+q^-M)+9. Leading h in [-5/2,7/2].
    for n in range(1,15):
        if n<=2:
            # n=1 exits on the first update. In a 2x2 square all
            # internal steps after the first run around a four-cycle.
            def square(k):
                dirs=((0,1),(1,0),(0,-1),(-1,0))
                for x in range(k):
                    for y in range(k):
                        for d in range(4):
                            for bits in range(1<<(k*k)):
                                i,j,h,b=x,y,d,bits
                                for t in range(1,20):
                                    z=1<<(i+k*j)
                                    h=(h+(-1 if b&z else 1))%4
                                    b^=z
                                    dx,dy=dirs[h]
                                    i+=dx
                                    j+=dy
                                    if not(0<=i<k and 0<=j<k):
                                        yield t
                                        break
                                else:raise AssertionError('unresolved')
            t=max(square(n))
            assert ge(times(18,Qp(n)),const(t))
            print(n,'direct',t)
            continue
        S=Z
        for s in range(1-n,n):
            S=add(S,times(n-abs(s),field(s)))
        bounds=[]
        for m in range(max(0,n-7),n):
            u=add(const(1+2*exits[n-m-1]+27),add(times(3,S),times(18,symmetric(m))))
            bounds.append((floorQ(u),m))
        t,m=min(bounds)
        assert ge(times(18,Qp(n)),const(t))
        print(n,'middle half-width',m,'upper',t)
    # Verify the coefficient of the field sum without division.
    # (q-1)^(-1)=q-1/2. Hence 6q/(q-1)^2=6q*(3/4+q/2).
    c=times(6,shift((Fraction(3,4),Fraction(1,2)),1))
    assert ge(const(Fraction(1753,100)),c)
    assert ge(const(Fraction(32,100)),times(18,Qp(-7)))
    assert ge(times(Fraction(15,100),Qp(15)),const(136))
    print('Uniform tail bound checked for n>=15')

def main():
    assert ge(Q,const(Fraction(178,100))) and ge(const(Fraction(179,100)),Q)
    adj=build()
    res,h=leading(adj)
    graph,states=paired(res)
    corr=correction(graph)
    bounds()
    print('PASS')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use Python without -O')
    main()
