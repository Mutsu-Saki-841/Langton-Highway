"""Finite interface checks for directed, arbitrarily long chains of defects.

No input files. Distances in either diagonal coordinate are bounded by L1.
Only a literal finite walk is used to find each candidate word. Its actual
certificate is the alternating-visits/first-read check, including both seams.
"""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from one import W, STEPS, need, run, T, sub
from check import trace

PAD=64
P=9977

def verify(word):
    pose,points=trace(word)
    first={}
    for z,a in points.items():
        need(all(i[1]!=j[1] for i,j in zip(a,a[1:])),z)
        if a[0][1]=='1':
            first[a[0][0]]=z
    return pose,points,first

def l1(z):return sum(map(abs,z))

def words():
    p,w=run(limit=T+6*104)
    need(w[P:]==W*36)
    need(sub(p[P],p[P-1])==STEPS[3] and max(map(l1,p[:P+1]))<=72)
    need(not verify(w[:P]+PAD*W)[2])
    pose,sites,first=verify(5*W)
    need(pose==(-10,10,0) and len(first)==13 and max(first)<104)
    step,foot=trace(W)
    need(step==(-2,2,0) and max(l1(z) for z in foot)<=10)
    need(min(y-x for x,y in foot)==0 and max(y-x for x,y in foot)==10)
    need(sum(a[0][0]>=4*104 for a in sites.values())==22)
    seen=set(p[:T])
    z={}
    for t in range(T,T+104):
        if p[t] not in seen:
            seen.add(p[t])
            z[t-T]=p[t]
    need(len(z)==22 and 72 in z)
    del z[72]
    ans={}
    for i,seed in sorted(z.items()):
        q,u=run(seed,120000)
        a=u.rfind(3*W)
        need(a>T+i)
        while a>=T+104 and u[a-104:a]==W:a-=104
        g=u[T:a]
        need(len(g)>i and g[:i]==W[:i] and g[i]=='1' and W[i]=='0')
        (x,y,h),v=trace(g)
        need(max(map(l1,list(v)+[(x,y)]))<=72)
        need(h!=2)
        h= -1 if h==3 else h
        pose2,v2,init=verify(PAD*W+g+PAD*W)
        j=PAD*104+i
        need(set(init)==set(first)|{j} and all(init[t]==pt for t,pt in first.items()))
        need(init[j]==(seed[1]-p[T][1]-2*PAD,p[T][0]-seed[0]+2*PAD))
        print(i,len(g),x,y,h,sha256(g.encode()).hexdigest())
        ans[i]=(g,h)
    need(Counter(h for g,h in ans.values())=={0:9,1:7,-1:5})
    return w[:P],ans

def check_chain(prefix,block,seq):
    # Literal, uncompressed, reasonably short stress test. Each trigger
    # is centred by the incoming leg, including the very first one.
    gap=(512*(len(seq)+2))*W
    pieces=[prefix]
    turns=0
    times=[]
    for i in seq:
        g,h=block[i]
        turns+=h
        need(-1<=turns<=1)
        pieces.append(gap)
        times.append(sum(map(len,pieces))+i)
        pieces.append(g)
    pieces.append(W*(PAD+3))
    word=''.join(pieces)
    # Streaming alternative to verify(), to keep the tests small.
    x=y=h=0
    last={}
    black=[]
    for t,c in enumerate(word):
        prev=last.get((x,y))
        need(prev!=c)
        if prev is None and c=='1':black.append(t)
        last[x,y]=c
        h=(h+1-2*int(c))%4
        dx,dy=STEPS[h]
        x+=dx;y+=dy
    need(black==times)

def rate():
    def determinant(c):
        a=13-2*c;b=13+2*c
        return a*a*b-35*(a+b)
    lo,hi=F(3),F(4)
    for _ in range(80):
        mid=(lo+hi)/2
        if determinant(mid)>0:lo=mid
        else:hi=mid
    need(30484975872<lo*10**10<hi*10**10<30484975873)
    print('escape exponent per m/(4R)',float(lo),'per m/R',float(lo/4))

if __name__=='__main__':
    prefix,block=words()
    print('incoming north relative to each word; right 7 straight 9 left 5')
    # Two direction changes and two distinct straight episodes.
    check_chain(prefix,block,[29,61,15,15,13,29])
    print('six contacts OK')
    rate()
    print('OK')
