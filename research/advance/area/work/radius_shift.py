from radius_proto import *
from collections import defaultdict
def matrix(L=800,s=0):
 groups=defaultdict(list)
 for i,e,b,w,n in tails():
   q=trace(i,w,n+s if b<20 else n)
   if q:groups[i].append((e,b,w,n,*q))
 short=defaultdict(int);long=defaultdict(int)
 for i,grp in groups.items():
    early,nearest=profiles(i,L)
    prefix=[bbox([pos(i-l+k)[:2]for k in range(s+1)]) for l in range(L+1)]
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
          if s:
             oldpath=va
             if l<s:
                oldpath=addbx(oldpath,trace(i,w,s-l)[1])
             elif l>=s:oldpath=prefix[l]
             k=addbx(k,oldpath)
          r=rise(addbx(A,va),k)
          key=(i-l)%104,GI[w[-21:]] if b<20 else -1,b+e
          V=short if b<20 else long
          V[key]=max(V[key],r)
 return short,long
def feasible(short,long,p,q,blank=None,out=False):
 limits=[0,1,2,2,2,3,4,4,4,4,4,5,5,5,5,5,5]
 penalty=max(q*cost-p*l for l,cost in enumerate(limits)) if blank is None else blank
 if out:print('penalty',penalty)
 E=defaultdict(lambda:-10**9)
 X={}
 for (i,j,b),z in short.items():
    if E[i,j]<q*z-p*b:E[i,j]=q*z-p*b;X[i,j]=(z,b)
 for (i,j,b),z in long.items():
    if E[i,104]<q*z-p*b+penalty:E[i,104]=q*z-p*b+penalty;X[i,104]=(z,b)
 for a in range(104):E[104,a]=0;X[104,a]=(0,0)
 v=[0]*105;source=[None]*105
 for _ in range(106):
    fresh=None
    for (i,j),w in E.items():
       if v[j]<v[i]+w:v[j]=v[i]+w;fresh=j;source[j]=i
    if fresh is None:
       if out:print('maxH',max(v),v)
       return True
 if out:
   for _ in range(105):fresh=source[fresh]
   j=fresh
   while True:
      i=source[j];print(i,j,*X[i,j],E[i,j]);j=i
      if j==fresh:break
 return False
if __name__=='__main__':
  from fractions import Fraction
  for s in range(0,22):
    short,long=matrix(480,s)
    p,q=max((Fraction(z,b) for (i,j,b),z in short.items())).as_integer_ratio()
    top=max((Fraction(z,b) for (i,j,b),z in long.items()))
    print(s,p/q,float(top),sorted(set((b,z)for (i,j,b),z in long.items()if z>=7)),flush=True)

