"""Exact integer and rational checks for the joint radius and budget law.

Python 3.10+ standard library. See JOINT.md for hypotheses. Use --tables
to verify the ordinary minimum costs from the original synchronized tables.
A query --at B R r evaluates the exact finite menu in its proven range.
"""
from __future__ import annotations
import argparse
import csv
import gzip
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

import check_strips as cs
import check_six as six
require=cs.require
MINIMUM=(0,199,227,333,522,1419,3823)
TIES=(0,9713,1,1,1,1,1)
# mask, x, y, onset, cut, crossings
ROOTS=(
    (0x0001,-137,-119,16446,22,31),
    (0xEF6C,-147,-117,24099,22,50),
    (0xB14E,-140,-122,36726,22,81),
    (0xAD17,-142,-123,47118,50,100),
    (0xD9CE,-146,-117,88399,27,127),
    (0x597F,-140,-123,174156,80,158),
)
GROWING=(
    (6433,), (6348,6566), (6208,6405,6585), (5350,5380,6065,6416),
    (4860,5459,6104,6476,6896), six.L,
)
LONG_COSTS=(3060,2599,3024,2637,2532,2998,2861,3183,2873,3992)
# Prior finite bounds on the complement of the positive rays.
PEAKS=(34715,67408,109416,145469,173750,
       196778,216939,234978,248580,259451,267644,273958,279510,
       284069,287815,291063)
BASE=cs.HERE.parents[1]

def check_tables(ordinary,counts):
    """Streaming merge with the synchronized N5..9 columns."""
    minima=[0]+[10**9]*6
    ntie=[0]*7
    tally=[0]*7
    witness=[False]*7
    with gzip.open(ordinary,'rb') as f, gzip.open(counts,'rb') as g:
        require(next(f).strip()==b'group,mask,bx,by,E,S,D,dx,dy,c,delay,extra,cross,all,k',
                "branch header")
        require(next(g).strip()==b'N5,N6,N7,N8,N9',"count header")
        sq=(line[4:].split(b',') for line in f if line.startswith(b'4x4,'))
        for i,(row,extra) in enumerate(zip(sq,g,strict=True),1):
            if row[10]!=b'0':
                continue
            count=int(extra.split(b',',1)[0])
            p,j=divmod(int(row[9]),104)
            require(1<=p<=6 and j==0,"ordinary period count")
            tally[p]+=1
            if count<minima[p]:
                minima[p]=count
                ntie[p]=0
                witness[p]=False
            if count==minima[p]:
                ntie[p]+=1
                witness[p]|=tuple(int(row[t]) for t in (0,1,2,3,8,11))==ROOTS[p-1]
    require(i==1832969 and tuple(tally[1:])==six.COUNT[1:],("census size",i,tally))
    require(tuple(minima)==MINIMUM and tuple(ntie)==TIES,("minima",minima,ntie))
    require(all(witness[1:]),"minimum witness")
    print(f'PASS. {i:,} paired records, minimum costs {minima[1:]}, ties {ntie[1:]}.')

def witness_replays():
    """Reconstruct every minimum witness through at least four full cycles."""
    for p,(m,x,y,e,c,cross) in enumerate(ROOTS,1):
        sig=None
        for n in range(8):
            rec=cs.run(m,x-2*n,y-2*n,e+104*p*n,c,1,n+1,104*p,cross,low=p%2==0)
            N,mat=cs.measure(rec.word)
            L=sorted(b-a for a,b in mat)
            growing=[a+104*n for a in GROWING[p-1]]
            require(L==([104] if p==6 else [])+growing,("matches",p,n,L))
            require(N[5]==MINIMUM[p],("cost",p,n))
            if n==0:
                root=rec
                base=N
                rings=cs.cycles(rec,1,ordinary=True)
                D=max(r.span() for r in rings)
                require(len(rings)==p and D<=3,"cycle count or span")
            if p==6:
                require(N==base,"six-cycle counts for r<=104")
            if n>=D:
                new=cs.locate(rec,root,rings,[(u,v) for u,v in mat if v-u>104])
                if sig is not None:
                    require(new==sig,"fixed gaps")
                sig=new
        require(e>sum(a+1 for a in GROWING[p-1]),"lower intercept")
        require(x<y<0 and -x<=147 and 104*p<290304,"radius and small window")
        print(f'PASS. p={p}, 0x{m:04X}, cost={MINIMUM[p]}, span<={D}, lengths={GROWING[p-1]}.')

@dataclass(frozen=True)
class Branch:
    name:str
    E:int
    cost:int
    radius:int
    growth:int
    step:int
    price:int
    L:tuple[int,...]    # growing match lengths at the base
    frozen:tuple[int,...]
    counts:dict         # N5..104 at the base
    cyclic:dict         # cyclic increments through 104

    def endpoint(self,B,R):
        k=(R-self.radius)//self.step
        if self.price:
            k=min(k,(B-self.cost)//self.price)
        elif B<self.cost:
            return None
        if k<0:
            return None
        return Endpoint(self,k)

@dataclass(frozen=True)
class Endpoint:
    branch:Branch
    n:int

    def display(self):
        return f'{self.branch.name}@{self.n}'

    def corners(self):
        b=self.branch
        return tuple(a+1 for a in b.frozen)+tuple(a+1+52*b.step*self.n for a in b.L)

    def score(self,r):
        b=self.branch
        if r<104:
            return b.counts[r]+self.n*b.cyclic[r]
        return b.E+b.growth*self.n-sum(max(0,t-r) for t in self.corners())

def get_branches():
    """The base counts are replayed locally. Cyclic increments are from STRIPS."""
    v={5:1}
    g={5:63}
    with (cs.HERE/'budget-coefficients.csv').open(encoding='ascii') as h:
        for row in csv.DictReader(h):
            r=int(row['r'])
            v[r]=int(row['dV'])
            g[r]=int(row['dG'])
    require(all(10*v[r]<g[r]<63*v[r] for r in range(6,105)), "slope inequalities")
    require(v[104]==116 and g[104]==2752,"saturation")
    branches=[]
    for m,x,y,e in cs.SHORT:
        N,mat=cs.measure(cs.run(m,x,y,e).word)
        L=tuple(t-s for s,t in mat)
        require(len(L)==1 and x<y<0 and e<=49799,"short base")
        branches.append(Branch(f'S{m:04X}',e,N[5],-x,220,2,1,L,(),N,v))
    for j,e in enumerate(cs.LONG_E):
        N,mat=cs.measure(cs.run(0x4238,-146-2*j,-117-2*j,e).word)
        L=tuple(a+104*j for a in cs.LONG_L)
        frozen=(241,) if j==2 else ()
        require(N[5]==LONG_COSTS[j] and e<=180588,"long cost")
        require(tuple(sorted(t-s for s,t in mat))==frozen+L,"long base")
        branches.append(Branch(f'L{j}',e,N[5],146+2*j,6912,20,63,L,frozen,N,g))
    p=6
    m,x,y,e,_,_=ROOTS[-1]
    N,mat=cs.measure(cs.run(m,x,y,e).word)
    zero={r:0 for r in v}
    branches.append(Branch('O597F',e,N[5],-x,624,2,0,six.L,(104,),N,zero))
    for b in branches:
        require(Endpoint(b,0).score(104)==b.counts[104],"join at 104")
    return branches

def value_menu(branches,B,R):
    return [z for b in branches if (z:=b.endpoint(B,R)) is not None]

def leaders(menu,r):
    values=[(z.score(r),z.display()) for z in menu]
    mx=max(v for v,_ in values)
    return mx,tuple(sorted(name for v,name in values if v==mx))

def apply_menu(B,R,r):
    if r>=5 and B>=8717 and R>=1664:
        return True
    if r>=11:
        return B>=3823 and R>=7221
    if r>=6:
        return B>=3823 and R>=8885
    if r==5:
        return (B>=285 and R>=15449) or (B>=8631 and R>=1930)
    return False


def check_bounds(branches):
    short=next(b for b in branches if b.name=='S453A')
    long=next(b for b in branches if b.name=='L4')
    sixth=next(b for b in branches if b.name=='O597F')
    wide=next(b for b in branches if b.name=='S6E3E')
    require(max(U+1456*p for p,U in enumerate(six.E0))==320197,"uniform upper")
    require(short.cost==285 and short.radius==145 and short.E>sum(a+1 for a in short.L),
            "short lower")
    require(long.cost==2532 and long.radius==154 and long.E>sum(a+1 for a in long.L),
            "long lower")
    require(F(2532,63)+1<42 and F(154,20)+1<42,"long rounding")
    require(220*285<=6912*42==290304 and 6*52*148+1<290304,"uniform lower")
    require(116*285+104<290304 and 2752*42+4*104<290304,"short windows")
    require(wide.cost==976 and wide.radius==141 and wide.endpoint(8631,15451).n==7655,
            "five-letter boundary")
    for r,peak in enumerate(PEAKS,6):
        B,R=(5044,9663) if r<=10 else (3823,7221)
        s=short.endpoint(B,R)
        require(B-s.n==285 and s.score(r)>peak,("small-window cut",r,peak))
    s=short.endpoint(3823,7221)
    require(min(s.score(r)-320197-6*(1456+r) for r in range(22,105))>0,
            "intermediate-window cut")
    t5=116*3823-163567
    require(105*5<t5<5*(104*3823-23164),"crossing order")
    require(s.score(104)>six.E0[0],"finite cut")
    for p in range(1,6):
        gap=5*(149078-six.E0[p]-1456*p)+(6-p)*t5
        require(gap>0,"ordinary exclusion at crossing")
    loss=sum(52*141-a-1 for a in six.L)
    require(max(six.L)+1<52*141 and 149078-loss==130164,"radius correction")
    require(min(sixth.endpoint(3823,7221).corners()[1:])>72588 and 52*7221>72588,
            "six-cycle first kink")
    require(max(F(U+1456*p-130164,6-p) for p,U in enumerate(six.E0[:6]))==72588,
            "last crossing")
    print("PASS. Uniform error estimates and all finite menu margins.")

def upper_profile(menu,lo=104):
    """Exact integer profile of the maximizing endpoints through infinity.

    Split where a matching term turns off, then at the floor and successor
    of every nonparallel line crossing. The maximum is constant in identity
    on each resulting integer interval.
    """
    require(lo>=104 and bool(menu),"profile input")
    starts=sorted({lo}|{c for z in menu for c in z.corners() if c>lo})
    profile=[]
    def add(a,b):
        names=leaders(menu,a)[1]
        if b is not None:
            require(leaders(menu,b)[1]==names,"envelope split")
        if profile and profile[-1][2]==names:
            profile[-1]=(profile[-1][0],b,names)
        else:
            profile.append((a,b,names))
    for a,end in zip(starts,starts[1:]):
        lines=[]
        for z in menu:
            slope=z.score(a+1)-z.score(a)
            intercept=z.score(a)-a*slope
            require(z.score(end)==slope*end+intercept,"missed corner")
            lines.append((slope,intercept))
        cuts={a,end}
        for (m,b),(n,c) in combinations(lines,2):
            if m!=n:
                v=(b-c)//(n-m)
                for t in (v,v+1):
                    if a<t<end:
                        cuts.add(t)
        ordered=sorted(cuts)
        for l,h in zip(ordered,ordered[1:]):
            add(l,h-1)
    add(starts[-1],None)
    return profile

REFERENCE=(
    (104,10175668,('S6E3E@499929',)),
    (10175669,10362747,('L3@9958',)),
    (10362748,10926770,('L4@9959',)),
    (10926771,10926771,('L4@9959','S6E3E@499929')),
    (10926772,11577215,('S6E3E@499929',)),
    (11577216,None,('O597F@499930',)),
)

def concrete(branches):
    B,R=630000,1000000
    menu=value_menu(branches,B,R)
    profile=upper_profile(menu)
    require(tuple(profile)==REFERENCE,("finite re-entry",profile))
    print("PASS. Exact finite envelope at B=630000, R=1000000.")
    for a,b,names in profile:
        print(f"  r={a}..{b or 'infinity'}: {', '.join(names)}")

# Continuous scaling diagram using exclusively rational arithmetic.
HALF=F(1,2)
X1,X2,X3,X4,X5=F(1827,2936),F(203,320),F(1827,1376),F(91,32),F(63,20)
GAMMA=F(58,5)
def rates(x,y):
    a=min(x,HALF)
    b=min(x/63,F(1,20))
    return dict(S=116*a+min(y,104*a),
                L=2752*b+4*min(y,1040*b),
                O=6*min(y,52))

def expected(x,y):
    if x==0:
        return "LOS" if y==0 else "O"
    if x<=HALF:
        h=116*x/5
        return "S" if y<h else "OS" if y==h else "O"
    alpha=(58-2752*x/63)/3
    beta=6912*x/63-58
    delta=128*x/7
    if x<=X1:
        if x==X1 and y==alpha: return "LS"
        return "S" if y<GAMMA else "OS" if y==GAMMA else "O"
    if x<X2:
        if y<alpha: return "S"
        if y==alpha or y==beta: return "LS"
        if y<beta: return "L"
        return "S" if y<GAMMA else "OS" if y==GAMMA else "O"
    if x==X2:
        if y<alpha: return "S"
        if y==alpha: return "LS"
        return "L" if y<GAMMA else "LOS" if y==GAMMA else "O"
    if x<=X3:
        if y<alpha: return "S"
        if y==alpha: return "LS"
    if x<X4:
        return "L" if y<delta else "LO" if y==delta else "O"
    if x==X4 and y>=52: return "LO"
    return "L"

def scale_checks():
    """Check each boundary line, tangency and triple point, plus open cells."""
    require(HALF<X1<X2<X3<X4<X5,"boundary order")
    require(6912<63*116 and F(116,5)<104,"left region")
    require(5872*X1==58*63 and 1040*X2/63<GAMMA,"tangency")
    require(6912*X2/63-58==128*X2/7==GAMMA,"triple crossing")
    require(2752*X3/63==58 and 128*X4/7==1040*X5/63==52,"last crossings")
    knots=[F(0),HALF,X1,X2,X3,X4,X5,F(1000)]
    xs={F(k,100) for k in range(501)}|set(knots)
    for a,b in zip(knots,knots[1:]):
        xs.update([(a+b)/2,a+F(1,10**8),b-F(1,10**8)])
    count=0
    for x in sorted(xs):
        a=min(x,HALF)
        b=min(x/63,F(1,20))
        t=1040*b
        cuts={F(0),104*a,t,F(52),F(1000),GAMMA,116*x/5,
              (58-2752*x/63)/3,6912*x/63-58,128*x/7}
        # Include all actual intersections even if hidden below a third line.
        corners=sorted({F(0),104*a,t,F(52),F(1000)})
        for l,h in zip(corners,corners[1:]):
            left,right=rates(x,l),rates(x,h)
            for A,B in combinations(left,2):
                u,v=left[A]-left[B],right[A]-right[B]
                if u*v<0:
                    cuts.add(l+(h-l)*u/(u-v))
        ys=sorted(t for t in cuts if t>=0)
        for y in ys+[(l+h)/2 for l,h in zip(ys,ys[1:])]:
            score=rates(x,y)
            actual=''.join(sorted(k for k,u in score.items() if u==max(score.values())))
            require(actual==expected(x,y),("scaling",x,y,actual,expected(x,y)))
            count+=1
    print(f"PASS. Scaling diagram checked at {count:,} rational points.")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tables',action='store_true',help='aggregate synchronized ordinary costs')
    parser.add_argument('--ordinary',type=Path,default=BASE/'data/branches.csv.gz')
    parser.add_argument('--counts',type=Path,default=BASE/'advance/budget/data/ray-counts.csv.gz')
    parser.add_argument('--at',type=int,nargs=3,metavar=('B','R','r'))
    args=parser.parse_args()
    if args.tables:
        check_tables(args.ordinary,args.counts)
    cs.reference()
    require(all(f'{i:04b}' in cs.W*2 for i in range(16)), "all four-bit words")
    witness_replays()
    branches=get_branches()
    check_bounds(branches)
    scale_checks()
    concrete(branches)
    if args.at:
        B,R,r=args.at
        if not apply_menu(B,R,r):
            parser.error('outside proved range. See JOINT.md and CORNERS.md.')
        value,names=leaders(value_menu(branches,B,R),r)
        print(f'J_{r}({B},{R})={value}. Maximizing endpoints: {", ".join(names)}.')
        if 'O597F' in str(names):
            print(f'All feasible O597F indices from {min((R-140)//2,max(0,(r-1888+103)//104))} '
                  f'to {(R-140)//2} attain this score.')
        if r==5 and value<=8630:
            print('Finite placements and other ordinary rays may also attain the same value.')
        if r==6 and value==34715 and B>=8605:
            print('Also tied: finite mask 0xB2F3 at (-92,-75).')

if __name__=='__main__':
    main()

