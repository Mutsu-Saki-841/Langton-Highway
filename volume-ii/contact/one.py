"""Derive the critical-scale one-contact integral by 22 literal simulations.
Only the ant's rules and W are used; no earlier census is read.
"""
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tensors'))
from check import W, STEPS, need
T=9977+30*104

def run(seed=None,limit=180000):
    b=set() if seed is None else {seed}
    x=y=h=0
    pts=[];w=[]
    for _ in range(limit):
        pts.append((x,y))
        c=(x,y) in b
        w.append('1' if c else '0')
        b.symmetric_difference_update([(x,y)])
        h=(h+1-2*c)%4
        dx,dy=STEPS[h]
        x+=dx;y+=dy
    return pts+[(x,y)],''.join(w)
def sub(p,q):return p[0]-q[0],p[1]-q[1]
def height(z):return -z[0]-z[1]
def certify(p,w,seed,t):
    # Last occurrence of W with two preceding copies, literal positions
    # certified over all three. No pre-run site above the barrier.
    pos=w.rfind(W*3)
    need(pos>t)
    n=pos+312
    a,b=sub(p[n],p[n-104])
    need(abs(a)==abs(b)==2)
    def proj(z):return (a*z[0]+b*z[1])//2
    D=proj(p[n-104])
    need(max(proj(x) for x in p[:pos])<D)
    need(seed is None or proj(seed)<D)
    need(all(0<=proj(x)-D<=10 for x in p[n-104:n]))
    need(all(sub(p[i],p[i-104])==(a,b) for i in range(n-208,n+1)))
    return n,(a,b)

def crossings(p,n,c):
    return [(i,height(p[i-1])-c,p[i][0]-p[i][1],sub(p[i],p[i-1]))
            for i in range(1,n+1) if (height(p[i-1])<c)!=(height(p[i])<c)]
def check():
    p,w=run(limit=T+104*6)
    need(w[9977:]==W*((len(w)-9977)//104))
    need(certify(p,w,None,0)[1]==(-2,-2))
    need(certify(p[:T+1],w[:T],None,0)==(T,(-2,-2)))
    seen=set(p[:T])
    need(len(seen)==2036)
    new=[]
    for t in range(T,T+104):
        if p[t] not in seen:
            seen.add(p[t]);new.append((p[t],t))
    need(len(new)==22)
    distribution=Counter()
    for seed,t in new:
        q,u=run(seed)
        need(q.index(seed)==t)
        n,v=certify(q,u,seed,t)
        c=36 if t-T==72 else 32
        a,b=crossings(q,n,c),crossings(q,n,c+4)
        need(height(seed)>=c+4 and len(a)==len(b)>0)
        need(all(x[1:]==y[1:] and (x[0]<=t)==(y[0]<=t) for x,y in zip(a,b,strict=True)))
        cut={z for z in q[:n] if c<=height(z)<c+4}
        early= set(q[:t]) & cut
        need(len(early)==22)
        high=height(q[n])>=c+4
        need(all(height(z)>=c+4 if high else height(z)<c for z in q[n-104:n+1]))
        need(height(v)>=0 if high else height(v)<=0)
        rate=len(cut)-22*int(high)
        distribution[rate]+=1
        print(t-T,*seed,'cut',c,'distinct',len(cut),'early',len(early),'tail',*v,'moves',int(high))
    need(distribution=={0:21,44:1})
    print('V_1/R = 11 on 21 rays, 11 + 22z on 1 ray')
    print('OK')
if __name__=='__main__':check()
