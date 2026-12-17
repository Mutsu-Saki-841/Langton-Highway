"""Support-function increment at a corner, in units of twice x or twice y.

Use only on closed, independently replayed, complete connection trees.
Both incoming and outgoing half-rays tend to minus infinity in the tested
coordinate. A finite table deals with both infinite tails exactly.
"""
from collections import Counter, defaultdict
from pathlib import Path
import sys
import gzip

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'verify'))
from reverse_limit import W, step, check, PHASES


def bases():
    path = []
    x=y=h=0
    for bit in W:
        path.append((x,y,h))
        x,y,h=step(x,y,h,int(bit))
    check((x,y,h)==(-2,2,0),'drift')
    check(len(W)==104,'period')
    def at(t):
        q,i=divmod(t,104)
        a,b,r=path[i]
        return a-2*q,b+2*q,r
    points=set()
    start={}
    for t in range(-4200,104):
        a,b,h=at(t)
        if t in PHASES:
            check((a,b) not in points and W[t]=='0','first change')
            start[t]=((a,b,h),points.copy(),max(-2*x for x,y in points),max(2*y for x,y in points))
        points.add((a,b))
    return start


def verify(src):
    fixed=bases()
    count=Counter()
    data=defaultdict(Counter)
    best={}
    for shard in range(3):
        report=(src/f'run-{shard}.txt').read_text(encoding='ascii')
        check('max length' in report and 'max dead' in report, 'shard status')
        with gzip.open(src/f'leaves-{shard}.txt.gz','rt',encoding='ascii') as file:
            for row in file:
                start,heading,cost,t,word=row.split()
                i,h,q=int(start),int(heading),int(cost)
                check(len(word)==int(t) and word.endswith(7*W),'closure')
                count[h]+=1
                if not h:
                    # A straight connector cannot lie at an exposed end.
                    continue
                (x,y,g),seen,U,V=fixed[i]
                fresh=set()
                D=E=-10**6
                n=0
                for bit in word:
                    U=max(U,-2*x)
                    V=max(V,2*y)
                    if (x,y) not in fresh and (x,y) not in seen:
                        check(y-x>=-130,'runup')
                        fresh.add((x,y))
                        if bit=='1':
                            D=max(D,-2*x)
                            E=max(E,2*y)
                            n+=1
                    x,y,g=step(x,y,g,int(bit))
                check(g==h and n==q and n>=11, 'heading and imports')
                # The next period and all later periods go down four units
                # each time in the tested functional. The incoming periods
                # before the stored ones are similarly dominated.
                axes=[]
                if h in (1,2):axes.append(('-2x',U-D))
                if h in (2,3):axes.append(('+2y',V-E))
                for label,delta in axes:
                    check(0<=delta and delta%2==0, 'gain')
                    data[h,label,q][delta]+=1
                    if (h,label) not in best or delta>best[h,label][0]:
                        best[h,label]=(delta,i,q,word[:-728])
    print('source',src.name,'leaves',sum(count.values()),'heading totals',[count[i] for i in range(4)])
    print('heading functional charge count min max histogram')
    for (h,s,q),hist in sorted(data.items()):
        print(h,s,q,sum(hist.values()),min(hist),max(hist),sorted(hist.items()))
    for k,(g,i,q,prefix) in sorted(best.items()):
        print('witness',*k,'gain',g,'phase',i,'charge',q,'before seven periods',prefix or '(empty)')
    print('maximum gain',max(v[0] for v in best.values()))


if __name__=='__main__':
    verify(Path(sys.argv[1]))
