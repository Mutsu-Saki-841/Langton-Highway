"""Sharp finite-prefix reconstruction examples. Standard library only."""
from collections import Counter
from itertools import permutations,product
from math import comb
from pathlib import Path
from functools import lru_cache
from bridges import W,simulate,need,path,certify,F,D
import argparse


@lru_cache(None)
def factors(r):
    ref=W*(2+r//104)
    return {ref[i:i+r]for i in range(104)}


def augment(w,a,n):return w+W[a:]+W*(1+n//104)
def profile(w,a,n):
    v=augment(w,a,n)
    return tuple(sum(v[i:i+r] not in factors(r)for i in range(len(w)))for r in range(1,n+1))
def deck(w,r,phase=None):
    # With a phase, also count factors which start before entry but
    # are not wholly contained in the pre-entry prefix.
    u=w if phase is None else augment(w,phase,r)
    stop=len(w)-r+1 if phase is None else len(w)
    return Counter(u[i:i+r] for i in range(stop))
def radius(S):return max(max(abs(x),abs(y))for x,y in S)
def stairs(e,j):
    need(e>=8 and j in (0,1))
    a=e//2-1+2*j;b=e-a
    w=('01'*e)[1-a%2:1-a%2+a]+('01'*e)[:b]
    p=21 if b%2==0 else 102
    h=1-a%2
    v,I,state=simulate(w,h)
    need(len(state)==e)
    need((F(v[a]),D(v[a]),v[a][2])==(a,a%2,1))
    need((F(v[-1]),D(v[-1]),v[-1][2])==(a-b%2,b+a%2,1+b%2))
    seed=certify(w,p,h)
    need(len(seed)==a//2+b//2+14)
    need(radius(seed)==(e+(a%2)+3*(b%2))//2+5)
    expected=(0,0,0,0,e//2-(1,2,3,1)[e%4],e-(2,3,3,2)[e%4],e)
    need(profile(w,p,7)==expected,(e,j,profile(w,p,7),expected))
    return w,p,seed


def small():
    # For e<=7 the pre-entry cells cannot lie in the tail neighbourhood
    # after eight periods. No incompatible board is excluded by a cutoff.
    for e in range(1,8):
        classes={};best=-1;witness=None;seen=0
        for a in range(104):
            t=(W+W)[a:a+104]
            for v in product('01',repeat=e-1):
                w=''.join(v)+str(1-int(t[-1]))
                try:simulate(w+t*8)
                except ValueError:continue
                field=certify(w,a)
                seen+=1
                f=profile(w,a,e+20)
                need(f[-1]==e)
                key=(a,len(field),radius(field),f)
                for r in range(e//2+1):
                    if key in classes and r>best:
                        witness=(classes[key],w,a,len(field),radius(field))
                        best=r
                    classes[key]=w
                    key=key+(tuple(sorted(deck(w,r+1).items())),)
        need(best+1==[0,0,0,0,2,3,4][e-1])
        print('e',e,'words with phase',seen,'threshold',best+1,'pair',witness)


def tail():
    for s,r,q,g in [(21,1,10,0),(102,2,14,0),(21,0,6,1)]:
        t=(W+W)[s:s+104];v,I,b=simulate(t*8,r)
        u=[D(p)if not g else F(p)for p in v]
        need(min(u)==0 and u[-1]==32 and max(u[:104])<=12)
        need(len(I)==14 and max(2*x for x,y in I)==q)
        need(certify('',s,r))
        print('tail',s,r,'range F',min(map(F,v[:104])),max(map(F,v[:104])),
               'D',min(map(D,v[:104])),max(map(D,v[:104])),
               'initial support box',[(min(z),max(z))for z in zip(*I)])
    need(all(any(w[i]==w[i+1]for i in range(d,12,2))for d in (0,1)for w in factors(13)))
    for e in range(8,128):
        X,Y=(stairs(e,i)for i in (0,1))
        w,p,I=X;u,a,J=Y;k=e//2
        need(w!=u and p==a and I!=J and len(I)==len(J)and radius(I)==radius(J))
        need(w[:k-1]==u[:k-1] and w[1-k:]==u[1-k:])
        for b in (None,p):need(deck(w,k,b)==deck(u,k,b))
        need(deck(w,k+1,p)!=deck(u,k+1,p))
        if e<25:need(all(deck(w,j)==deck(u,j)for j in range(1,k+1)))
    print('e 8..127: stairs, equal internal and crossing counts, separation at k+1 OK')


def pair(code,odd=0):
    """A string over UV determines an alternating east/vertical walk."""
    need(set(code)<={'U','V'} and code.endswith('U'*3) and odd in (0,1))
    w='0'*odd+''.join('01' if c=='U' else '10' for c in code)
    field=certify(w,21,1-odd)
    need((len(field),radius(field))==(len(code)+14,len(code)+odd+5))
    need(profile(w,21,13)[-1]==len(w))
    return w


def examples():
    for a in product('UV',repeat=6):
        for o in (0,1):pair(''.join(a)+'UUU',o)
    for o in (0,1):
        k=20;d=k//2;L=7
        tags=['VVVV','VUVV','VUVUV']
        seen=set();z=None
        for p,q,r in product(range(L+1),repeat=3):
            if p+q+r>L:continue
            for a,b,c in permutations(tags):
                code='U'*(d+p)+a+'U'*(d+q)+b+'U'*(d+r)+c+'U'*(d+L-p-q-r)
                w=pair(code,o)
                key=(w[:k-1],w[1-k:],deck(w,k),deck(w,k,21),profile(w,21,13))
                if z is None:z=key
                need(key==z)
                need(w not in seen)
                seen.add(w)
        need(len(seen)==6*comb(L+3,3))
        print('tags, entry',len(w),'k',k,'distinct',len(seen))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--entry',type=int,help='generate the two staircases at the given e>=8')
    p.add_argument('--out',type=Path,help='output directory for normalized seeds')
    a=p.parse_args()
    if a.entry is None:tail();small();examples()
    else:
        e=a.entry
        for j in (0,1):
            w,b,I=stairs(e,j)
            print('e',e,'floor(e/2)',e//2,'phase',b,'mass',len(I),'radius',radius(I),'profile through 7',profile(w,b,7))
            if e<=160:print(w)
            if a.out:
                a.out.mkdir(parents=True,exist_ok=True)
                (a.out/f'stairs-{e}-{j}.txt').write_text(''.join('%d %d\n'%t for t in sorted(I)),encoding='ascii',newline='\n')
    print('PASS')
