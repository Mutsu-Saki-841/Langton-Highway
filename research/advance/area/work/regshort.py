from shortblocks import *
from collections import defaultdict,Counter
from fractions import Fraction
from itertools import product
def data():
    f=set((P/'minimalshort.txt').read_text().split())
    return f
def makefold(patterns):
    # reduce initial states by terminal shared R
    if not patterns:return (),lambda b,h:()
    post=defaultdict(set)
    left=defaultdict(set)
    for x,y,z in patterns:
        post[z].add(y)
        left[y,z].add(x)
    # After reading z, loop C or one of y, then loop C or x
    initial=frozenset((z,z,0)for z in post)
    @lru_cache(None)
    def feed(b,h):
        new=set(initial)
        for w,z,k in h:
            if w[-1]!=b:continue
            if len(w)>1:new.add((w[:-1],z,k));continue
            if k==0:
                new.add((C,z,0))
                for y in post[z]:new.add((y,(y,z),1))
            elif k==1:
                new.add((C,z,1))
                for x in left[z]:new.add((x,None,2))
            else:return None
        return frozenset(new)
    return initial,feed
def reggraph(Forbidden,patterns):
    initial,feed=makefold(patterns)
    proper={w[i:] for w in Forbidden for i in range(1,len(w)+1)}|set().union(*[factors(W,k)for k in range(1,13)])|{''}
    bad=set(Forbidden)
    # literal memory and rolling regular state
    maxi=max(map(len,Forbidden),default=0)
    shadow=set()
    bans=tuple(bad)
    for w in proper:
        if w.startswith(bans):shadow.add(w)
    @lru_cache(None)
    def step(b,s):
        t=b+s
        while t not in proper:
            if t in bad:return None
            t=t[:-1]
        if t in bad or t in shadow:return None
        return t
    S=[];ids={};wi=[]
    def node(v):
        if v not in ids:ids[v]=len(S);S.append(v)
        return ids[v]
    for i in range(104):
        t='';h=initial
        for _ in range(50):
            old=t,h
            for b in reversed(W[i:]+W[:i]):
                t,h=step(b,t),feed(b,h)
                if t is None or h is None:raise ValueError("bad W",i)
            if (t,h)==old:break
        else:raise ValueError("no root",i)
        if (t,h)not in ids:wi.append(i);node((t,h))
    E=[]
    for s,h in S:
        out=[]
        for b in '01':
            t=step(b,s)
            if t is None:continue
            g=feed(b,h)
            if g is not None:out.append((node((t,g)),b))
        E.append(out)
    return [s for s,h in S],E,wi
def proof(G,k,p,q,budget=500):
    S,E,wi=G
    m=len(wi)
    n=len(S);cost=[q*int(v[:12]not in F[12])-p*int(v[:k]not in F[k])for v in S]
    labels=[None]*n;labels[:m]=[0]*m
    todo=deque(range(m));inside=set(todo)
    paths=[None]*n
    for i in range(m):paths[i]=(wi[i],None)
    bad=[];sol=[]
    def make(path):
        bits=[]
        while path[1]is not None:
            b,path=path;bits.append(b)
        w=''.join(bits);i=path[0];z=W[i:]+W[:i];s=w+z*7
        viol=conflict(s)
        if not viol:viol=conflict(w+z*(12+len(w)//8))
        if viol:
            bad.append((w,i,viol));return
        v=tuple(sum(s[t:t+l]not in F[l] for t in range(len(w)))for l in (9,10,11,12))
        sol.append((v,i,w))
    while todo and len(bad)<budget:
        i=todo.popleft();inside.remove(i)
        for j,b in E[i]:
            a=labels[i]+cost[j]
            if labels[j]is None or a>labels[j]:
                if a>0:
                    make((b,paths[i]));continue
                labels[j]=a;paths[j]=(b,paths[i])
                if j not in inside:todo.append(j);inside.add(j)
    return sorted(bad,key=lambda e:(len(e[0]),e[0],e[1])),sorted(set(sol),key=lambda e:(len(e[2]),e[2],e[1]))
def rawtest(z,pat):
    G=reggraph(z,pat)
    print('graph',len(z),len(pat),len(G[0]),flush=True)
    for k,p,q in [(10,16,5),(11,9,5)]:
        bad,sol=proof(G,k,p,q,20)
        print(k,len(bad),len(sol),flush=True)
        for w,i,v in bad[:6]:
            print('bad',len(w),i,parse(w),list(map(len,v[:4])),parse(v[0]))
        for val,i,w in sol[:2]:print('sol',val,i,parse(w))
def initial():
    ret=set()
    for p,q,r in product(('D','DB','DBB'),('D','DB','DBB','DBBB'),('D','BD')):
        x=M+expand(p);y=expand(q);z=expand(r)
        if any(replay(x+C*n+y+C*m+z)for n,m in product(range(8),repeat=2)):continue
        ret.add((x,y,z))
    return ret
if __name__=='__main__':rawtest(data(),initial())
