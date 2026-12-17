"""Rational maximum speeds of legal words with a prescribed local memory."""
from collections import defaultdict,Counter
from fractions import Fraction
from pathlib import Path
import sys

W='10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110'
V=[(0,1), (1,0), (0,-1), (-1,0)]

def possible(w,b):
    # reverse, heading north at the next read
    h=x=y=0
    for c in reversed(w):
        u,v=V[h]
        x-=u;y-=v
        if (x,y)==(0,0):
            return c!=b
        h=(h-1+2*int(c))%4
    return True


def graph(r,k):
    C={(W+W)[i:i+r] for i in range(104)}
    now=C
    for j in range(r,k):
        now={w+b for w in now for b in '01' if w[1-r:]+b in C and possible(w,b)}
    nodes=sorted((w,h) for w in now for h in range(4))
    idx={s:i for i,s in enumerate(nodes)}
    edges=[]
    for i,(w,h) in enumerate(nodes):
        for b in '01':
            if w[1-r:]+b in C and possible(w,b):
                a=(h+1-2*int(b))%4
                edges.append((i,idx[w[1:]+b,a],V[a]))
    return nodes,edges


def relaxation(nodes,edges,f):
    n=len(nodes)
    vals=[0]*n
    pred=[None]*n
    for k in range(n+1):
        changed=-1
        for i,j,g in edges:
            v=vals[i]+g*f.denominator-f.numerator
            if vals[j]<v:
                vals[j]=v
                pred[j]=(i,g)
                changed=j
        if changed<0:
            assert all(vals[j]>=vals[i]+g*f.denominator-f.numerator for i,j,g in edges)
            return vals,None
        if k%10==0:
            seen=set()
            c=changed
            while pred[c] is not None:
                if c in seen:
                    cycle=[]
                    at=c
                    while True:
                        cycle.append((at,pred[at][1]))
                        at=pred[at][0]
                        if at==c:break
                    if Fraction(sum(g for i,g in cycle),len(cycle))>f:
                        return None,cycle[::-1]
                    break
                seen.add(c)
                c=pred[c][0]
    raise ArithmeticError('failed to extract an improving cycle')


def scan(r,k):
    nodes,all_edges=graph(r,k)
    for mode in ('x','diagonal'):
        edges=[(i,j,x if mode=='x' else x+y) for i,j,(x,y) in all_edges]
        f=Fraction(0)
        while True:
            vals,cycle=relaxation(nodes,edges,f)
            if vals is not None:break
            f=Fraction(sum(g for i,g in cycle),len(cycle))
            best=cycle
        w=''.join(nodes[i][0][-1] for i,g in best)
        rep=w*10
        fail=next((i for i in range(len(rep)) if not possible(rep[:i],rep[i])),None)
        print(r,k,mode,'vertices',len(nodes),'edges',len(edges),'slope',f,'overhead',max(vals),'letters',w,'physical failure',fail,flush=True)

if __name__=='__main__':
    for k in map(int,sys.argv[2:]):scan(int(sys.argv[1]),k)
