from short import *
from functools import lru_cache
from collections import deque
from pathlib import Path
P=Path(__file__).resolve().parent
def conflict(s):
 x=y=h=0;seen={};f=[]
 for i,b in enumerate(s):
    if (x,y) in seen:
       j=seen[x,y]
       if s[j]==b:f.append(s[j:i+1])
    seen[x,y]=i
    h=(h+1-2*int(b))%4
    dx,dy=DIRECTIONS[h];x+=dx;y+=dy
 return sorted(set(f),key=lambda z:(len(z),z))
def graph(Forbidden):
 proper={w[i:] for w in Forbidden for i in range(1,len(w)+1)}|set().union(*[factors(W,k)for k in range(1,13)])|{''}
 bad=tuple(Forbidden)
 @lru_cache(None)
 def step(b,s):
    t=b+s
    if t.startswith(bad):return None
    while t not in proper:
        if t in Forbidden:return None
        t=t[:-1]
    if t in Forbidden:return None
    return t
 S=[]
 for i in range(104):
    x=(W*8)[i:];t=''
    for b in reversed(x):t=step(b,t);assert t is not None
    if t not in S:S.append(t)
 roots=len(S);ids={s:i for i,s in enumerate(S)};E=[]
 wi=[next(i for i in range(104)if (W*8)[i:].startswith(t))for t in S]
 for s in S:
    out=[]
    for b in '01':
        t=step(b,s)
        if t is None: continue
        if t not in ids:ids[t]=len(S);S.append(t)
        out.append((ids[t],b))
    E.append(out)
 return S,E,wi
def probe(G,k,r,p,q,strict=False):
 S,E,wi=G
 m=len(wi)
 n=len(S);cost=[q*int(v[:r]not in F[r])-p*int(v[:k]not in F[k])for v in S]
 labels=[None]*n;labels[:m]=[0]*m
 todo=deque(range(m));inside=set(todo)
 paths=[None]*n
 for i in range(m):paths[i]=(wi[i],None)
 learned=set();sol=[]
 def make(path):
    bits=[]
    while path[1]is not None:
        b,path=path;bits.append(b)
    w=''.join(bits);i=path[0];z=W[i:]+W[:i];s=w+z*12
    viol=conflict(s)
    if viol:
        learned.update(viol[:4]);return
    v=tuple(sum(s[t:t+l]not in F[l] for t in range(len(w)))for l in (10,11,12))
    sol.append((v,i,w))
 while todo:
    i=todo.popleft();inside.remove(i)
    for j,b in E[i]:
        a=labels[i]+cost[j]
        if labels[j]is None or a>labels[j]:
           if a>0 or(strict and a==0 and cost[j]>0):
              make((b,paths[i]));continue
           labels[j]=a;paths[j]=(b,paths[i])
           if j not in inside:todo.append(j);inside.add(j)
 return learned,sorted(set(sol),key=lambda a:(len(a[2]),a[2],a[1]))
def run(Forbidden,cmds,save='shortF',mx=100):
 for i in range(mx):
    G=graph(Forbidden)
    learned=set();sols={}
    for cmd in cmds:
        f,sol=probe(G,*cmd)
        if f&Forbidden:
            print("internal error",f&Forbidden);raise SystemExit
        learned.update(f)
        if sol:sols[cmd]=sol
    print(i,len(Forbidden),max(map(len,Forbidden),default=0),len(G[0]),len(learned),{c:len(d)for c,d in sols.items()},flush=True)
    if not learned:
        for cmd,sol in sols.items():
            print(cmd,sol[0],flush=True)
        break
    Forbidden.update(learned)
    (P/(save+'.txt')).write_text('\n'.join(sorted(Forbidden,key=lambda s:(len(s),s))))
 return Forbidden,sols
if __name__=='__main__':
 F0=set()
 run(F0,[(10,11,2,1,True),(10,12,3,1,True),(11,12,3,2,True)])
