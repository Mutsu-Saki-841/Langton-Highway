"""Exact upper envelope of first highway-entry times, over all three
contacts in the Chebyshev ball. Uses a geometric filter, affine charts,
a finite monotone search, and a proved analytic tail. No floating point.
"""
from collections import Counter
from functools import lru_cache
from fractions import Fraction as F
import hashlib,argparse,gzip,math
from pathlib import Path
import sections,maximal
from sections import f,need,ROOT
from maximal import radii,solve
from project import REPO
G0=(-399,-380,-378,-389,-21,38)
def alpha(r):
    return 504386+33580*((r-399)//46) if r>=399 else 0
def champ(r):
    x=2*23*((r-399)//46)
    return tuple(v-x if j<4 else v for j,v in enumerate(G0))
ZERO=(0,0,0)
def placed(seed,axes,v):
    return f.grow(seed,axes,v)
def envelope(a):
    """An event at r means it remains attainable for every radius >=r.
    For equality we keep all distinct attaining seeds, modulo a free
    zero-gain axis. The latter is harmless for the value and for strict
    exclusion in the tail. We never infer uniqueness at a small radius
    by counting these representatives."""
    a.exe=None;a.bank=a.archive
    if not a.partial:
        count=0
        for k,n in sections.families.items():
            for i in range(n):
                for part in ('deferred','extra','main'):
                    v=sections.task(a,k,i,part)
                    need(v is not None)
                    count+=v['jobs']
        need(count==len(list(a.directory.glob('*.txt.gz'))))
    maximal.second(a)
    hi=a.cap;need(hi>=399)
    # A feasible lower bound read only from independently replayed cases.
    low=[0]*(hi+1)
    for r,e in [(1,41982),(2,49695),(3,85742),(4,117521),(7,185768),
                (46,354577),(170,410222),(237,619472)]:
        low[r]=e
    for r in range(1,hi+1):
        low[r]=max(low[r],low[r-1],alpha(r),
            715594+832*((r-444)//2) if r>=444 else 0,
            191129+20856*((r-341)//36) if r>=341 else 0)
    records=[{} for _ in low];inc=[0]*(hi+1)
    totals=Counter();tail={};other=F()
    # For positive parameters replacing real slopes by integer ceilings is
    # safe and gives inexpensive suffix tables. Initial radii are retained.
    @lru_cache(None)
    def sky(c):
        sky=[v-r*c for r,v in enumerate(low)]
        for r in reversed(range(hi)):sky[r]=min(sky[r],sky[r+1])
        return sky
    def visit(seed,p,ax,e,d,item):
        nonlocal other
        radii0=radii(seed)
        r0=max(radii0)
        need(r0>0)
        jx=tuple(i for i in range(d) if p.de[i])
        # Each retained step moves every member of its mask strictly
        # outwards in a diagonal coordinate and never changes its sign.
        for a0,m,q in ax:
            need(0<m<8 and q>0)
            for j in range(3):
                if not (m>>j&1):continue
                x,y=seed[2*j:2*j+2]
                need((x+(y if abs(a0)==1 else -y))*a0>0)
        goal=seed==G0 and ax==((-1,3,23),) and e==504386 and p.de==(33580,0,0)
        if goal:
            totals['champion']+=1
            return
        slope=maximal.rate(p.de,ax)
        # Upper bound e + slope*(R-h0); when only one coordinate
        # varies we can use the largest base radius in its whole mask.
        need(slope<=730,item,seed,p,slope)
        h0=min((radii0[j] for j in range(3) if any(ax[i][1]>>j&1 for i in jx)),default=0)
        if len(jx)==1:
            h0=max(radii0[j] for j in range(3) if ax[jx[0]][1]>>j&1)
        t=slope.numerator;u=slope.denominator
        limiting=e*u-h0*t
        if slope==730:
            need(limiting<180266,item,h0,e,slope)
            totals['same slope']+=1
            if r0>=399:return
        else:
            other=max(other,slope)
            tail[slope]=max(limiting,tail.get(slope,limiting))
        if r0>hi:return
        delta=[0,0,0]
        def search(e,h,tasks):
            rho=max(h)
            if not tasks:
                if e<low[rho] or e<inc[rho]:return
                dx=tuple(delta)
                z=placed(seed,ax,dx[:d])
                need(radii(z)==h and e==p.entry+f.dot(dx,p.de))
                if e>inc[rho]:inc[rho]=e;records[rho].clear()
                records[rho][z]=(item,dx)
                return
            u=min(h[j] for j in range(3) if any(ax[i][1]>>j&1 for i in tasks))
            cap=math.ceil(solve(tuple((p.de[i],ax[i][1],ax[i][2]) for i in tasks)))
            if e-cap*u<sky(cap)[rho]:return
            i=tasks[0];tail0=tasks[1:];_,m,q=ax[i]
            end=(hi-max(h[j] for j in range(3) if m>>j&1))//(2*q)
            # Above cutoff the elementary linear comparison loses
            # against alpha for all larger R. Use a weak denominator
            # if a rounded slope equals 730.
            if slope==730:
                end=min(end,(398-max(h[j] for j in range(3) if m>>j&1))//(2*q))
            elif cap<730:
                cut=(e-cap*u-180266)//(730-cap)
                upper=min(hi,max(398,cut))
                end=min(end,(upper-max(h[j] for j in range(3) if m>>j&1))//(2*q))
            if end<0:return
            totals['rays'+str(len(tasks))]+=1
            gains=tuple(2*q*((m>>j)&1) for j in range(3))
            for n in range(end+1):
                delta[i]=n
                new=tuple(x+n*y for x,y in zip(h,gains))
                search(e+n*p.de[i],new,tail0)
            delta[i]=0
        search(e,radii0,tuple(sorted(jx,key=lambda i:-ax[i][2])))
    for path in sorted(a.directory.glob('*.txt.gz')):
        kind,x,k=path.name.split('.')[0].split('-')
        rows=gzip.decompress(path.read_bytes()).splitlines()
        v=sections.leaves(a,kind,int(x),k)
        need(rows[0]+b'\n'==sections.auth(v)[1])
        loc=[f.location(r) for r in v]
        for n,row in enumerate(rows[1:-1]):
            if not row.startswith(b'P '):continue
            p=sections.parse(row.decode("ascii"))
            l=loc[p.leaf]
            seed=f.sample(l,p,ZERO)
            totals['charts']+=1;totals['d'+str(sum(int(w>0) for w in p.de))]+=1
            visit(seed,p,l.axes,p.entry,len(l.axes),(path.name.split('.')[0],n))
    need(totals['champion']==1)
    print('counts',dict(totals),'other slope <=',other)
    # 504386-730*444 = 180266. Compare every other class.
    need(alpha(444)-730*444==180266)
    cutoff=max(399,1+max(math.floor((F(b,u.denominator)-180266)/(730-u)) for u,b in tail.items()))
    print('analytic tail from',cutoff,'search cap',hi)
    need(cutoff<=hi,'increase --cap')
    # Include every *nonretained* case by a strict smaller upper bound.
    need(381636+416*237<619472 and 381636+416*443<619472)
    need(381636+416*445<715594)
    pair=(ROOT/'pairs.txt').read_text('ascii').splitlines()
    pair=[s for s in pair if s]
    need(len(pair)==47 and pair[-1]=='total 1 1695 1519945 29863687676')
    prev=0;best=0;witnesses={};output=[];last=398;bad=398
    tmax=0;arg=0;coincide=[]
    for r in range(1,hi+1):
        if inc[r]>best:witnesses={};best=inc[r]
        if inc[r]==best:witnesses.update(records[r])
        value=max(best,alpha(r))
        if value<low[r]:
            need(a.partial,'missing lower bound',r,value,low[r])
            best=value=low[r];witnesses={}
        if value-730*r>tmax:tmax=value-730*r;arg=r
        if r>=399:
            if best>alpha(r):last=r
            if best>=alpha(r):bad=r
        if not a.partial:
            if r<=45:
                t=pair[r].split();need(t[0]=='R' and int(t[1])==r and int(t[2])<value,r,value,t)
            else:need(267793+260*r<value,r,value)
        if value!=prev:
            prev=value
            if value==alpha(r):z=champ(r);source=('champion',0);inc0=((r-399)//46,0,0)
            elif witnesses:
                z=min(witnesses);source,inc0=witnesses[z]
            else:z=(0,)*6;source=('interim',0);inc0=ZERO
            if z!=(0,)*6:need(max(radii(z))==r,r,z)
            output.append((r,value,*z,*source,*inc0))
        if len(witnesses)>1 and value==best:coincide.append(r)
    print('sharp intercept',tmax,'at R',arg)
    print('last bigger',last,'last >=',bad,'coincidence count',len(coincide))
    need(bad<hi)
    table=[u for u in output if u[0]<=bad]
    print('strict tail from',bad+1,'steps through the last exception',len(table))
    if a.partial:
        print('PARTIAL. Missing ranges can appear as interim entries.')
        need(not a.out or a.out.resolve().parent!=ROOT)
    else:need(all(v[8]!='interim' for v in table))
    if a.out:
        raw=''.join(' '.join(map(str,u))+'\n' for u in table)
        a.out.write_bytes(raw.encode('ascii'))
        print('row digest',hashlib.sha256(raw.encode()).hexdigest())
def main():
    p=argparse.ArgumentParser(description=__doc__);sections.arguments(p)
    p.add_argument('--cap',type=int,default=12500)
    p.add_argument('--advance',type=Path,default=REPO)
    p.add_argument('--out',type=Path)
    a=p.parse_args();envelope(a)
if __name__=='__main__':main()
