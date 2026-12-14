"""Exact length bound and sharp deficit law at every k >= 16.

Usage: python -B long.py
       python -B long.py k rational_penalty
No optimizer or input trajectories are needed.
"""
from pathlib import Path
from collections import deque
from fractions import Fraction as F
from itertools import product
import sys
from verify import W, check, physical, deficit

A='1111011110'
B='11011110'
C='1111'
h=(4,5,2,3,4,5,6,3)
R=(52,65,49,39,52,65,78,62)
U='11110111101000010110011110011000011001011011010110000110110111101111'


def factors(k):
    return {(W+W)[i:i+k] for i in range(104)}


def graph(banned,k=None):
    """Slow literal construction from proper prefixes. Output edges carry
    H (13 or -39 in scaled units) and a bit indicating a good k-suffix."""
    for w in banned:check(set(w)<=set('01') and physical(w) is None)
    good=set() if k is None else factors(k)
    states=sorted({w[:i]for w in good|banned for i in range(len(w))})
    index={x:i for i,x in enumerate(states)}
    check(states[0]=='')
    out=[]
    for x in states:
        row=[]
        for a,w in [('0',-39),('1',13)]:
            s=x+a
            if s.endswith(tuple(banned)):continue
            j=next(index[s[i:]] for i in range(len(s)+1) if s[i:] in index)
            row.append((j,w,int(k is not None and s[-k:] in good)))
        out.append(row)
    return out


def M(n):
    return [0,1,2,3,4,1,2][n] if n<=6 else h[n%8]


def records(n):
    return (A+B*max(0,(n-7)//8)+C)[:n]


def box(word,heading):
    x=y=0
    dx,dy=heading
    points=[]
    for a in word:
        points.append((x,y))
        dx,dy=(dy,-dx)if a=='0' else (-dy,dx)
        x+=dx;y+=dy
    return (x,y),(dx,dy),tuple((min(v),max(v)) for v in zip(*points))


def density():
    g='00001101101011'
    check(physical(g)==((-4,2,0,1),((-5,1),(-1,4))) and deficit(g)==42)
    check(physical(g*2) and all((g*2)[i:i+8] in factors(8) for i in range(21)))
    q=graph({'11111','01110','1011110111101'})
    p={0:0}
    for n in range(23):
        check(max(p.values())==13*M(n))
        if n==14:saved=p.copy()
        if n==22:check(p==saved)
        p2={}
        for x,r in p.items():
            for y,w,_ in q[x]:p2[y]=max(p2.get(y,-10000),r+w)
        p=p2
    print('density states',len(q),'edges',sum(map(len,q)),'max vector repeats at 14,22')
    north=(0,1);south=(0,-1)
    check(box(A,north)==((1,-1),south,((-1,1),(-1,1))))
    check(box(B,south)==((2,0),south,((0,2),(0,2))))
    check(box(C,south)==((0,0),south,((0,1),(0,1))))
    check(sum(1 if b=='1' else -3 for b in B)==0)
    f=factors(16)
    for j in range(5):
        s=A+B*j+C
        check(physical(s))
        check(all(s[i:i+16] not in f for i in range(len(s)-15)))
    for n in range(1,39):
        w=records(n)
        check(len(w)==n and physical(w) and 4*w.count('1')-3*n==M(n))
    for L in range(15,31):
        check(max(16*(j-L)+13*M(j) for j in range(L+1))==R[L%8])
    print('prefix and box checks OK, constants',*R)


def cap(out,k,limits):
    # If limits has one number, use no defect counter. Otherwise track
    # N_k exactly to the last listed index, with the initial offset 1-k.
    layered=len(limits)>1
    root=(0,False,1-k if layered else 0)
    p={root:0};q=deque(p);pending=set(p)
    def edges(z):
        x,used,t=z
        for y,w,g in out[x]:
            j=t+1-g if layered else 0
            if j<len(limits):yield (y,used or bool(g),j),w+16*g
    while q:
        u=q.popleft();pending.remove(u)
        for v,w in edges(u):
            a=p[u]+w
            if v in p and a<=p[v]:continue
            if v[1]:check(0<=v[2] and a<=limits[v[2]])
            p[v]=a
            if v not in pending:q.append(v);pending.add(v)
    # Independent inductive check of every final inequality.
    check(p[root]>=0)
    best=[None]*len(limits)
    for u,a in p.items():
        for v,w in edges(u):check(v in p and p[v]>=a+w)
        if u[1]:
            j=u[2]
            check(0<=j<len(limits) and a<=limits[j])
            if best[j] is None or a>best[j]:best[j]=a
    check(tuple(best)==limits)
    print(k,'layered',layered,'labels',len(p),'bounds',*best)


def coupons():
    banned=set(Path(__file__).with_name('long.txt').read_text(encoding='ascii').split())
    check(len(banned)==44 and sum(map(len,banned))==2968)
    check(len(U)==68 and deficit(U)==516 and physical(U))
    for k,b in zip((16,17,18),(68,52,36)):
        out=graph(banned,k)
        print('base graph',k,len(out),sum(map(len,out)))
        cap(out,k,(b,))
        f=factors(k)
        check(sum(U[i:i+k] not in f for i in range(len(U)-k+1))==13)
        check(deficit(U)-16*(k-1+13)==b)
        if k==16:cap(out,k,(-3,10,23,13,26,39,52))


def intercept(k,a):
    if k<16 or a<0:raise ValueError('k>=16, a>=0 required')
    if a<16:return 'unbounded'
    L=k-1
    return 16*L+max([R[L%8]]+[13*M(L+i)-(a-16)*i for i in range(1,8)])


def threshold(k):
    L=k-1
    return 16+max(F(0),*(F(13*M(L+i)-R[L%8],i)for i in range(1,8)))


if __name__=='__main__':
    if len(sys.argv)>1:
        print(intercept(int(sys.argv[1]),F(sys.argv[2])))
    else:
        density()
        coupons()
        t=[threshold(k)for k in range(17,25)]
        check(t==[29,F(93,5),F(93,4),29,29,29,16,F(128,7)])
        print('saturation slopes by (k-1) mod 8',*t)
        print('PASS')
