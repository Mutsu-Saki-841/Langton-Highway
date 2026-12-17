"""One radius threshold for all window lengths, including varying r.
Exhaustive integer comparisons; no sampling or floating-point routines.
"""
import argparse,gzip,json,itertools
from pathlib import Path

from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
import precision,sections,uniform,maximal,players,winner,slopes
from sections import ROOT,need,f
from maximal import solve,radii
from uniform import CHAMPS
from project import ROOT as SPECTRUM
REPO=SPECTRUM.parents[2]/'research'/'advance'
from envelope import G0
ZERO=(0,0,0)
players.BASE['G']=(*G0,504386,46,33580,'inner-0720-deferred')
def winner_data():
    return tuple((winner.val('G',0,r),winner.val('G',1,r)-winner.val('G',0,r))
                 for r in (*range(5,22),46))
@lru_cache(4)
def wheel_rows(k,directory,head):
    rows=gzip.decompress((directory/(k+'.txt.gz')).read_bytes()).splitlines()
    need(rows[0]==head)
    words=[];w=defaultdict(list)
    for s in rows[1:-1]:
        if s.startswith(b'W '):
            _,n,v=s.split()
            need(len(words)==int(n) and len(v)>0 and not set(v)-{48,49},k,n)
            words.append(v)
        if s.startswith(b'G '):
            i,j,u=map(int,s[2:].split())
            need(i>=0 and 0<=j<3 and 0<=u<len(words),k,i,j,u)
            w[i,j].append(words[u])
    return w
def loose(cost,axes,rad):
    choose=tuple((m,q,g) for g,(_,m,q) in zip(cost,axes) if g)
    if not choose:return 0,0,1
    t=solve(tuple((g,m,q) for m,q,g in choose))
    if len(choose)==1:r=max(rad[j] for j in range(3) if choose[0][0]>>j&1)
    else:
        r=min(rad[j] for j in range(3) if any(m>>j&1 for m,q,g in choose))
        common=[rad[j] for j in range(3) if all(m>>j&1 for m,q,g in choose)]
        if common:r=max(common)
    return t.numerator,r,t.denominator

class Middle:
    """Against C and G at the 21 block ends covering 476..1410."""
    def __init__(self,a):
        self.directory=a.directory
        self.records=lambda name: players.records(name,a.ratings,a.folder)
        self.stats=Counter()
        self.c=tuple(winner.val('C',0,r) for r in range(5,22))
    @staticmethod
    @lru_cache(131072)
    def lower(n,r):
        return max(winner.val('G',n,r),winner.val('C',0,r))
    def row(self,p,s,axes,rad,k,head):
        self.stats['seen']+=1
        if max(rad)>1410 or (not any(p.de) and p.entry<self.c[0]):return
        for tag,v,ax in [('C',0,()),('D',832,((-1,3,1),)),('G',33580,((-1,3,23),))]:
            if s==players.sites(tag,0) and axes==ax and p.de==(v,0,0):
                need(p==self.records(tag)[1])
                self.stats[tag]+=1
                return
        # All charts strictly below C in the 16 short coordinates.
        def gain(v,R):
            if not any(v):return 0
            if sum(x>0 for x in v)==1:
                i=next(j for j,w in enumerate(v) if w)
                _,mask,q=axes[i]
                h=max(rad[j] for j in range(3) if mask>>j&1)
                return v[i]*((R-h)//(2*q))
            num,h,den=loose(v,axes,rad)
            return (num*(R-h))//den
        if any(p.grad):
            for j,v in enumerate(zip(*p.prices)):
                need(p.value[j]+gain(v,1410)<self.c[j],k,p,s,'short',j+5)
        else:need(all(x<y for x,y in zip(p.value[:16],self.c)),k,p,s)
        if p.entry+gain(p.de,1410)<self.c[16]:return
        self.stats['long']+=1
        need(all(h>=25 for h,c in p.live))
        for n in range(max(1,(max(rad)-399)//46),22):
            R=444+46*n
            if R<max(rad):continue
            e=p.entry+gain(p.de,R)
            if e<self.lower(n,21):continue
            self.stats['blocks']+=1
            g=gain(p.grad,R)
            if p.value[17]+g>=self.lower(n,21):
                # Use the exact increments and, if necessary, A's short table.
                self.stats['cyclic']+=1
                w=wheel_rows(k,self.directory,head)
                for j,on in enumerate(p.active):
                    if on:need(sum(map(len,w.get((p.leaf,j),())))==p.grad[j],k,p.leaf,j,p.grad[j])
                need(min(h for h,c in p.live)>=25)
                for r in range(21,46):
                    v=tuple(sum(slopes.cost(u,r) for u in w[p.leaf,j]) if p.grad[j] else 0 for j in range(3))
                    base=p.value[17]
                    if s==CHAMPS[0] and axes==((-1,3,23),):
                        need(p==self.records('A')[1])
                        base=winner.val('A',0,r)
                    need(base+gain(v,R)<self.lower(n,r),k,p,s,n,r)
            need(p.value[18]+g+sum(max(0,119-h) for h,c in p.live)<self.lower(n,46),k,p,s,n,'46..140')
            # Each term min(X-h,c.t) increases by at most one per step.
            # The upper envelope below has Lipschitz constant L.
            inc=[(h,gain(c,R)) for h,c in p.live]
            L=len(inc)+len(p.fixed)
            need(L>=1)
            r=141
            while True:
                b=self.lower(n,r)
                if e<b:break
                x=r-21
                top=p.entry+g+sum(min(x-h,y) for h,y in inc)-sum(max(0,h-x) for h in p.fixed)
                gap=b-top
                need(gap>0 and r<1000000,'long',s,p,k,n,r,gap)
                if all(x>=h+y for h,y in inc) and max(p.fixed)<=x:break
                self.stats['cuts']+=1
                r+=1+(gap-1)//L
    def unlisted(self,a):
        # Use the maxima actually reported by shortword, not its loose
        # trigger values. Check each of the four inequalities.
        bar=[0]*4
        for k,n in sections.families.items():
            for i in range(n):
                path=a.brief/k/f'{i:04d}.txt'
                if a.partial and not path.exists():continue
                v=path.read_text('ascii').splitlines()[-1].split()
                need(v[0]=='short' and len(v)==9,path)
                for j,x in enumerate(map(int,v[-4:])):bar[j]=max(bar[j],x)
        need(all(x<y for x,y in zip(bar,self.c)))
        need(self.c[4]>381636 and self.c[16]>381636+24*14676)
        need(winner.val('C',0,14697)==winner.val('C',0)>381636+416*1410)
        need(self.c[16]>267793+260*1410)
        need(self.c[4]>246479 and all(y>x for x,y in zip((7501,29901,57247,92461),self.c)))
        print('omitted short maxima',*bar)

class Batch:
    def __init__(self,a):
        self.directory=a.directory
        self.records=lambda name: players.records(name,a.ratings,a.folder)
        self.middle=Middle(a)
        n=a.n
        self.n=n
        self.rmax=444+46*n
        self.w=winner_data()
        self.b=tuple(h+n*s for h,s in self.w)
        self.d=tuple(s for h,s in self.w)
        self.margin={};self.trouble=Counter()
        self.rows=[];self.passports=Counter()
        self.en=504386+33580*n
        self.h=tuple(h+2392*n for h in (19916,19578,19456,18554))
    def test(self,base,slope,pivot,axes,rad,tag):
        if not any(slope):
            gap=pivot[0]-base
            if gap<=0:return False
            if tag not in self.margin or gap<self.margin[tag]:self.margin[tag]=gap
            return True
        c,h,u=loose(slope,axes,rad)
        w,v=pivot
        slack=(w-base)*u-c*(self.rmax-h)
        jump=v*u-c*46
        if slack<=0 or jump<0:return False
        if not tag in self.margin or self.margin[tag]*u>slack:self.margin[tag]=F(slack,u)
        return True
    def long(self,p,d,axes,rad):
        k=len(p.live)
        w=self.en-sum(self.h[:d])-615
        v=33580-2392*d
        # Subtract any d listed good runs, or a fractional selection
        # of total weight <=d. The end of a run need never be guessed.
        def test(l,s):
            b=p.entry-l
            return self.test(b,tuple(x-y for x,y in zip(p.de,s)),(w,v),axes,rad,1000+d)
        top=sorted(list(p.live)+[(h,ZERO) for h in p.fixed],reverse=True)
        selected=top[:d]
        if test(sum(h for h,g in selected),tuple(sum(c[j] for _,c in selected) for j in range(3))):return True
        if not k or d==0:return False
        share=F(min(d,k),k)
        if test(share*sum(h for h,g in p.live),tuple(share*(x-y) for x,y in zip(p.de,p.grad))):return True
        for group in itertools.combinations(top,d):
            if test(sum(h for h,g in group),tuple(sum(c[j] for h,c in group) for j in range(3))):return True
        return False
    def row(self,p,l,k,head):
        s=f.sample(l,p,ZERO)
        axes=l.axes
        rad=radii(s)
        self.passports['tested']+=1
        self.middle.row(p,s,axes,rad,k,head)
        if any(p.grad):self.passports['growing']+=1
        if s==G0 and axes==((-1,3,23),) and p.de==(33580,0,0):
            self.passports['goalG']+=1
            need(p==self.records('G')[1])
            need(p.value[:18]==tuple(h for h,v in self.w) and p.prices[0]==self.d[:16])
            return
        if s in CHAMPS and axes==((-1,3,23),) and p.de==(32660,0,0):
            z=CHAMPS.index(s);self.passports['goal'+str(z)]+=1
            need(p.value[:16]==tuple(uniform.short_values(z)[:16]))
            need(p==self.records('AB'[z])[1])
            return
        isC=s==players.sites('C',0) and not axes and p.entry==970254
        if isC:
            self.passports['third']+=1
            need(p==self.records('C')[1] and not p.live)
            need(all(winner.val('C',0,r)<winner.val('G',self.n,r) for r in range(5,46)))
        trouble=[]
        costs=tuple(zip(*p.prices))
        for j in range(16):
            if not self.test(p.value[j],costs[j],(self.b[j],self.d[j]),axes,rad,5+j):
                trouble.append(5+j)
        # r=21..45 and 46..140. Use the smaller window for the winner,
        # and exact base at the larger window for its competitor.
        for pos,r,x in [(16,21,25),(17,46,119)]:
            if isC and pos==16:continue
            b=p.value[pos+1]+sum(max(0,x-h) for h,c in p.live)
            if not self.test(b,p.grad,(self.b[pos],self.d[pos]),axes,rad,r):
                # Recover exact cyclic increments for the few near-parallel rivals.
                if (len(axes)==1 and axes[0][2]==23 and p.grad==(24012,0,0)
                        and p.active[0] and min(h for h,c in p.live)>=119):
                    w=wheel_rows(k,self.directory,head)[p.leaf,0]
                    need(sum(map(len,w))==24012)
                    a,b0=(21,46) if pos==16 else (46,141)
                    need(all(sum(slopes.cost(u,j) for u in w)==winner.val('G',1,j)-winner.val('G',0,j)
                             for j in range(a,b0)))
                    d0=max(rad[j] for j in range(3) if axes[0][1]>>j&1)
                    extra=max(0,(444-d0)//46)
                    need(b+24012*extra<winner.val('G',0,r))
                    self.passports['parallel'+str(r)]+=1
                else:trouble.append(r)
        for d in range(5):
            if not self.long(p,d,axes,rad):trouble.append(1000+d)
        if trouble:
            self.rows.append((k,trouble,p,s,l))
            self.trouble.update(trouble)
def scan(a):
    tests=Batch(a)
    for file in sorted(a.ratings.glob('*.txt.gz')):
        k,i,j=file.name.split('.')[0].split('-')
        v=precision.labels(a,k,int(i),j)
        data=gzip.decompress(file.read_bytes()).splitlines()
        need(data[0]+b'\n'==sections.auth(v)[1],file)
        loc=[f.location(x) for x in v]
        for line in data[1:-1]:
            p=precision.parse(line)
            tests.row(p,loc[p.leaf],file.name.split('.')[0],data[0])
    print('tests',dict(tests.passports),'first radius',tests.rmax-45,'first block ends',tests.rmax)
    print('failures of sufficient test',len(tests.rows),dict(tests.trouble))
    print('margins',[(i,str(m)) for i,m in sorted(tests.margin.items())])
    for k,tr,p,s,l in tests.rows[:8]:
        print(k,tr,'leaf',p.leaf,'base',p.base,'R',radii(s),'E',p.entry,'de',p.de,'axes',l.axes)
    tests.middle.unlisted(a)
    print('middle',dict(tests.middle.stats))
    need(tests.middle.stats['seen']==tests.passports['tested'])
    need(all(tests.middle.stats[k]==1 for k in 'CDG'))
    return tests
def modest(a):
    # The older theorem identifies the short-window maximizer among
    # all configurations with at most two contacts (not only nearby ones).
    maximal.second(a)
    two=json.loads((a.advance/'pair'/'profiles.json').read_text('ascii'))['two']
    cap=tuple(two['short'][:4]);z=two['E']-sum(n*max(0,h-20) for h,n in two['hist'])
    need(cap==(7501,29901,57247,92461) and z==246479)
    need(all(x<winner.val('G',22,r) for r,x in enumerate(cap,5)))
    need(z<winner.val('G',22,9) and 260*46<winner.val('G',1,21)-winner.val('G',0,21))
    # A(k) dominates B(j) at every admissible j <= k+2.
    a=winner.TABLE['A'];b=winner.TABLE['B']
    need(518-382<3*46 and a[2]==b[2]==32660)
    need(a[1]-b[1]-2*b[2]>sum(a[4]) and a[6]==b[6])
    need(sorted(a[5])==sorted((h+2*g,g,u,v) for h,g,u,v in b[5]))
    for r in range(5,46):
        need(winner.val('A',0,r)>winner.val('B',2,r))
        need(winner.val('A',1,r)-winner.val('A',0,r)==winner.val('B',1,r)-winner.val('B',0,r)>0)
    for k in 'ABG':
        v=winner.TABLE[k]
        need(v[3]>sum(v[6]) and v[2]==v[3]+sum(x[1] for x in v[5]))
        need(all(x[0]>=119 for x in v[5]))
    print('two-contact short maxima',*cap,z,'A/B long margin',a[1]-b[1]-2*b[2]-sum(a[4]))
def main():
    p=argparse.ArgumentParser(description=__doc__);precision.arguments(p)
    p.add_argument('--advance',type=Path,default=REPO)
    p.add_argument('--n',type=int,default=22)
    a=p.parse_args();a.bank=a.archive;a.exe=None
    if a.partial:print('PARTIAL.')
    need(a.n>=22 and (a.partial or a.n==22))
    modest(a)
    for kind in 'ABCDG':
        rec=players.records(kind,a.ratings,a.folder)
        need(rec[1].value[:17]==tuple(winner.val(kind,0,r) for r in range(5,22)))
        need(rec[1].prices[0]==tuple(winner.val(kind,1,r)-winner.val(kind,0,r) for r in range(5,21)))
        need(rec[2].decode() in (ROOT/('G.txt' if kind=='G' else 'four.txt')).read_text(encoding='ascii').splitlines())
    v=winner.TABLE['G']
    need(sum(max(h-120,0) for h in v[4])==615 and max(v[6])<120)
    need(sorted(v[5],reverse=True)==[(h,2392,0,0) for h in (19916,19578,19456,18554)])
    for d in range(5):
        w=504386+33580*a.n-sum(h+2392*a.n for h in (19916,19578,19456,18554)[:d])-615
        p=F(416*(24-d),24)
        gap=w-381636-p*(444+46*a.n)
        need(gap>0 and 33580-2392*d>46*p)
        print('unlisted case',d,'gap',gap)
    need(381636<426743 and 267793+260*1456<875033)
    need(all(winner.val('G',22,r)>x for r,x in enumerate((23102,98346,194077,313990),5)))
    need(winner.val('G',22,9)==426743 and winner.val('G',22,21)==875033)
    total=Counter()
    if not a.partial:
        # All branches left out by the first pass must have T<=381636
        # and ring LP cofactor <=416. Verify these ranges explicitly.
        maxima=Counter()
        for k,n in sections.families.items():
            for i in range(n):
                item=sections.dual.job(a,k,i)
                need(not item["large"] and item["max_time"]<=381636 and item["max_rate"]<=4*416,k,i)
                for z in ("max_time","max_rate"):
                    maxima[z]=max(maxima[z],item[z])
        print("omitted maxima",dict(maxima))
        for k,n in sections.families.items():
            for i in range(n):
                for z in ('main','deferred','short'):
                    total.update(precision.run(a,k,i,z))
        need(total['jobs']==len(list(a.ratings.glob('*.txt.gz'))))
        print('archive',dict(total))
    tests=scan(a)
    if not a.partial:
        need(tests.passports['goal0']==tests.passports['goal1']==tests.passports['third']==tests.passports['goalG']==1)
        need(total['charts']==tests.passports['tested'] and not tests.rows)
if __name__=='__main__':main()
