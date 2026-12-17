"""Independent arithmetic audit of the projected images.
Does not use intersect.cpp or simulate trajectories. Enumerates the
actual linear pieces in the released table. Fails closed outside that
special case (two unbounded generators or a relevant varying cutoff).
"""
from math import gcd
from pathlib import Path
from functools import lru_cache
from collections import Counter,defaultdict
import gzip,argparse
from minimum import Table,ROOT,REPO,need
@lru_cache(None)
def inverse(p,s):
    g=gcd(p,s);m=p//g
    return g,m,pow(s//g,-1,m)
def decode(line):
    word,*z=line.split()
    need(word==b'A')
    it=iter(map(int,z))
    leaf=next(it)
    def n(t):return tuple(next(it) for _ in range(t))
    base,sel=n(3),n(3);e=next(it);cost=n(3);g=n(3)
    fixed=n(next(it));growing=[]
    for _ in range(next(it)):
        size=next(it);rates=n(3)
        need(any(rates))
        growing.append(size)
    wheels=[n(next(it)) for _ in range(3)]
    need(next(it,None) is None and sum(x>0 for x in g)<=1,"multiple ring axes")
    return e,fixed,tuple(growing),sum(g),wheels[0]+wheels[1]+wheels[2]
def fees(v,x):
    return sum(max(0,h-x) for h in v)
def prices(lengths,offset,rows):
    # Raise d=r-21 at sorted widths. The linear intercept changes
    # by a whole length exactly as its slope drops by one.
    m=sorted(lengths,reverse=True)
    value=offset-sum(m)
    for d in rows:
        while m and m[-1]<=d:value+=m.pop()
        yield value+len(m)*d
def audit(tab,folder):
    expected=[defaultdict(dict) for _ in tab.targets]
    for i,(r,a,p) in enumerate(tab.targets):
        for h,d,*_ in tab.cases[i]:
            z=h%d if d else h
            need(z not in expected[i][d] and h>=0)
            expected[i][d][z]=h
    widths=defaultdict(list)
    for i,(r,a,p) in enumerate(tab.targets):widths[r-21].append((a,p,i))
    keys=sorted(widths)
    actual=[defaultdict(dict) for _ in tab.targets]
    total=Counter()
    for path in sorted(folder.glob("*.txt.gz")):
        lines=gzip.decompress(path.read_bytes()).splitlines()
        for l in lines[1:-1]:
            e,fixed,live,g,cyc=decode(l)
            total['forms']+=1
            if g:total['one unbounded direction']+=1
            if not g and e-fees(fixed,keys[-1])+sum(keys[-1]-w for w in live)<381637:continue
            h=min(live,default=keys[-1])
            for d,b,s in zip(keys,prices(fixed+live,e,keys),prices(cyc,g,keys),strict=True):
                if d>h:
                    need(not s and b+sum(d-u for u in live if u<d)<min(a for a,p,i in widths[d]),
                         "clipping requires a separate audit",path)
                    continue
                for a,p,i in widths[d]:
                    if s:
                        z,m,k=inverse(p,s)
                        if (a-b)%z:continue
                        x=((a-b)//z*k)%m
                        cost=b+x*s
                        step=s//z
                        v,err=divmod(cost-a,p)
                        need(not err)
                        if v<0:v%=step
                        mod=v%step
                    else:
                        v,err=divmod(b-a,p)
                        if err or v<0:continue
                        step=0;mod=v
                    total['intersections']+=1
                    m0=actual[i][step]
                    if mod not in m0 or v<m0[mod]:m0[mod]=v
    for k,v in enumerate(actual):
        simplified=defaultdict(dict)
        for d,a0 in v.items():
            smaller=[q for q in v if q and q!=d and d%q==0]
            for u,l in a0.items():
                if any(v[q].get(l%q,l+1)<=l for q in smaller):continue
                simplified[d][u]=l
                total['minimal rows']+=1
        need(simplified==expected[k],"arithmetic mismatch",k)
    print('checked all progression images',dict(total))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--advance',type=Path,default=REPO)
    p.add_argument('--table',type=Path,default=ROOT)
    p.add_argument('--forms',type=Path,default=ROOT/'forms')
    a=p.parse_args();tab=Table(a.advance,a.table)
    if not tab.complete:print("PARTIAL.")
    audit(tab,a.forms)
