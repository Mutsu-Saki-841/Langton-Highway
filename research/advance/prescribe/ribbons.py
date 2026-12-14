"""All-resolution exact-target coverage outside one finite rectangle.

A row gives E, W and V intervals, height cut, side of the fourth cell and
four Cartesian cells. Compute all data from that row by exact simulation.
The cache of profiles is used for interactive queries only.
"""
from pathlib import Path
from dataclasses import dataclass
from collections import Counter
from functools import cache
import gzip,sys,argparse
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'prices'))
from three import check,replay,block,span,W,V,height,increments,profile,PH,LEGAL

START=201
BARRIER=20800
HIGH=50000
def base(r):
    if r<5:raise ValueError('length >= 5 required')
    if r<=10:return (250,1450,3000,4700,6500,8300)[r-5]
    if r<=15:return 18000
    if r<=25:return 22000
    if r<=45:return 29000
    return 32000 if r<START else HIGH

@cache
def step(r):
    return 116 if r>=25 else increments()[r]

@dataclass(frozen=True)
class Certificate:
    E:int
    s:int
    t:int
    u:int
    v:int
    cut:int
    fourth:int
    sites:tuple
    @property
    def L(self):return self.t-self.s
    @property
    def offset(self):return self.E-self.L-1
    @property
    def boundary(self):return 26*self.E-55*(self.L+1)
    def moved(self,n):
        check(n>=0)
        return tuple((x-2*m,y-2*m)for j,(x,y)in enumerate(self.sites)
                     for m in [n if j<3 or self.fourth else 0])
    def cost(self,scores,n,r):
        check(n>=0 and r>=5 and len(scores)==START-4,"invalid parameters")
        if r<START:return scores[r-5]+n*step(r)
        check(r>scores[-1],"another finite match requires its full histogram")
        return min(self.E+220*n,self.offset+116*n+r)

@cache
def read():
    out=[]
    for ln in (ROOT/'ribbons.txt').read_text(encoding='ascii').splitlines():
        e,s,t,u,v,c,b,*xy=map(int,ln.split())
        check(len(xy)==8 and b in (0,1))
        out.append(Certificate(e,s,t,u,v,c,b,tuple(zip(xy[::2],xy[1::2]))))
    return out

def reconstruct(a):
    e,s,t,u,v,c=a.E,a.s,a.t,a.u,a.v,a.cut
    check(0<=s<t<=u<v<=e and t-s>500 and v-u>230 and c>0)
    w,p,d,k,drift,first=replay(a.sites,e)
    for j,q in enumerate(a.sites):
        z=complex(*q)
        check(height(z)>=c+4 if j<3 or a.fourth else height(z)<c,"initial side")
        check(z in first,"unread site")
    check(height(drift)<=0 and all(height(z)<c for z in p[:s]+p[v:]),"low side")
    check(all(height(z)>=c+4 for z in p[t:u]),"high side")
    for l,h,C,D in ((s,t,W,1),(u,v,V,-1)):
        y=len(C)
        j=(C+C).find(w[l:l+y])
        check(j>=0 and w[l:h]==(C*((h-l)//y+2))[j:j+h-l],"crossing word")
        for i in range(l,h-y):
            check(d[i]==d[i+y] and p[i+y]-p[i]==D*(-2-2j),"crossing pose")
        x0,x1=span(p[l:l+y]);y0,y1=span(p[h-y:h])
        check((x1<c and y0>=c+4)if D==1 else (x0>=c+4 and y1<c),"fold edges")
    # One left-to-right suffix scan computes all N_r through length 200.
    # Use a table of lengths of the best suffix shorter than twenty.
    code=0;run=0;prev=-1;hist=[0]*21;success=[]
    phase,short=tables()
    for i,x in enumerate(w):
        code=(code*2+(x=='1'))&((1<<20)-1)
        q=-1 if i<19 else phase[code]
        if run and q!=(prev+1)%104:
            success.append((i-run,i))
            run=0
        if q>=0:run=run+1 if run else 20
        else:hist[min(i+1,short[code&((1<<19)-1)])]+=1
        prev=q
    check(run==104)
    check((s,t)in success,'W crossing must be maximal')
    success.remove((s,t))
    other=Counter(y-x for x,y in success)
    y=[sum(hist[:r])-r+1 for r in range(5,20)]
    for r in range(20,START):
        y.append(e-max(0,t-s+1-r)-sum(q*max(0,z+1-r)for z,q in other.items()))
    return tuple(y+[max(other,default=0)])

@cache
def tables():
    import array
    ph=array.array('b',[-1])*(1<<20)
    for v,k in PH.items():ph[int(v,2)]=k
    small=bytearray([4])*(1<<19)
    for r in range(5,20):
        for w in LEGAL[r]:
            small[int(w,2)::1<<r]=bytes([r])*(1<<(19-r))
    return ph,small

@cache
def recorded():
    s=gzip.decompress((ROOT/'ribbon-scores.txt.gz').read_bytes()).decode('ascii')
    return [tuple(map(int,row.split()))for row in s.splitlines()]

def prove(tab):
    group=read()
    check(len(tab)==len(group))
    check(increments()[25]==116)
    for r in range(5,START):
        d=step(r);a=[10**6]*d
        for v in tab:
            t=v[r-5]
            a[t%d]=min(a[t%d],t)
        check(max(a)-d+1<=base(r),('small length hole',r,max(a)-d+1,base(r)))
        if r<=10 or r%20==0:print('r',r,'step',d,'all targets from',max(a)-d+1,'using',base(r))
    left={};right={}
    for i,(a,v)in enumerate(zip(group,tab)):
        if v[-1]>=START or a.E>HIGH:continue
        b=a.E%220;g=a.offset%116
        left[b]=max(left.get(b,-10**8),a.boundary)
        right[g]=min(right.get(g,10**8),a.boundary)
    check(len(left)==220 and len(right)==116)
    check(max(right.values())<=26*BARRIER<=min(left.values()))
    print('saturated and unsaturated residue classes',len(left),len(right))
    print('separator',max(right.values()),'<=',26*BARRIER,'<=',min(left.values()))
    print('rows',len(group),'total entry times',sum(s.E for s in group))

def locate(r,n):
    if n<base(r):raise ValueError('below the uniform cut')
    tab=recorded()
    for i,(a,v)in enumerate(zip(read(),tab)):
        if r<START:
            q,u=divmod(n-v[r-5],step(r))
        elif v[-1]>=START or a.E>HIGH:continue
        elif 26*n-55*r<=26*BARRIER:
            if a.boundary<26*BARRIER:continue
            q,u=divmod(n-a.E,220)
        else:
            if a.boundary>26*BARRIER:continue
            q,u=divmod(n-r-a.offset,116)
        if u or q<0:continue
        check(n==a.cost(v,q,r))
        return a.moved(q),a.E+220*q,i,q
    raise ArithmeticError('no certificate')

def scan(pair):
    i,a=pair
    try:return reconstruct(a)
    except Exception as ex:return str(ex)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    p.add_argument('--jobs',type=int,default=1)
    args=p.parse_args()
    if args.jobs>1:
        from multiprocessing import Pool
        with Pool(args.jobs)as pool:tab=pool.map(scan,enumerate(read()),chunksize=8)
    else:tab=list(map(scan,enumerate(read())))
    errors=[]
    for i,v in enumerate(tab):
        if isinstance(v,str):errors.append(i);print('failed',i,v)
    check(not errors,(len(errors),'bad records'))
    prove(tab)
    if args.write:
        b=''.join(' '.join(map(str,a))+'\n'for a in tab).encode('ascii')
        (ROOT/'ribbon-scores.txt.gz').write_bytes(gzip.compress(b,mtime=0))
    check(tab==recorded())
    print('PASS')
if __name__=='__main__':main()
