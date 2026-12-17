"""Check the proposed entry stairs using dual prices at right endpoints.

Reads the same authenticated P charts as envelope.py.  Uses neither its
vertex list, cutoffs, proposed LP, champion detection nor forward search.
For the lower bounds pass a separately compiled triples/replay.cpp.
"""
import argparse, gzip, hashlib, itertools, subprocess
from collections import Counter
from functools import lru_cache
from fractions import Fraction as F
from pathlib import Path
import sections

HOME=Path(__file__).resolve().parent
CELLS=range(3)
LARGE=1089
START=1008086
STEP=33580
if STEP!=730*46 or START!=504386+15*STEP:raise ArithmeticError('bad stair constants')
def check(ok,*msg):
    if not ok:raise ValueError(msg)

def data():
    rprev=eprev=0
    ans=[]
    for line in (HOME/'entry.txt').read_text('ascii').splitlines():
        r,e,*sites=map(int,line.split()[:8])
        check(max(map(abs,sites))==r and rprev<r<LARGE and eprev<e,(r,e))
        ans.append((r,e,sites))
        rprev,eprev=r,e
    check(len(ans)==39 and ans[0][0]==1 and ans[-1][1]<START)
    return ans
def extremal(n):
    d=46*n
    return [-399-d,-380-d,-378-d,-389-d,-21,38]
def physical(rows,exe):
    samples=rows+[(399+46*n,504386+33580*n,extremal(n)) for n in (15,16)]
    raw=''.join(' '.join(map(str,[*s,e,2,5,66]))+'\n' for r,e,s in samples)
    result=subprocess.run([str(exe.resolve())],input=raw.encode('ascii'),stdout=subprocess.PIPE,check=True)
    out=result.stdout.decode('ascii').splitlines()
    check(len(out)==len(samples)+1,out[-2:])
    check(out[-1].split()[:2]==['verified',str(len(samples))])
    for s,row in zip(samples,out):
        t,w,x,y,h,z=map(int,row.split())
        check(t==s[1] and w>t and abs(x)==abs(y)==2 and 0<=h<=z<=t,s)
    print('physical',len(samples),'examples',out[-1].split()[-1],'steps')
def determinant(u,v,w):
    a,b,c=u; d,e,f=v; g,h,i=w
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
@lru_cache(None)
def prices(axes):
    """Any feasible prices suffice.  Enumerate tight rows, using Cramer."""
    constraints=[(tuple((mask>>i)&1 for i in CELLS),F(d,q)) for mask,q,d in axes]
    constraints.extend((tuple(int(i==j) for i in CELLS),F(0)) for j in CELLS)
    best=None
    for triad in itertools.combinations(constraints,3):
        A,b=zip(*triad)
        cols=list(zip(*A))
        det=determinant(*cols)
        if not det:continue
        y=tuple(determinant(*(cols[:i]+[b]+cols[i+1:]))/det for i in CELLS)
        if min(y)<0:continue
        if not all(sum(y[j] for j in CELLS if row[j])>=rhs for row,rhs in constraints):continue
        if best is None or sum(y)<sum(best):best=y
    check(best is not None,axes)
    # Keep the certificate as a common denominator and three integral prices.
    den=1
    for v in best:den*=v.denominator
    z=tuple(int(v*den) for v in best)
    check(min(z)>=0 and sum(z)<=730*den,axes,z,den)
    for m,q,d in axes:
        check(q*sum(z[j] for j in CELLS if m>>j&1)>=d*den)
    return z,den

def exact(cap,pivots):
    # Compute a maximum from the *remaining* budget at a single endpoint.
    m,q,d=pivots[0]
    stop=min(v for j,v in enumerate(cap) if m>>j&1)//q
    if len(pivots)==1:return d*stop
    return max(d*k+exact(tuple(x-q*k*((m>>j)&1) for j,x in enumerate(cap)),pivots[1:])
               for k in range(stop+1))

def verify(steps,items,endbound):
    stats=Counter()
    # A fixed chart has only one point to test. For a nonempty list of
    # moving axes we may have to consider more than one right endpoint.
    from bisect import bisect_left
    ends=[r for r,_ in steps]
    worst=None
    for s,e,axes,active in items:
        stats['charts']+=1
        rad=tuple(max(abs(x),abs(y)) for x,y in zip(s[::2],s[1::2]))
        r=max(rad)
        check(r>0 and len(set(zip(s[::2],s[1::2])))==3)
        if not axes:
            check(e<START)
            i=bisect_left(ends,r)
            if i<len(ends):check(e<=steps[i][1],s,e)
            continue
        if (set(zip(s[::2],s[1::2]))==set(zip(extremal(0)[::2],extremal(0)[1::2])) and
                len(axes)==active==1 and axes[0][1:]==(46,33580) and e==504386):
            check(all(bool(axes[0][0]>>i&1)==(s[2*i]!=-21) for i in CELLS))
            # Movement of each selected cell is checked below by the caller.
            stats['G']+=1
            # Verify every feasible older G_n at its first radius too.
            # G_n is constant within its 46-wide plateau, and the proposed
            # small-radius values are increasing.
            for n in range((LARGE-1-399)//46+1):
                rr=399+46*n
                check(max(map(abs,extremal(n)))==rr)
                check(e+n*STEP<=steps[bisect_left(ends,rr)][1],rr,n)
                stats['G small']+=1
            check(e+15*STEP==START and LARGE==399+46*15)
            continue
        z,b=prices(axes)
        a=sum(z)
        c=e*b-sum(z[i]*rad[i] for i in CELLS)
        slack=b*START-(c+a*endbound)
        check(slack>0,'large interval not strict',s,axes,z,b,c)
        if worst is None or slack*worst[1]<worst[0]*b:worst=slack,b
        for i in range(bisect_left(ends,r),len(steps)):
            right,bound=steps[i]
            if c+a*right<=b*bound:continue
            stats['integer tests']+=1
            value=e+exact(tuple(right-v for v in rad),axes)
            check(value<=bound,right,bound,value,s,axes)
            print('residual endpoint',right,'bound',bound,'maximum',value,'chart',tuple(s),e,axes)
    check(stats['G']==1 and stats['charts']==1320973,stats)
    print('verified all right endpoints',dict(stats),'price tables',prices.cache_info().currsize)
    print('minimum affine margin at R =',endbound,'among other moving charts',F(*worst))

def charts(a):
    count=0
    for k,n in sections.families.items():
        for i in range(n):
            for part in ('main','deferred','extra'):
                p=a.directory/f'{k}-{i:04d}-{part}.txt.gz'
                v=sections.leaves(a,k,i,part)
                if not v:
                    check(not p.exists(),p)
                    continue
                count+=1
                lines=gzip.decompress(p.read_bytes()).decode('ascii').splitlines()
                check(lines[0]=='input '+hashlib.sha256(''.join(v).encode('ascii')).hexdigest(),p)
                last=-1
                for t in lines[1:]:
                    if not t.startswith('P '):continue
                    j,u,w,g,f,h,l,e,b,d,r=map(int,t[2:].split())
                    check(0<=j<len(v) and last<=j<=last+1)
                    if last!=j:
                        T,m,anchor,*numbers=map(int,v[j].split())
                        check(len(numbers)==6+5*m and m<=3)
                        last=j
                    s=numbers[:6]; axes=[]
                    rep=(u,w,g);live=(f,h,l);cost=(b,d,r)
                    for no in CELLS:
                        check(live[no] in (0,1) and rep[no]>=1 and cost[no]>=0)
                        if not live[no]:check(cost[no]==0)
                        if no>=m:
                            check(not live[no] and rep[no]==1)
                            continue
                        a0,mask,cut,q,length=numbers[6+5*no:11+5*no]
                        check(abs(a0) in (1,2) and 0<mask<8 and q>0 and T>=0)
                        step=2*q*(1 if a0>0 else -1)
                        for cell in CELLS:
                            if not mask>>cell&1:continue
                            j0=2*cell
                            x,y=s[j0:j0+2]
                            sign=1 if abs(a0)==1 else -1
                            check((x+y*sign)*step>0)
                            s[j0]+=step*(rep[no]-1)
                            s[j0+1]+=sign*step*(rep[no]-1)
                            if cost[no]==33580 and q==23 and e==504386:
                                check(a0==-1)
                        if cost[no]:axes.append((mask,2*q,cost[no]))
                    yield s,e,tuple(axes),sum(live)
                check(last+1==len(v))
    check(count==len(list(a.directory.glob('*.txt.gz'))))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    sections.arguments(p)
    p.add_argument('--physical',type=Path)
    p.add_argument('--only-examples',action='store_true')
    a=p.parse_args();a.bank=a.archive
    check(not a.partial)
    rows=data()
    if a.physical:physical(rows,a.physical)
    if a.only_examples:
        check(a.physical is not None)
        return
    pairs=(HOME/'pairs.txt').read_text('ascii').splitlines()
    check(pairs[0].split()[:3]==['R','0','9978'])
    intervals=[]
    for j,(r,e,s) in enumerate(rows):
        right=(rows[j+1][0] if j+1<len(rows) else LARGE)-1
        intervals.append((right,e))
        for v in range(r,right+1):
            if v<=45:
                row=pairs[v].split()
                check(row[:2]==['R',str(v)] and int(row[2])<e)
            else:check(267793+260*v<e)
        if right>=237:check(381636+416*right<e)
    check(267793+260*1134<START and 381636+416*1134<START)
    verify(intervals,charts(a),LARGE+45)
    print('sharp intercept and attaining radius',max((e-730*r,r) for r,e,_ in rows))
    print('plateaus from',LARGE,'period 46 gain 33580 unique G on each')
if __name__=='__main__':main()
