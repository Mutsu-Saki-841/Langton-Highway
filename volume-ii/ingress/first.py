"""Verify a sharp two-seed guarantee and the seven two-seed escapes.
Coordinates are complex integers. At a requested record t the ant points east;
no point with x >= 0 has been read before t and all such sites are white.
"""
from collections import Counter
from pathlib import Path
import itertools
def need(ok,*why):
    if not ok:raise AssertionError(why)
def ahead(J,n):
    p=0;h=1;B=set();seen={};pts=[];bits=[];new=[]
    for i in range(n):
        if p not in seen:
            seen[p]=i
            if p.real<0:new.append(i)
            if i in J:
                need(p.real<0);B.add(p)
        else:need(i not in J)
        b=int(p in B)
        pts.append(p);bits.append(b)
        if b:B.remove(p);h*=1j
        else:B.add(p);h*=-1j
        p+=h
    return pts+[p],bits,new,{u:int(i in J) for u,i in seen.items()}
def backwards(site,depth):
    # Store the current board in known. Undo the preceding update at
    # p-h. The bit before the flip is forced, except at unknown sites.
    seen=0;best='';stack=[(0,1,site.copy(),'')]
    while stack:
        p,h,V,u=stack.pop()
        seen+=1
        if len(u)>len(best):best=u
        if len(u)==depth:break
        s=p-h
        if s.real>=0:continue
        was=[1-V[s]] if s in V else (0,1)
        for b in was:
            Z=V.copy();Z[s]=b
            stack.append((s,h*(-1j if b else 1j),Z,u+str(b)))
    return len(best),seen,best
def one_seed():
    head=ahead((),11)
    need(head[2]==[2,3,10] and backwards(head[3],3)[0]==2)
    for J in ((),(2,),(3,),(10,)):
        a=backwards(ahead(J,198)[3],39)
        print('one',J,'max past',a[0],'states',a[1])
        need(a[0]<39)
    need(a[0]==38)
    # For 197 future reads a backward path to arbitrarily far west.
    # The last 34 bits repeat (01)^17 in reverse chronological order.
    past='101111011110000101111000'+'01'*17
    X,bits,_,V=ahead((10,),197)
    p=0;h=1;points=[]
    for c in past:
        p-=h;points.append(p);b=int(c)
        need(p.real<0 and (p not in V or V[p]==1-b),'joint',p)
        V[p]=b;h*=(-1j if b else 1j)
    need(p==-19-17j and h==1 and all(q.real>=p.real for q in points+X[:-1]))
    print('197 witness reverse',past,'endpoint',p,h,'future',sum(v==1 for v in ahead((10,),197)[3].values()))
    # The next pair 01 goes west, south and recovers h=1.
    # Extra visits are strictly further west, so cannot conflict.
def options():
    for j in (2,3,10):
        _,_,extra,_=ahead((j,),198)
        for k in extra:
            if k>j:yield j,k
def records(P,values):
    front=-1;tt=[]
    for t,p in enumerate(P[:-1]):
        if p.real>front:front=p.real;tt.append(t)
    req=0;seen={};cost=[0]*len(values)
    for i in reversed(range(len(values))):
        req+=values[i]-seen.get(P[i],0)
        seen[P[i]]=values[i];cost[i]=req
    return max((cost[t],t) for t in tt)
def seven():
    H=10000;A=Counter();letters=0
    W='10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110'
    accepted=[]
    for j,k in options():
        P,bits,free,V=ahead((j,k),H)
        # Already at depth 198, a second seed is compulsory.
        length,n,u=backwards(V,160)
        A[length==160]+=1;letters+=n
        if length<160:continue
        accepted.append((j,k));c,t=records(P,bits)
        terminal=''.join(map(str,bits))
        if c<31:
            # A north-east or south-east escape whose future cannot
            # be disturbed from behind the fresh half-plane.
            found=False
            for i in range(H-311):
                if terminal[i:i+312]!=W*3:continue
                v=P[i+104]-P[i]
                if v.real!=2 or abs(v.imag)!=2:continue
                s=lambda p:p.real+(1 if v.imag>0 else -1)*p.imag
                if min(p.real for p in P[i+208:i+312])<0:continue
                if min(s(p) for p in P[i+208:i+312])<=max(s(p) for p in P[:i]):continue
                need(all(P[i+w]+v==P[i+104+w] for w in range(209)))
                found=True;print('fresh escape',k,i,v);break
            need(found)
        print('allowed',j,k,'site',P[k],'peak on new records',c,'at',t)
    print('pairs',dict(A),'reverse prefixes',letters)
    need(accepted==[(10,i) for i in [31,36,132,162,168,193,197]])
    need(sum(A.values())==len(set(options())))
if __name__=='__main__':
    one_seed()
    seven()

def threshold():
    survivors=[]
    for j,k in options():
        P,bits,_,V=ahead((j,k),829)
        need(V[P[k]] and int(P[k].real)<0)
        if records(P,bits)[0]>30:continue
        length,n,u=backwards(V,59)
        if length==59:survivors.append((j,k))
    print("829 at peak 30 with past 59",survivors)
    need(survivors==[(10,36),(10,132)])
    for j,k in survivors:
        # After 829 reads even the all-white continuation stays out
        # of the west half-plane through its fresh-tail certificate.
        P,bits,_,V=ahead((j,k),10000)
        need(min(p.real for p in P[829:])>=0)
    P,bits,_,V=ahead((10,30),828)
    n,c,u=backwards(V,160)
    need(n==160 and len([v for v in V.values() if v])==2)
    need(records(P,bits)==(30,592))
    Z,b,_,_=ahead((10,30),829)
    need(P==Z[:-1] and Z[-2] in P[:-1] and records(Z,b)==(31,592))
    need(bits[324:]!=bits[428:]+bits[-104:])
    print('828 witness reverse',u,'peak',records(P,bits),'next',records(Z,b))
if __name__=='__main__':threshold()

