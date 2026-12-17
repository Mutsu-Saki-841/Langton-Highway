"""Both transverse gains with imports restricted to the two arm bands.

Run after replay.py. This reuses the completed closures only. At budget 22 a
second minimal insertion may follow the first 11-site return after the seven
standard exit periods. Its transverse profile is explicitly included.
"""
from collections import Counter
import gzip
from pathlib import Path
import sys
from replay import W,runup,check,step


def shape(seed,heading,cost,word):
    x,y,h,board=seed
    added={}
    paid=[]
    lo,hi=-5,5
    check(word.endswith(7*W),'standard exit')
    shift=None
    for i,ch in enumerate(word):
        if i==len(word)-728:
            check(h==heading,'heading')
            shift=x+y+(4 if heading==2 else 0)
            if len(paid)==cost:
                break
        z=x,y
        b=int(ch)
        old=added.get(z,board.get(z))
        check(old is None or old==b,'physical reading')
        r=x+y+2
        if b and old is None:
            paid.append(r)
        lo,hi=min(lo,r),max(hi,r)
        added[z]=1-b
        x,y,h=step(x,y,h,b)
        if shift is not None and len(paid)==cost:
            break
    check(shift is not None and len(paid)==cost,'missing imports')
    check(abs(paid[0])<=5,'first deviation not in the inbound band')
    return shift,min(lo,shift-5),max(hi,shift+5),sorted(paid)


def profile(directory):
    heads=runup()
    counts=Counter()
    best={}
    twin=set()
    def add(h,cost,info,s,lo,hi,paid):
        accepted=[r for r in paid if min(abs(r),abs(r-s))<=5]
        check(accepted,'empty arm imports')
        gains=(hi-max(accepted),min(accepted)-lo,hi-max(paid),min(paid)-lo)
        counts[h,cost]+=1
        for i,g in enumerate(gains):
            key=(h,cost,i)
            if key not in best or best[key][0]<g:
                best[key]=(g,info,s,lo,hi,paid)

    for shard in range(3):
        with gzip.open(directory/f'leaves-{shard}.txt.gz','rt') as file:
            for number,row in enumerate(file,1):
                phase,h,cost,t,word=row.split()
                if h not in ('0','2'):
                    continue
                h,cost,phase=int(h),int(cost),int(phase)
                check(len(word)==int(t),'length')
                s,lo,hi,paid=shape(heads[phase],h,cost,word)
                add(h,cost,(shard,number,phase),s,lo,hi,paid)
                if cost==11:
                    check(h==0 and phase==14 and s==2,'minimal insertion')
                    twin.add((lo,hi,tuple(paid)))
    if max(c for _,c in counts)==22:
        check(len(twin)==1,'unaccounted 11-site insertions')
        lo,hi,paid=twin.pop()
        add(0,22,'two delayed 11-site insertions',4,lo,hi+2,
            sorted((*paid,*(r+2 for r in paid))))
    print('Directory',directory.name)
    print('heading, cost, count, arm gains (+,-), unrestricted gains (+,-)')
    for (h,cost),n in sorted(counts.items()):
        print(h,cost,n,*(best[h,cost,i][0] for i in range(4)))
    print('extremizers: gain, (shard,line,phase), shift, min, max, import rows')
    for h in (0,2):
        for i in (0,1):
            k=max((k for k in best if k[0]==h and k[2]==i),key=lambda k:best[k][0])
            print(k,best[k])


if __name__=='__main__':
    profile(Path(sys.argv[1]) if len(sys.argv)>1 else Path('q21'))
