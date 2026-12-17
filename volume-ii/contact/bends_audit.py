"""Check the small simplexes a second way, including four-heading rows.
The total length is evaluated from actual vertices, not by differences.
"""
from itertools import permutations,product
from collections import defaultdict,Counter
from pathlib import Path
import sys
from law import need

def crossings(poly):
    result=[]
    for i,(a,b) in enumerate(zip(poly,poly[1:])):
        hits=0
        for u,v in zip(poly[:i-1],poly[1:i]):
            if all(max(min(j,k),min(x,y))<=min(max(j,k),max(x,y))
                   for j,k,x,y in zip(a,b,u,v)):
                hits+=1
        result.append(hits)
    return result

def simplexes(d,transverse=False):
    L=d+1
    for w in permutations(range(1,L)):
        radii=tuple(t if i%2==0 else L-t for i,t in enumerate(w))
        if any(a+b>=L for a,b in zip(radii,radii[1:])):continue
        for signs in product([1,-1],repeat=d):
            def build(lengths,n):
                p=[(0,0)]
                for i,a in enumerate(lengths):
                    x,y=p[-1]
                    p.append((a*(signs[i-1] if i else 1),y) if i%2==0 else (x,a*signs[i-1]))
                x,y=p[-1]
                s=signs[-1] if d else 1
                p.append((x,s*(n-abs(x))) if d%2 else (s*(n-abs(y)),y))
                return p
            p=build(radii,L)
            hit=crossings(p)
            if max(hit)>int(transverse):continue
            dirs=[complex((x-u)>0,(y-v)>0)-complex((x-u)<0,(y-v)<0)
                  for (u,v),(x,y) in zip(p,p[1:])]
            weight=1
            for j,(c,e) in enumerate(zip(dirs,dirs[1:]),1):
                need(e/c in [1j,-1j]);t=7 if e/c==1j else 5
                if hit[j] and any(hit[:j]):t-=3
                weight*=t
            counts=[0]*L
            for k in range(L):
                poly=build([int(t>k) if i%2==0 else int(t<=k) for i,t in enumerate(w)],1)
                total=sum(abs(x-u)+abs(y-v) for (u,v),(x,y) in zip(poly,poly[1:]))
                need(total%2)
                counts[total//2]+=1
            yield (d,int(any(hit) if transverse else len(set(dirs))==4),*counts),weight

def main(path,last=7,transverse=False):
    data={}
    for line in Path(path).read_text(encoding='ascii').splitlines():
        if line.startswith('B '):
            d,flag,n,w,*h=map(int,line.split()[1:])
            if d<=last:
                key=(d,flag,*h);need(key not in data);data[key]=(n,w)
    am=Counter();mass=Counter()
    for d in range(last+1):
        total=0
        for key,q in simplexes(d,transverse):am[key]+=1;mass[key]+=q;total+=1
        print(d,total)
    need(data=={k:(n,mass[k]) for k,n in am.items()})
    print('all counts and weights agree, through',last)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--transverse',action='store_true')
    p.add_argument('--last',type=int,default=7)
    p.add_argument('table',type=Path,nargs='?')
    a=p.parse_args()
    path=a.table or Path(__file__).with_name('transverse.txt' if a.transverse else 'bends.txt')
    main(path,a.last,a.transverse)
