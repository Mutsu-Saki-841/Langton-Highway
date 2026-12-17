"""Sharp linear slope and exact eventual radius formula for the latest
three-contact highway entry. Full exclusions require the complete catalogues.
"""
import argparse,hashlib,math,gzip
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
from functools import lru_cache
from project import f,need,options,ROOT,paths
ZERO=(0,0,0)
def radii(s):return tuple(max(abs(x),abs(y)) for x,y in zip(s[::2],s[1::2]))
def rate(gains,axes):
    return solve(tuple((gains[i],m,d) for i,(a,m,d) in enumerate(axes) if gains[i]))
@lru_cache(None)
def solve(data):
    # normalized increase in the Chebyshev radius
    n=len(data);result=F(0)
    for b in range(1,1<<n):
        price=F();mask=0
        for i,(w,m,d) in enumerate(data):
            if b>>i&1:
                if mask&m:break
                mask|=m;price+=F(w,2*d)
        else:result=max(result,price)
    if n==3 and not(data[0][1]&data[1][1]&data[2][1]):
        result=max(result,sum(F(w,4*d) for w,m,d in data))
    return result
def groups(a,least=430):
    a.archive=a.bank;a.bin=None
    for path in paths(a):
        content=gzip.decompress(path.read_bytes()).decode('ascii').splitlines()
        sums=list(map(int,content[-1].split()[1:]))
        if sums[-2]<least*4*sums[-1]:continue
        name=path.name.split('.')[0]
        kind,i,side=name.split('-')
        leaves=f.leaves(a,kind,int(i),side)
        need(content[0]=='input '+hashlib.sha256(''.join(leaves).encode('ascii')).hexdigest(),name)
        matches=[]
        for j,s in enumerate(content[1:-1]):
            p=f.parse(s)
            record=leaves[p.leaf]
            label=f.location(record)
            val=rate(p.de,label.axes)
            if val>=least:
                matches.append((val,j,p,label,record))
        need(matches and 4*max(t[0] for t in matches)==F(sums[-2],sums[-1]),name,'slope')
        yield name,matches
def second(a):
    rows=[tuple(map(int,l.split()[1:])) for l in (a.advance/'pair'/'census.txt').read_text(encoding='ascii').splitlines() if l.startswith('G ')]
    need(len(rows)==144757 and max(u for m,u,x,y,t in rows)==267793 and
         max(x+y for m,u,x,y,t in rows)==5,'old two-contact bound')
def global_bound(a):
    # Intercept for charts eliminated before or during the second pass.
    # Near/point certificates, raw T, and archived charts are separate.
    top=267793
    for k,n in f.families.items():
        for i in range(n):
            src=a.source/k/f'{i:04d}.txt'
            if a.partial and not src.exists():continue
            _,_,_,h,_,_,_=f.complete.audit_shard(k,i,src)
            top=max(h,top)
    for path in paths(a):
        top=max(top,int(gzip.decompress(path.read_bytes()).splitlines()[-1].split()[-3]))
    return top
def main():
    p=argparse.ArgumentParser(description=__doc__);options(p)
    a=p.parse_args()
    if not a.partial:
        a.family=a.part=a.exe=a.bin=None
        count=0
        for v in f.config(a):
            result=f.resolve(a,*v)
            need(result is not None,v)
            count+=int(result[0]['leaves']>0)
        need(count==len(paths(a)),'incomplete')
    second(a)
    bound=global_bound(a)
    slopes=Counter();top=F(430);winners=[]
    for name,items in groups(a):
        for val,j,h,label,row in items:
            need(h.entry<=bound)
            slopes[val]+=1
            if val>top:winners=[];top=val
            if val==top:winners.append((name,j,h,label,row))
    print('intercept bound',bound,'observed slopes >=430',sum(slopes.values()))
    print('top slopes with multiplicity',', '.join(f'{v} ({n})' for v,n in sorted(slopes.items(),reverse=True)[:12]))
    if a.partial:print('PARTIAL. Only the displayed families are guaranteed, not their optimality.')
    if not winners:return
    need(top>430)
    alternative=max([F(430)]+[s for s in slopes if s<top])
    period=1;cases=[]
    for name,j,u,b,row in winners:
        initial=f.sample(b,u,ZERO)
        print('winner',name,j,'source',row.strip())
        print('sites',initial,'radii',radii(initial),'E',u.entry,
              'base',u.base,'entry increments',u.de,'nonstandard increments',u.grad)
        if sum(bool(k) for k in u.de)!=1:
            print('multidimensional optimum requires a separate residue calculation')
            return
        i=next(i for i in range(3) if u.de[i])
        a0,mask,q=b.axes[i]
        smallest=max(radii(initial)[j] for j in range(3) if mask>>j&1)
        req=max(radii(initial))
        one=tuple(int(i==j) for j in range(3))
        second_point=f.sample(b,u,one)
        need(radii(second_point)==tuple(z+2*q*((mask>>j)&1) for j,z in enumerate(radii(initial))))
        increment=u.de[i]
        need(F(increment,2*q)==top)
        period=math.lcm(period,2*q)
        cases.append((req,smallest,2*q,increment,u.entry))
    def maximum(r):
        return max(b+e*((r-y)//step) for req,y,step,e,b in cases if req<=r)
    start=max(t[0] for t in cases)
    need(period<1000000)
    low=min(maximum(r)-top*r for r in range(start,start+period))
    cutoff=max(start,1+math.floor((bound-low)/(top-alternative)))
    need(maximum(cutoff)>bound+alternative*cutoff)
    print('runner-up cap',alternative,'period',period,'lower intercept',low,'sufficient threshold',cutoff)
    print('formula max of',cases,'= max(E + gain*floor((R-pivot)/step))')
    print('threshold value',maximum(cutoff),'increment',int(top*period))
    if not a.partial:print('ALL slopes compared.')
if __name__=='__main__':main()
