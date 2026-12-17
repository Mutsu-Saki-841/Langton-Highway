"""Sharp transverse overshoot of archived U-turns, relative to paid imports.

Coordinates are y=x0+y0+2 (inbound centre at y=0), x=y0-x0.
Run after replay.py. No dead search branches are visited.
"""
from collections import Counter
import gzip
from pathlib import Path
import sys
from replay import W,runup,check,step


def profile(directory):
    heads=runup()
    hist=Counter()
    details={}
    best={}
    for shard in range(3):
        with gzip.open(directory/f'leaves-{shard}.txt.gz','rt') as file:
            for number,row in enumerate(file,1):
                phase,h,cost,t,word=row.split()
                if h!='2':
                    continue
                phase,cost=int(phase),int(cost)
                x,y,h,previous=heads[phase]
                mask={}
                paid=[]
                low,high=-5,5
                check(word.endswith(7*W) and len(word)==int(t),'standard exit')
                shift=None
                for i,ch in enumerate(word):
                    if i==len(word)-728:
                        check(h==2,'reversal')
                        shift=x+y+4
                        if len(paid)==cost:
                            break
                    z=x,y
                    b=int(ch)
                    old=mask.get(z,previous.get(z))
                    check(old is None or old==b,'physical turn')
                    r=x+y+2
                    if b and old is None:
                        paid.append(r)
                    low=min(low,r)
                    high=max(high,r)
                    mask[z]=1-b
                    x,y,h=step(x,y,h,b)
                    if shift is not None and len(paid)==cost:
                        break
                check(shift is not None and len(paid)==cost,'missing imports')
                low,high=min(low,shift-5),max(high,shift+5)
                g=(high-max(paid), min(paid)-low)
                hist[g]+=1
                for k,value in enumerate(g):
                    i=(cost,k)
                    if i not in details or value>details[i]:
                        details[i]=value
                    if k not in best or value>best[k][0]:
                        best[k]=value,shard,number,phase,cost,shift,low,high,sorted(paid)
    print('Directory',directory.name,'total',sum(hist.values()))
    print('Gain pair (+y,-y) and count',sorted(hist.items()))
    for cost in sorted({q for q,_ in details}):
        print('cost',cost,'maxima',details[cost,0],details[cost,1])
    for k in (0,1):
        print(('positive','negative')[k],': gain, shard, line, phase, cost, shift, low, high, rows',best[k])


if __name__=='__main__':
    profile(Path(sys.argv[1]) if len(sys.argv)>1 else Path('q21'))
