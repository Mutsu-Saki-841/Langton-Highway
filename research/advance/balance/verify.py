"""Sharp linear penalties for the joint local defect vector.

Independent verification. Only forbidden.txt is read. Every proposed
forbidden word is replayed. The 14 supporting weights are reconstructed
from the four necessary inequalities by rational elimination.
"""
from pathlib import Path
from collections import deque
from fractions import Fraction as F
from itertools import combinations
from math import lcm
import sys

W='10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110'
C='101100001101101011000011010000101100111100110000110010110011110011000011001011011010110000110100001011110000100100001111010000100001111010000101100111100110000110010110110'
X='111101000010110011110011000011001011011010110000110100001011001111001100001100101101101011'
Y='1111010000101100111100110000110010110110101100001101000010110011110011000011001011001111001100001100101101101011000011010000101111000010010000111101000010111100001001000011110100001011001111001100001100101101101011000011010000101111'
Z=X+'11'
K=range(9,13)
GOOD={k:{(W+W)[i:i+k]for i in range(104)}for k in K}
D=(1,2,3,4)
ZERO=(0,)*4


def check(test):
    if not test:
        raise ValueError('certificate mismatch')


def deficit(v):
    return 52*v.count('1')-23*len(v)


def physical(v):
    # u=y-x, w=-x-y. Direction before reading is a complex unit in (x,y).
    x=y=0
    dx,dy=0,1
    last={}
    cells=[]
    for b in v:
        if last.get((x,y))==b:return None
        last[x,y]=b
        cells.append((y-x,-x-y))
        dx,dy=(dy,-dx) if b=='0' else (-dy,dx)
        x+=dx
        y+=dy
    return (y-x,-x-y,dx,dy),tuple((min(a),max(a))for a in zip(*cells))


def starts(v,k):
    return [i for i in range(len(v)-k+1) if v[i:i+k] not in GOOD[k]]


def counts(v):
    return tuple(len(starts(v,k))for k in K)


def lower():
    for v,n,delta,c in [(X,90,322,ZERO),(Y,232,436,D),(Z,92,380,(2,)*4)]:
        check(len(v)==n and physical(v) and deficit(v)==delta and counts(v)==c)
        print('attained',n,delta,*c)
    check(len(W)==104 and len(C)==171)
    check(physical(W)==((4,0,0,1),((0,10),(-3,7))))
    check(physical(C)==((11,5,-1,0),((0,17),(-5,11))))
    check(deficit(W)==0 and deficit(C)==227)
    for v in (W*3,W*3+C+W*3):
        check(physical(v))
    for k in K:
        t=[a-j for a in [6,49] for j in reversed(range(k-8))]
        check(starts(C,k)==t)
        check(starts(W*3+C+W*3,k)==[3*104+i for i in t])
    # This replay illustrates the symbolic separation proof, not its cutoff.
    h=12
    v=''.join(W*(10+10*j)+C for j in range(h))
    check(physical(v) and counts(v)==tuple(2*h*i for i in D) and deficit(v)==227*h)
    print('corner joins, supports and 12-turn sample OK')


def dot(x,y):
    return sum(a*b for a,b in zip(x,y))


def intersection(rows):
    m=[list(map(F,a))for a in rows]
    for i in range(5):
        p=next((j for j in range(i,5)if m[j][i]),None)
        if p is None:return
        m[p],m[i]=m[i],m[p]
        m[i]=[x/m[i][i] for x in m[i]]
        for j in range(5):
            if j!=i:
                m[j]=[x-m[j][i]*y for x,y in zip(m[j],m[i])]
    return tuple(row[-1] for row in m)


def corners():
    # Coordinates are c9,c10,c11,c12,b. All inequalities point upwards.
    rows=[tuple(int(i==j)for j in range(6))for i in range(4)]
    rows+= [tuple(2*i for i in D)+(0,227),ZERO+(1,322),D+(1,436),(2,2,2,2,1,380)]
    vv=set()
    for chosen in combinations(rows,5):
        x=intersection(chosen)
        if x and all(dot(x,v)>=v[-1] for v in rows):
            vv.add(x)
    check(len(vv)==14)
    return sorted(vv)


def graph():
    banned=tuple(Path(__file__).with_name('forbidden.txt').read_text(encoding='ascii').splitlines())
    check(len(set(banned))==len(banned)==253)
    check(sum(map(len,banned))==28625)
    check(all(13<=len(v)<=265 and set(v)==set('01') and physical(v) is None for v in banned))
    check(all(physical(v[:-1]) and physical(v[1:]) for v in banned))
    seeds={f'{i:011b}' for i in range(2048)if physical(f'{i:011b}')}
    allow={f'{i:012b}' for i in range(4096)if physical(f'{i:012b}')}
    check(len(seeds)==764 and len(allow)==1300)
    states=seeds|{v[:j] for v in banned for j in range(12,len(v))}
    labels=sorted(states,key=lambda s:(len(s),s))
    ids={s:i for i,s in enumerate(labels)}
    out=[]
    for s in labels:
        row=[]
        for b in '01':
            t=s+b
            if t[-12:] not in allow or t.endswith(banned):continue
            j=next(ids[t[i:]]for i in range(len(t)-10)if t[i:] in ids)
            # Compute the four charges before dropping any suffix.
            row.append((j,deficit(b),tuple(int(t[-k:]not in GOOD[k])for k in K)))
        out.append(row)
    print('banned',len(banned),'histories',len(seeds),'states',len(labels),'edges',sum(map(len,out)))
    return [(ids[v],deficit(v),counts(v)) for v in sorted(seeds)],out


def prove(network,vertex):
    L=lcm(*(x.denominator for x in vertex))
    a=[int(x*L) for x in vertex[:4]]
    b=int(vertex[-1]*L)
    seeds,edges=network
    roots=[(x,L*d-dot(a,n)) for x,d,n in seeds]
    out=[[(y,L*d-dot(a,n)) for y,d,n in row]for row in edges]
    g=[None]*len(out)
    todo=deque()
    pending=[False]*len(out)
    for x,w in roots:
        g[x]=w;todo.append(x);pending[x]=True
    while todo:
        x=todo.popleft()
        pending[x]=False
        for y,w in out[x]:
            v=g[x]+w
            check(v<=b)
            if g[y] is None or v>g[y]:
                g[y]=v
                if not pending[y]:
                    todo.append(y)
                    pending[y]=True
    # Verify a static finite system. Every state is reached.
    check(None not in g)
    for x,z in roots:check(g[x]>=z)
    for x,row in enumerate(out):
        if g[x] is None:continue
        check(g[x]<=b)
        for y,w in row:check(g[y] is not None and g[y]>=g[x]+w)
    check(max(x for x in g if x is not None)==b)
    print(' '.join(str(x)for x in vertex),'scaled by',L,'reachable',sum(x is not None for x in g))


def query(a):
    if len(a)!=4 or min(a)<0:raise ValueError('four nonnegative rational coefficients required')
    ell=dot(a,D)
    if 2*ell<227:return 'unbounded'
    return str(max(F(322),436-ell,380-2*sum(a)))


if __name__=='__main__':
    if len(sys.argv)>1:
        print(query(list(map(F,sys.argv[1:]))))
    else:
        lower()
        network=graph()
        for v in corners():prove(network,v)
        print('PASS')

