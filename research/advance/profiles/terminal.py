"""All distinct full profiles at fixed E with no 9-defect.
Backward closure here is only for starts with finite E. The physical
realization of all graph paths is checked by ../entry/entry.py.
"""
import sys
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
from ports import W,replay,need
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'entry'))
import entry

def closure():
    # Separate implementation of local feasibility in F,D coordinates.
    ok={ (W*2)[i:i+9] for i in range(104)}
    seeds={(W*3)[i:i+149]for i in range(104)}
    todo=list(seeds)
    adj={s:[]for s in seeds}
    for v in todo:
        for a in '01':
            w=a+v
            if w[:9]not in ok:continue
            try:replay(w)
            except ValueError:continue
            u=w[:149]
            if u not in adj:adj[u]=[];todo.append(u)
            adj[u].append(v)
    need(len(adj)==925 and sum(map(len,adj.values()))==932)
    need(seeds==entry.STANDARD)
    ref=entry.basin()
    need({k:set(v)for k,v in adj.items()}=={k:set(v) for k,v in ref.items()})
    return adj

def add(a,b):return tuple(x+y for x,y in zip(a,b))

@lru_cache(None)
def compute():
    adj=closure()
    L={u:next(i-1 for i in range(1,150)if u[:i]not in W*3)
       for u in adj if u not in entry.STANDARD}
    need(set(L.values())==set(range(12,74)))
    unit={u:tuple(int(i==L[u])for i in range(12,74))for u in L}
    circ=Counter(L[u]for u in entry.AXIAL)
    cycle=tuple(circ[i]for i in range(12,74))
    need(sum(cycle)==24)
    v={u:{(0,)*62}for u in entry.STANDARD}
    profiles=[];seen=[]
    for e in range(163):
        S=set().union(*v.values())
        profiles.append(S)
        need(all(sum(x)==e for x in S))
        if e==162:
            need({u:{add(x,cycle)for x in h}for u,h in seen[138].items()}==v)
            break
        seen.append(v)
        v={u:{add(x,unit[u]) for z in nbrs for x in v.get(z,())}
           for u,nbrs in adj.items() if u in L and any(z in v for z in nbrs)}
    counts=list(map(len,profiles))
    a=1+max(i for i in range(138) if counts[i]!=counts[i+24])
    b=1+max(i for i in range(138) if {add(x,cycle)for x in profiles[i]}!=profiles[i+24])
    need(len(counts)==163 and max(counts)==8)
    need(all(counts[b+i]==counts[b+(i+24)%24]for i in range(len(counts)-b)))
    need(all(any(counts[80+i]!=counts[80+i+r]for i in range(24))for r in range(1,24)))
    return profiles,cycle,a,b

def solve(e):
    need(e>=0)
    seq,c,_,b=compute()
    q=max(0,(e-b)//24)
    return sorted(add(h,tuple(x*q for x in c))for h in seq[e-24*q])

def N(h,r):
    need(r>=1)
    return sum(h[:max(0,r-12)])

if __name__=='__main__':
    table,c,a,b=compute()
    print('onsets counts, full sets',a,b)
    print('counts before onset',*[len(s)for s in table[:a]])
    print('cycle from onset',*[len(s)for s in table[a:a+24]])
    print('cycle by residues',*[len(s)for s in table[96:120]])
    print('increment of longest-match histogram',[(i+12,x)for i,x in enumerate(c)if x])
    for e in map(int,sys.argv[1:]):
        f=solve(e)
        print(e,len(f),'profiles. Nonzero multiplicities by match length')
        for h in f:print(' '.join(f'{i+12}x{v}' for i,v in enumerate(h)if v))
    print('PASS')
