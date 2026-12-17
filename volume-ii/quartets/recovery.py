"""Discriminate the four asymptotic spectrum directions.
Test the sharpness of two counters by constructing populations with
the same exact N9 but different N5, or conversely.
"""
from pathlib import Path
from fractions import Fraction as F
from math import gcd
import sys,subprocess
import powers,run,patch
from run import need,ROOT
W=powers.W
def pure(points,E):
    black=set(zip(points[::2],points[1::2],strict=True))
    unseen=black.copy()
    need(len(black)==4)
    x=y=0;h=0;word=bytearray()
    a=(0,1,0,-1);b=(1,0,-1,0)
    for i in range(E+416):
        pt=x,y
        z=pt in black
        word.append(48+z)
        if z:
            black.remove(pt)
            unseen.discard(pt)
        else:black.add(pt)
        h=(h+1+2*z)&3
        x+=a[h];y+=b[h]
    need(not unseen)
    i=(W*2).find(word[E:E+104])
    need(i>=0 and word[E:]==(W*5)[i:i+416] and word[E-1]!=W[i-1])
    def count(n):
        good={bytes((W*2)[i:i+n]) for i in range(104)}
        v=bytes(word)
        return sum(v[j:j+n] not in good for j in range(E))
    return count(5),count(9)
def base(h,num,cap,de,seed,charges,exe=None,quick=False):
    line=(ROOT/'residues.txt').read_bytes().splitlines()[num].split(b' ',4)[4]
    z=run.parse(line)
    if exe:
        rows=subprocess.run([exe],input=line+b'\n',stdout=subprocess.PIPE,check=True).stdout.splitlines()
        need(tuple(map(int,rows[-2].split()))==(z.group,z.item,*seed,*cap,*de))
    dims=patch.options(z)
    off=tuple(d-1 for d in cap)
    coords=patch.shift(z.sites,dims,off)
    need(seed[0]==z.entry+sum(t*w for t,w in zip(off,de)))
    print('row',num,'base',coords,'E',seed[0],'N9',seed[1])
    print('axis data',dims)
    v=pure(coords,seed[0])
    need(v[1]==seed[1])
    print('N5, N9',*v,'increment',*charges)
    if not quick:
        for d in [(1,1,1,1),(2,3,4,5)]:
            w=pure(patch.shift(coords,dims,d),seed[0]+sum(t*w for t,w in zip(d,de)))
            need(w==tuple(i+d[h]*j for i,j in zip(v,charges)),w)
    if '--big' in sys.argv:
        for n in ([515,1262] if h==0 else [702,1798]):
            d=[0]*4;d[h]=n
            ex=seed[0]+n*de[h]
            w=pure(patch.shift(coords,dims,d),ex)
            need(w==tuple(i+n*j for i,j in zip(v,charges)),w)
            print('physical',h,n,'E',ex,'N5 N9',*w)
    return v,charges
def clash(i,rows):
    (A,a),(B,b)=rows
    g=gcd(a[i],b[i])
    need(g==1)
    x,y=A[i],B[i];l=a[i];m=b[i]
    p=(y-x)*pow(l,-1,m)%m
    while x+p*l<y:p+=m
    q=(x+p*l-y)//m
    need(x+p*l==y+q*m)
    print('equal N'+str(5+4*i),'at indices',p,q,'plus k times',m,l)
    print('common',x+p*l,'step',l*m)
    for d,f,r,bump in [(A,a,p,m),(B,b,q,l)]:
        print('other',d[1-i]+f[1-i]*r,'step',f[1-i]*bump)
    need(a[1-i]*m!=b[1-i]*l)
def main():
    law=powers.load(ROOT/'powers.txt.gz')
    types=set()
    for k,m in law.items():
        shape={v for v in k if v}
        need(len(shape)==1)
        v=shape.pop()
        def s(r):return sum(x*powers.price(w,r) for w,x in v)
        types.add(s(5)/s(9))
    need(len(types)==4)
    print('ratios',*(str(t) for t in sorted(types)),'minimum gap',min(abs(x-y) for x in types for y in types if x!=y))
    x=next((a for a in sys.argv[1:] if not a.startswith('--')),None)
    q='--quick' in sys.argv
    a=base(0,0,(6,8,8,7),(6912,208,208,208),(475280,67253),(63,1096),x,q)
    b=base(2,514,(8,8,6,7),(312,312,4276,208),(520735,107299),(32,747),x,q)
    for i in [1,0]:clash(i,(a,b))
if __name__=='__main__':main()
