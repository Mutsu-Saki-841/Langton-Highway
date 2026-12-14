"""Spatial seam and bit-plane checks for each of the 530 physical strips."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import gzip

from ledger import COPIES, RATES, SRC, Strip, require, strips

W = (b'1011000011011000011000011010000101111000010010000111'
     b'1010000100001111010000101100111100110000110010110110')


def canonical(z):
    return min(z[i:]+z[:i] for i in range(len(z)))


def language(r):
    copies=W*((r+103)//104+1)
    return {copies[j:j+r] for j in range(104)}


def path(w):
    x,y,dx,dy=0,0,0,1
    result=[]
    for a in w:
        result.append((x,y,dx,dy))
        dx,dy=(dy,-dx) if a==48 else (-dy,dx)
        x+=dx
        y+=dy
    result.append((x,y,dx,dy))
    return result


def direct(w,E):
    """End-to-end word checks with one big-integer bit per *start*."""
    wire=int(w[::-1],2)
    universe=(1<<E)-1
    state=[universe]*104
    exact=[]
    text=W+W
    for r in range(1,26):
        plane=(wire>>(r-1)) & universe
        bybit=(universe ^ plane,plane)
        union=0
        for p in range(104):
            state[p]&=bybit[text[p+r-1]-48]
            union|=state[p]
        exact.append(E-union.bit_count())
    require(exact[:4]==[0]*4)
    require(not (union>>(E-1)),'a 25-good run joins the infinite tail')
    left=union & ~(union<<1)
    right=union & ~(union>>1)
    spans=[]
    while right:
        i=left.bit_length()-1
        j=right.bit_length()-1
        require(0<=i<=j)
        spans.append((i,j+25-i))
        left ^=1<<i
        right^=1<<j
    require(not left)
    return exact[4:],spans


def charges(V):
    require(len(V)==116 and len(language(20))==104)
    vv=V+V
    step={}
    for r in range(5,26):
        yes=language(r)
        step[r]=sum(vv[i:i+r] not in yes for i in range(116))
    require(step[25]==116 and step[24]==115)
    return step


@dataclass(frozen=True)
class Row:
    a: Strip
    base: tuple[int,...]   # r=5..200
    extras: tuple[int,...] # fixed finite maximal matches of length >=25

    @property
    def offset(self):
        return self.a.E-self.a.length-1

    @property
    def plane(self):
        return 26*self.a.E-55*(self.a.length+1)

    @property
    def longest(self):
        return max(self.extras,default=0)

    def correction(self,r):
        return sum(l-r+1 for l in self.extras if l>=r)

    def value(self,r,k,step):
        require(r>=5 and k>=0)
        if r<=24:
            return self.base[r-5]+k*step[r]
        return min(self.a.E+220*k,self.offset+116*k+r)-self.correction(r)


def contacts(i,a,w,phase,V):
    """Check every marked crossing, including reverse arrivals.

    Each segment stores a phase in its own prescribed period and each crossing
    carries the preceding 24 bits. The same cell may be visited by BOTH
    directions. Events remain in chronological order within the strip.
    """
    E,s,t,u,v,c=a.E,a.s,a.t,a.u,a.v,a.c
    fail=lambda x:('geometry',i,x)
    require(len(w)==E+104 and 0<=phase<104 and w[E-1]!=W[(phase-1)%104],fail('onset'))
    require(t-s>500 and v-u>=232,fail('period margins'))
    for l,r,z in ((s,t,W),(u,v,V)):
        p=len(z)
        require((z+z).find(w[l:l+p])>=0 and w[l+p:r]==w[l:r-p],fail('rotation'))
    pos=path(w)
    levels=[-p[0]-p[1] for p in pos]
    require(levels[-1]<=levels[E] and pos[-1][2:]==pos[E][2:],fail('drift'))
    require(max(levels[:s]+levels[v:])<c and min(levels[t:u])>=c+4,fail('terminal sides'))
    require(0<s<t<u<v<E,fail('time ordering'))
    for j,(x,y) in enumerate(a.sites):
        require((-x-y>=c+4) if (j<3 or a.flag) else (-x-y<c),fail('seed partition'))
    visited={p[:2] for p in pos[:-1]}
    require(all(p in visited for p in a.sites),fail('unvisited site'))

    def tag(tick):
        if s<=tick<t:
            return 1,(tick-s)%104
        if u<=tick<v:
            return 3,(tick-u)%116
        raise ArithmeticError(fail(('unmarked incursion',tick)))

    def logs(d):
        return [j for j in range(1,E+1)
                if (levels[j-1]<d)!=(levels[j]<d)]

    first=logs(c)
    last=logs(c+4)
    require(len(first)==len(last)>0,fail('number of crossings'))
    for j,k in zip(first,last):
        require(tag(j)==tag(k) and tag(j-1)[0]==tag(k-1)[0]==tag(j)[0],fail('phase tag'))
        x,y,dx,dy=pos[j]
        require(pos[k]==(x-2,y-2,dx,dy),fail('crossing pose'))
        require(k-j==(104 if tag(j)[0]==1 else -116),fail('cycle step'))
        require(j>=24 and k>=24 and w[j-24:j]==w[k-24:k],fail('memory'))
    slab=[j for j in range(E) if c<=levels[j]<c+4]
    require(len(slab)==220,fail('slab count'))
    require(Counter(map(tag,slab))==
            Counter((z,n) for z,p in ((1,104),(3,116)) for n in range(p)),fail('phase census'))
    for j in slab:
        start,z=(s,W) if tag(j)[0]==1 else (u,V)
        require(j-start>=24 and w[j-24:j+1] in z+z,fail('local history'))
    one,two=({pos[j][:2] for j in slab if tag(j)[0]==side} for side in (1,3))
    return len(first),len(one),len(two),len(one&two)


def read_bands(folder,values):
    templates=strips()
    require(len(values)==len(templates))
    V=step=None
    shapes=Counter()
    result=[]
    with (folder/'words.txt').open('rb') as f:
        for i,(a,variants) in enumerate(zip(templates,values)):
            y=variants[0]
            require(y[0]==a.E and 0<=y[1]<104,('physical entry',i))
            w=f.readline().strip()+(W+W)[y[1]:y[1]+104]
            reported=list(map(int,f.readline().split()))
            if V is None:
                V=canonical(w[a.u:a.u+116])
                step=charges(V)
            shapes[contacts(i,a,w,y[1],V)]+=1
            costs,runs=direct(w,a.E)
            require(tuple(costs)==y[4:25],('bit-plane short counts',i))
            require((a.s,a.length) in runs,('long W match not maximal',i))
            runs.remove((a.s,a.length))
            extra=tuple(sorted((n for _,n in runs),reverse=True))
            require(extra==tuple(sorted((n for n in reported if n>=25),reverse=True)),
                    ('maximal matches',i))
            row=Row(a,y[4:],extra)
            require(row.longest==y[3] and y[2]==max(a.length,y[3]),('maxima',i))
            for k,v in zip(COPIES,variants,strict=True):
                require(v[:4]==(a.E+220*k,y[1],max(a.length+104*k,y[3]),y[3]),('translated data',i,k))
                for r in range(5,201):
                    require(v[r-1]==row.value(r,k,step),('formula',i,k,r))
            result.append(row)
    require(sum(shapes.values())==530)
    require(min(x.a.length for x in result)==3244)
    require(tuple(step.values())==RATES)
    ranks=[max(x.extras[j] for x in result) for j in range(6)]
    require(ranks==[3146,134,103,103,100,99])
    require(sum(x.longest>=200 for x in result)==27)
    require(max(x.longest for x in result if x.longest<200)==198)
    print('Seams (arrivals, outward sites, return sites, shared sites):',dict(shapes))
    print('Moved fourth cell:',sum(a.flag for a in templates),'stationary fourth:',
          sum(1-a.flag for a in templates))
    print('Entry sum',sum(a.E for a in templates),'period-116 least rotation',V.decode())
    print('Increments r=5..25:',list(step.values()))
    print('Largest non-designated match by rank, 1..6:',ranks)
    print('Verified moved seeds at copy counts',COPIES)
    published=[tuple(map(int,x.split())) for x in
               gzip.decompress((SRC/'ribbon-scores.txt.gz').read_bytes()).splitlines()]
    require(published==[x.base+(x.longest,) for x in result],'published strip profile')
    return result,step
