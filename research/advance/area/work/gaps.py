import sys;sys.path.insert(0,'advance/area');import construct as c
from itertools import product
W=c.W
road=W*11
G=[road[i:i+21] for i in range(104)]
def add(A,x,y):
 return min(A[0],x),max(A[1],x),min(A[2],y),max(A[3],y)
def sp(A):return A[1]-A[0]+A[3]-A[2]
def weight(w,L):
 x=y=0;h=0;seen={};A=K=(0,0,0,0)
 for i,ch in enumerate(w):
    k=x,y
    b=int(ch)
    if k in seen and b==seen[k]:return None
    elif k not in seen and b:K=add(K,x,y)
    seen[k]=b
    h=(h+1+2*b)%4
    x+=(h==1)-(h==3);y+=(h==0)-(h==2)
    if i<L:A=add(A,x,y)
 return sp(add(add(K,*A[0::2]),*A[1::2]))-sp(K)
for b in range(1,21):
 cases=[]
 for i,a in enumerate(G):
    for j,d in enumerate(G):
       if a[b+1:]!=d[:20-b]:continue
       s=a[:b+1]+d
       if any(s[k:k+21] in G for k in range(1,b+1)):continue
       z=weight(s,b+1)
       if z is None:continue
       cases.append((z,i,j,1))
       for g in range(2,60):
           t=road[832+i-g+1:832+i]+s
           z=weight(t,b+g)
           if z is None:break
           cases.append((z,i,j,g))
 print(b,len(cases),max(cases,default=()),sorted(set(x[1]for x in cases))[:7],flush=True)

