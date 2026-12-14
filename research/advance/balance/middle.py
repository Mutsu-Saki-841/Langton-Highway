"""Exact penalties at lengths 13,14 and the finite-memory boundary at 15.

Every input word is rechecked by direct replay. Maximizing weights is
only a way of obtaining labels. All initial and edge inequalities are
subsequently tested. No solver or numerical approximation is used.
"""
from collections import deque
from fractions import Fraction as F
from pathlib import Path
import sys
from verify import W, physical, deficit, check
from long import factors, box, M

U=W[16:]+W[:16]
Q='001111010000101100111100110000110010110110101100001101100111100110000110010110011110011000011001011011010110000110100001011110000100100001111010000100'
T='01100001101000010111100001001000011110100001000011110100001011001111001100001100101101101011000011011001111001100001100101101101011110101111011001111001100001100101101101011000011011001111001100001100101101101'
P='0110000110100001011110000100100001111010000100001111010000101100111100110000110010110110101100001101100111100110000110010110110101111011011110110111101101111011011110110111101101111011001111001100001100101101101011000011011001111001100001100101101101'
J='101100111100110000110010110110101100001101100111100110000110010110110101100001101101111010111'
I='10110111'
A={13:F(121,6),14:F(653,37),15:F(661,41)}
V={13:((0,250),(1,322),(3,380),(13,596)),
   14:((0,273),(1,302),(8,454),(15,596)),
   15:((0,302),(14,546),(17,596),(49,1124),(78,1599))}
SIZE={13:(415,42467,209),14:(320,30576,217),15:(1006,167902,465)}
DIR=Path(__file__).resolve().parent
north=(0,1)
west=(-1,0)


def N(w,k):
    good=factors(k)
    return sum(w[i:i+k] not in good for i in range(len(w)-k+1))


def geometry():
    check(len(Q)==150 and deficit(Q)==242 and N(Q,13)==12)
    check(box(Q,north)==((-3,7),north,((-3,7),(-4,8))))
    check(physical(Q*2) and N(Q*2,13)==24)
    print('13: Q, two-block replay and projection OK')
    check(len(U)==104 and len(T)==209 and deficit(T)==653)
    check(physical(U)==((-4,0,0,1),((-8,2),(-9,1))))
    check(physical(T)==((-19,-3,-1,0),((-23,2),(-9,6))))
    check(physical(U*4+T+U*4) and N(U*4+T+U*4,14)==37)
    print('14: U, T, box and joins OK')
    check(len(P)==250 and deficit(P)==1322)
    check(physical(P)==((-18,-20,0,-1),((-27,2),(-24,4))))
    check(physical(U*6+P+U*6) and N(U*6+P+U*6,15)==82)
    print('15: single half-turn and joins OK')
    check(len(J)==93 and len(I)==8 and deficit(J)==513 and deficit(I)==128)
    check(box(J,north)==((1,-6),west,((-6,2),(-7,2))))
    check(box(I,west)==((0,-2),west,((-1,1),(-3,0))))
    for n in range(4,8):
        v=J+I*n
        check(physical(v+v))
        check(N(v+J[:14],15)==32+8*n and N(v,15)==18+8*n)
    for m in (2,12):
        v=''.join(U*(10+10*j)+T for j in range(m))+U*4
        check(physical(v) and deficit(v)==653*m and N(v,14)==37*m)
        v=''.join(J+I*(20+20*j)for j in range(m))
        check(physical(v) and deficit(v)-16*N(v,15)==m+224)
    print('15: expanding turns and two sample sizes OK')


def witnesses(k):
    pts=[]
    for row in (DIR/f'points{k}.txt').read_text(encoding='ascii').splitlines():
        x,y,s=row.split()
        check(set(s)==set('01') and physical(s))
        check(N(s,k)==int(x) and deficit(s)==int(y))
        pts.append((int(x),int(y)))
    check(tuple(pts)==V[k])
    print(k,'attained',*pts)
    check(all(16*n+13*M(n)<=pts[0][1] for n in range(k-1)))


def network(k,marked=()):
    """Trie of the rejected factors and the good k-endings.
    Each failure link drops the first bit(s) of a nonempty prefix.
    """
    file='turns.txt' if marked else f'avoid{k}.txt'
    size=(2381,496605,625) if marked else SIZE[k]
    ban=(DIR/file).read_text(encoding='ascii').split()
    check((len(set(ban)),sum(map(len,ban)),max(map(len,ban)))==size)
    for w in ban:
        check(set(w)<=set('01') and not physical(w))
        check(physical(w[:-1]) and physical(w[1:]))
    out=[[-1,-1]]
    reject=set()
    good=set()
    def insert(w):
        i=0
        for a in w:
            b=int(a)
            if out[i][b]<0:
                out[i][b]=len(out)
                out.append([-1,-1])
            i=out[i][b]
        return i
    for w in ban:reject.add(insert(w))
    for w in sorted(factors(k)):good.add(insert(w))
    marks={insert(w) for w in marked}
    fail=[0]*len(out)
    q=deque([0])
    while q:
        x=q.popleft()
        f=fail[x]
        if f in reject:reject.add(x)
        if f in good:good.add(x)
        if f in marks:marks.add(x)
        for b,y in enumerate(out[x]):
            if y<0:out[x][b]=out[f][b] if x else 0
            else:
                if x:fail[y]=out[f][b]
                q.append(y)
    # Compute all possible maximum start scores at exact length k-1.
    roots={0:0}
    for _ in range(k-1):
        t={}
        for x,d in roots.items():
            for b,y in enumerate(out[x]):
                if y in reject:continue
                check(y not in good)
                t[y]=max(t.get(y,-10000),d+52*b-23)
        roots=t
    e=[[(y,52*b-23,int(y not in good))for b,y in enumerate(row)if y not in reject]
       if x not in reject else [] for x,row in enumerate(out)]
    print(k,'obstructions',len(ban),'trie',len(out),'starts',len(roots))
    if marked:return e,roots,marks
    return e,roots


def certify(k,G,a,points=None):
    num,den=a.numerator,a.denominator
    upper=max(den*y-num*x for x,y in (V[k] if points is None else points))
    edges,roots=G
    p={i:den*v for i,v in roots.items()}
    q=deque(p);pend=set(q)
    while q:
        i=q.popleft();pend.remove(i)
        check(p[i]<=upper)
        for j,d,c in edges[i]:
            r=p[i]+den*d-num*c
            if j in p and p[j]>=r:continue
            p[j]=r
            if j not in pend:q.append(j);pend.add(j)
    check(max(p.values())==upper)
    for x,d in roots.items():check(p[x]>=den*d)
    for x,s in p.items():
        for y,d,c in edges[x]:check(y in p and p[y]>=s+den*d-num*c)
    print(k,'slope',a,'bound',F(upper,den),'states',len(p),
          'edges',sum(len(edges[i])for i in p))


def run(k):
    witnesses(k)
    G=network(k)
    l=V[k]
    slopes=[F(v-y,u-x)for (x,y),(u,v)in zip(l,l[1:])]+[A[k]]
    check(all(s>t for s,t in zip(slopes,slopes[1:])))
    for a in reversed(slopes):certify(k,G,a)


def query(k,a):
    if k not in V:raise ValueError('expected k in 13, 14, 15')
    if a>=A[k]:return max(y-a*x for x,y in V[k])
    if k==15 and a>=F(693,43):return 2921-160*a
    if k==15 and a>16:
        return 'unbounded for every fixed local check, global question open in this package'
    return 'unbounded'


if __name__=='__main__':
    if len(sys.argv)>1:
        k,a=int(sys.argv[1]),F(sys.argv[2])
        print(query(k,a))
        if k==15 and 16<a<A[15]:print('every fixed local check: unbounded')
    else:
        geometry()
        for k in V:run(k)
        print('PASS')
