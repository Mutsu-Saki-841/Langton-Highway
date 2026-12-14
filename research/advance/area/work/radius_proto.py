import sys;sys.path.insert(0,'advance/area');import construct as c
from itertools import product
from collections import Counter
W=c.W
G=[(W*2)[i:i+21]for i in range(104)]
GI={s:i for i,s in enumerate(G)}
def add(A,pt):
 x,y=pt
 return (min(A[0],x),max(A[1],x),min(A[2],y),max(A[3],y))
def addbx(A,B):return (min(A[0],B[0]),max(A[1],B[1]),min(A[2],B[2]),max(A[3],B[3]))
def sp(A):return A[1]-A[0]+A[3]-A[2]
def rise(A,K):return max(0,K[0]-A[0])+max(0,A[1]-K[1])+max(0,K[2]-A[2])+max(0,A[3]-K[3])
def step(z,b):
 x,y,h=z;h=(h+1+2*b)%4
 return x+(h==1)-(h==3),y+(h==0)-(h==2),h
def poses():
 z=(0,0,0)
 for ch in W:
    yield z;z=step(z,int(ch))
R=list(poses())
def pos(j):
 k,t=divmod(j,104);x,y,h=R[t];return x-2*k,y+2*k,h
def init(z):return z[0],z[0],z[1],z[1]
def bbox(pts):
 x,y=zip(*pts)
 return min(x),max(x),min(y),max(y)
def trace(i,w,n):
 z=R[i];A=init(z);first={};after={}
 for k,b in enumerate(map(int,w)):
    p=z[:2]
    if p not in first:first[p]=b
    elif after[p]!=b:return None
    after[p]=1-b
    z=step(z,b)
    if k<n:A=add(A,z[:2])
 return first,A
def tags():
 out=[(i,g,0)for i,g in enumerate(G)]
 k=0
 while k<len(out):
    i,w,e=out[k];k+=1
    for bit in '01':
       u=w+bit
       if u[-21:] in GI:
          if e and trace(i,u,0):out.append((i,u,e))
       else:
          for b in '01':
             v=u+b
             if v[-21:] in GI and trace(i,v,0):out.append((i,v,e+1))
 return out
def tails():
 for i,w,e in tags():
    a=len(w)-21;g=w[-21:];z=(GI[g]+21)%104
    yield i,e,20,w+'10'[int(W[z])],a+21
    for b in range(2,20):
       for t in G:
          if g[b+1:]!=t[:20-b]:continue
          x=g[:b+1]+t
          if any(x[j:j+21]in GI for j in range(1,b+1)):continue
          yield i,e,b,w[:a+b+1]+t,a+b+1
def profiles(i,L):
 early=[];seen={};nearest={};A=init(R[i]);
 early.append((A,A))
 for l in range(1,L+1):
    p=pos(i-l)[:2];b=int(W[(i-l)%104])
    if p not in seen:nearest[p]=(l,b)
    seen[p]=b;A=add(A,p)
    early.append((A,bbox([p]+[z for z,b in seen.items()if b])))
 return early,nearest
def stats(L):
 from collections import defaultdict
 groups=defaultdict(list)
 for i,e,b,w,n in tails():
   q=trace(i,w,n)
   if q:groups[i].append((e,b,w,n,*q))
 print('valid',sum(map(len,groups.values())),len(groups),Counter(e for h in groups.values()for e,b,w,*_ in h))
 best={};ct=Counter();left=0;worst=None
 for i,grp in groups.items():
    early,nearest=profiles(i,L)
    for e,b,w,n,F,A in grp:
       lim=L
       relevant=[]
       for p,bit in F.items():
          l,z=nearest.get(p,(L+1,3))
          if bit==z:lim=min(lim,l-1)
          if bit:relevant.append((l,p))
       relevant.sort()
       curr=0;K=None
       for l in range(lim+1):
          while curr<len(relevant) and relevant[curr][0]<=l:curr+=1;K=None
          if curr<len(relevant) and K is None:K=bbox([p for _,p in relevant[curr:]])
          va,vk=early[l]
          k=vk if K is None else addbx(vk,K)
          r=rise(addbx(A,va),k)
          if r>best.get((e,b),[-1])[0]:best[e,b]=[r,i,l,n,w]
          if 2*r>e+b:ct[e,b]+=1
       if lim==L:
          left+=1
          x0,x1,y0,y1=bbox(F)
          if x1>early[L][0][1]-3 or y0<early[L][0][2]+3:
            worst=(i,e,b,w)
 print('violations',ct,'left',left,'worst',worst)
 for key,z in sorted(best.items()):
    print(key,z[:4],z[4] if 2*z[0]>sum(key) else '')
if __name__=='__main__':stats(450)
