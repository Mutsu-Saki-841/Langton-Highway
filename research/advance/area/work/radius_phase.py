from radius_proto import *
from collections import defaultdict
def matrix(L=800,labels=(0,1,3,8,16,32,64),phase=False):
 groups=defaultdict(list)
 for i,e,b,w,n in tails():
   q=trace(i,w,n)
   if q:
       if b==20:
           groups[i].append((e,b,-1,w,n,*q))
       else:
           tx=GI[w[-21:]]
           for h,l in enumerate(labels):
               u=w+(W*6)[tx+21:tx+21+l]
               if h+1<len(labels) and labels[h+1]==l+1:
                   u+='10'[int(W[(tx+21+l)%104])]
               q2=trace(i,u,n)
               if q2:groups[i].append((e,b,(tx,h) if phase else h,w,n,*q2))
 short=defaultdict(int);long=defaultdict(int)
 for i,grp in groups.items():
    early,nearest=profiles(i,L)
    for e,b,target,w,n,F,A in grp:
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
          q0=next(r for r in range(len(labels)-1,-1,-1)if labels[r]<=l)
          key=(((i-l)%104,q0) if phase else q0),target,b+e
          V=short if b<20 else long
          V[key]=max(V[key],r)
 return short,long

def feasible(short,long,p,q,tail=True,arbitrary=True,out=False):
 limits=[0,1,2,2,2,3,4,4,4,4,4,5,5,5,5,5,5]
 penalty=max(q*cost-p*l for l,cost in enumerate(limits)) if arbitrary else 0
 E=defaultdict(lambda:-10**9)
 X={}
 for (i,j,b),z in short.items():
    if E[i,j]<q*z-p*b:E[i,j]=q*z-p*b;X[i,j]=(z,b)
 if tail:
    for (i,j,b),z in long.items():
       if E[i,-1]<q*z-p*b+penalty:E[i,-1]=q*z-p*b+penalty;X[i,-1]=(z,b)
    for a,b in list(E):
       E[-1,a]=0;X[-1,a]=(0,0)
 from collections import deque
 v=defaultdict(int);source={};depth=defaultdict(int);g=defaultdict(list)
 for (i,j),w in E.items():g[i].append((j,w));v[i]=v[j]=0
 q=deque(v);inside=set(q);fresh=None
 while q:
    i=q.popleft();inside.remove(i)
    for j,w in g[i]:
       if v[j]<v[i]+w:
         v[j]=v[i]+w;source[j]=i;depth[j]=depth[i]+1
         if depth[j]>len(v):fresh=j;break
         if j not in inside:q.appendleft(j);inside.add(j)
    if fresh is not None:break
 if fresh is None:return True
 if out:
   for _ in range(len(v)):fresh=source[fresh]
   j=fresh
   while True:
      i=source[j];print(i,j,*X[i,j],E[i,j]);j=i
      if j==fresh:break
 return False
if __name__=='__main__':
 short,long=matrix(720,labels=tuple(range(5))+(8,15,21,35,51,68),phase=True)
 print(len(short),len(long))
 for p,q in ((5,12),(2,5),(3,8),(1,3),(3,10),(1,4)):
    print(p,q,feasible(short,long,p,q,False,out=True))





