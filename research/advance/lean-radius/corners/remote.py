"""Independent arithmetic certificate for the co-winner count transitions.

Python 3.10+. Run directly inside this directory or supply both optional
paths to verify the short remote file against the unmerged raw censuses.
"""
from pathlib import Path
from collections import defaultdict
import sys
import csv
import gzip
import argparse

HERE=Path(__file__).resolve().parent
HOME=HERE.parents[1]
sys.path.insert(0,str(HOME/'extension'))
import menu
DATA=HERE/'remote-small.csv.gz'
BOXES=('1x12','12x1','2x6','6x2','3x5','5x3')
CEILING=8630
RHO=18000


def check(cond,*why):
    if not cond:
        raise ArithmeticError(why)


def source(joint,extras):
    """Rebuild the short remote frontiers before merging static near points."""
    out=[]
    table=defaultdict(dict)
    totals=[0]*4
    for flag,files in [(0,[joint]),(1,[extras/('r'+b+'.csv') for b in BOXES])]:
        for path in files:
            done=False
            with path.open(encoding='ascii') as f:
                for line in f:
                    check(not done,path,'extra line')
                    if line.startswith('S,'):
                        b,r,v,m,x,y=map(int,line.strip().split(',')[1:])
                        if 6<=r<=19:
                            table[r][b]=max(table[r].get(b,0),v)
                    elif line.startswith('T,'):
                        done=True
                        t=tuple(map(int,line.strip().split(',')[1:]))
                        for i in range(4):totals[i]+=t[i]
            check(done,path,'missing total')
        check(totals==([57856,0,2939,1832942] if not flag else
                       [67766,0,3515,2192490]),'totals',totals)
        for r in range(6,20):
            greatest=0
            for b,v in sorted(table[r].items()):
                if v>greatest:
                    out.append((flag,r,b,v))
                    greatest=v
    return out


def prefix(values):
    for i in range(1,len(values)):
        if values[i]<values[i-1]:values[i]=values[i-1]
    return values


def positive(d,r):
    """At width r insert a feasible growing branch at each exact fee."""
    for g in menu.positive():
        k=g.end(CEILING,RHO)
        for n in range(k+1):
            b=g.raw[0]+n*g.inc[0]
            d[b]=max(d[b],g.score(r,n))


def small(tables,remote,blank):
    result=[]
    for r in range(6,20):
        p=[0]*(CEILING+1)
        for table in tables:
            for f,k,v,m,x,y in table[r]:
                check(r==k and max(abs(x),abs(y))<=RHO and f<=CEILING,f,r,m)
                p[f]=max(p[f],v)
        positive(p,r)
        prefix(p)
        m=[(199,blank['N'+str(r)])]+remote[r]
        check(all(b<=CEILING and v<p[b] for b,v in m),'short tie',r,
              [(b,v,p[b]) for b,v in m if v>=p[b]][:5])
        result.append(min(p[b]-v for b,v in m))
    print("6..19 lower margins",result)


def mobile_gap(curves,first):
    moving=[c for c in curves if c.p>0]
    fixed=[c for c in curves if not c.p]
    check(max(c.f for c in curves)<=CEILING and max(c.rho for c in curves)<=RHO,'bounds')
    cache={}
    # All retained static curves provide a baseline at width 20.
    # For later widths use only a short prefix of them plus the 453A family.
    floor=[0]*(CEILING+1)
    for c in fixed: floor[c.f]=max(floor[c.f],c.score(20,0))
    prefix(floor)
    check(9977<floor[199],floor[199])
    fixed=[c for c in fixed if c.f<=285 and c.base>floor[c.f]]
    x=next(g for g in menu.positive() if g.m==0x453A)
    check(x.raw[0]==285 and x.end(CEILING,RHO)==CEILING-285,'growth')
    def below(r):
        if r not in cache:
            d=floor.copy()
            for c in fixed:d[c.f]=max(d[c.f],c.score(r,0))
            prefix(d)
            for b in range(285,len(d)):d[b]=max(d[b],x.score(r,b-285))
            cache[r]=d
        return cache[r]
    def test(a,b,open_rows):
        d=below(a)
        rest=[c for c in open_rows if c.score(b,c.end(None,b))>=d[c.f]]
        if not rest:return
        if a==b:
            raise ArithmeticError('mobile hit',a,len(rest),[(c.f,menu.meta(c.m),c.x,c.y,
                c.score(a,c.end(None,a)),d[c.f]) for c in rest[:6]])
        m=(a+b)//2
        test(a,m,rest)
        test(m+1,b,rest)
    print(len(moving),'moving curves, floor[199]',floor[199],'relevant fixed',len(fixed))
    test(20,first-1,moving)
    print('strict through',first-1,'widths used',len(cache))


def run(seqs):
    sys.path.insert(0,str(HOME.parent/'tools'))
    import placement
    white=placement.query(1,100,100,lengths=list(range(5,20)))
    check(not white['active'] and (white['N5'],white['E'])==(199,9977),white)
    for flag,first in [(0,701),(1,663)]:
        tables=[menu.ceiling_group(True)]
        if flag:tables.append(menu.ceiling_group(False))
        rem=defaultdict(list)
        for t,r,b,v in seqs:
            if t==flag:rem[r].append((b,v))
        small(tables,rem,white)
        curves=[c for table in tables for c in table[20]]
        mobile_gap(curves,first)
        limits(curves,flag,first)

def limits(curves,flag,first):
    """A short exact construction in the union and a two-ray switch in the square."""
    cap=242 if flag else 231
    def target(r):
        if flag:return max(13764+r,13101+2*r)
        return max(13745,13044+r,11799+2*r)
    eligible=[c for c in curves if c.f<=cap]
    check(all(g.raw[0]>cap for g in menu.positive()),'affordable growth')
    vertices=[first-1,first] if flag else [first-1,first,1245]
    checks=0
    for c in eligible:
        check(c.p<=2,c.m,c.x,c.y,'slope')
        tests=vertices+[l+1 for l in c.terms[::2] if l+1>=first]
        for r in tests:
            a=c.score(r,c.end(None,r))
            check(a<=target(r),'response',flag,c.f,c.m,c.x,c.y,r,a,target(r))
            checks+=1
    lookups={(c.f,c.m,c.x,c.y):c for c in eligible}
    if flag:
        a=lookups[(241,0x209F1,-32,-13)]
        b=lookups[(242,0x20037,-146,-115)]
        check((a.base,a.p,a.terms[:3])==(14667,0,(902,1,106)),'previous union')
        check((b.base,b.p,b.mobile,b.terms[0])==(13101,2,(6052,6462),103),'union')
        check(a.score(662,0)==14426 and a.score(663,0)==14427 and
              b.score(662,0)==14425 and b.score(663,0)==14427 and
              a.score(664,0)==14428 and b.score(664,0)==14429,'union boundary')
    else:
        a=lookups[(225,0x1132,-6,11)]
        b=lookups[(231,0x8F98,-147,-116)]
        c=lookups[(231,0xAA7B,-140,-124)]
        check((a.base,a.p,a.terms[0])==(13745,0,98),'previous square')
        check((b.base,b.p,b.mobile,b.terms[0])==(13044,1,(6568,),98),'square one')
        check((c.base,c.p,c.mobile,c.terms[0])==(11799,2,(6088,6538),72),'square two')
        check(a.score(700,0)==13745 and a.score(701,0)==13745 and
              b.score(700,0)==13744 and b.score(701,0)==13745 and
              b.score(702,0)==13746 and b.score(1245,0)==c.score(1245,0)==14289 and
              c.score(1246,0)==14291,'square boundary')
    print('B',cap,'profiles',len(eligible),'vertex tests',checks)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--joint-rays',type=Path,help='rays.csv from the unmerged square pass')
    p.add_argument('--extra-dir',type=Path,help='directory containing the six r*.csv files')
    args=p.parse_args()
    with gzip.open(DATA,'rt',encoding='ascii') as f:
        seqs=[tuple(map(int,row)) for row in csv.reader(f)]
    check(len(seqs)==10625,'remote rows')
    for flag in (0,1):
        for r in range(6,20):
            part=[(b,v) for t,k,b,v in seqs if t==flag and k==r]
            check(part and all(b<a and v<u for (b,v),(a,u) in zip(part,part[1:])),
                  'frontier',flag,r)
    if args.joint_rays or args.extra_dir:
        if not (args.joint_rays and args.extra_dir):
            p.error('Provide both raw source paths.')
        check(source(args.joint_rays,args.extra_dir)==seqs,'remote input mismatch')
        print('Raw short-window frontier checked.',len(seqs),'rows.')
    run(seqs)
    print('PASS. Square and union thresholds 701 and 663.')


if __name__=='__main__':main()
