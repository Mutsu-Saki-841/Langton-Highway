"""Prepare the adjacent-turn test, using the q<=21 closed leaves.

Every unknown reversal of cost >=22 is relaxed to every even shift of
absolute value at least 12, with a periodic cutoff justified in branches.md.
"""
from collections import Counter,defaultdict
import argparse
import gzip
from pathlib import Path
from replay import W,step,runup,check


def catalogue(total):
    headers=runup()
    straight=defaultdict(set)
    counts=Counter()
    imports=defaultdict(lambda:99)
    details=defaultdict(list)
    reversal=defaultdict(lambda:99)
    templates=[]
    for shard in range(3):
        for row in gzip.open(f'q21/leaves-{shard}.txt.gz','rt'):
            phase,h,q,t,bits=row.split()
            phase,h,q=map(int,(phase,h,q))
            if h!=2 and q>min(21,max(20,total-30)):
                continue
            check(bits.endswith(W*7),'closure')
            x,y,g,prior=headers[phase]
            painted={}
            rows=[]
            for i,ch in enumerate(bits):
                if i==len(bits)-728:
                    check(h==g,'heading')
                    s=x+y+(4 if h==2 else 0)
                    if h!=0 or q>14 or len(rows)==q:
                        break
                b=int(ch)
                old=painted.get((x,y),prior.get((x,y)))
                check(old is None or b==old,'physical')
                if old is None and b:
                    rows.append(x+y+2)
                painted[x,y]=1-b
                x,y,g=step(x,y,g,b)
                if i>=len(bits)-728 and len(rows)==q:
                    break
            if h==2:
                reversal[s]=min(reversal[s],q)
            if h==0:
                straight[q].add(-s)
                if q<=14:
                    check(len(rows)==q,'imports')
                    imports[q,-s]=min(imports[q,-s],sum(abs(r)<=5 for r in rows))
                    details[q,-s].append(tuple(sorted(-r for r in rows)))
            templates.append((h,q,s,W[:phase]+bits[:-728]))
            counts[h==2]+=1
    print('Turns by role A B',counts[True],counts[False])
    print('Minimum reversal costs',sorted(reversal.items()))
    print('Minimum in-band imports on straight B of cost <=14',sorted(imports.items()))
    for key in sorted(details):
        print('Straight B',key,'all relative import rows',sorted(details[key]))
    check(counts==Counter({True:43078,False:(33757 if total>=51 else 12883)}),'leaf count')
    check(min(v for (q,s),v in imports.items() if q<=13)>=4,'imports on B')
    check(max(abs(u) for shifts in straight.values() for u in shifts)<=24,'straight range')
    for q,u in sorted(straight.items()):
        print('B shifts',q,sorted(u))
    return templates,straight,reversal


def generate(total,output):
    templates,straight,reversal=catalogue(total)
    # For all |t|>142 and either residue modulo 4, the result coincides
    # locally with a representative of the same sign at 140 or 142.
    dcost={t:min(22,reversal.get(t,22)) for t in range(-142,143,2) if abs(t)>=12}
    near={}
    far={}
    for h,q,s,word in templates:
        if h==2:
            role='A'
            key=q,s
            if key in near:
                continue
            options={}
            for b,shifts in straight.items():
                for u in shifts:
                    for t,d in dcost.items():
                        r=total-q-b-d
                        k=u-t
                        if r>=0 and abs(k)>=12 and abs(k+s)>=12:
                            options[k]=max(options.get(k,-1),r)
            near[key]=options
        elif q not in far:
            far[q]={-t:total-15-q-d for t,d in dcost.items() if total>=15+q+d}
    # Older turn B of unknown orientation is already covered by its leaves.
    # Older A at q>=22 is handled separately in the proof.
    for (q,s),options in sorted(near.items()):
        if options:
            print('A',q,s,len(options),'allowed offsets by extra',sorted(Counter(options.values()).items()))
    for q,options in sorted(far.items()):
        print('B',q,len(options),'allowed offsets by extra',sorted(Counter(options.values()).items()))
    count=Counter()
    with output.open('w',encoding='ascii',newline='\n') as stream:
        for h,q,s,word in templates:
            role='A' if h==2 else 'B'
            options=near[q,s] if h==2 else far[q]
            if not options:
                continue
            print(role,q,h,s,word,len(options),
                  *(f'{k} {r}' for k,r in sorted(options.items())),file=stream)
            count[role,'templates']+=1
            count[role,'cases']+=len(options)
        # Absence of any older read near E.
        print('N',0,0,0,'X',1,0,total-41,file=stream)
        print('END',sum(count[r,'templates'] for r in ('A','B'))+1,file=stream)
    print('Totals',sorted(count.items()))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    parser.add_argument('total',type=int,choices=(47,48,49,50,51),default=50,nargs='?')
    opt=parser.parse_args()
    generate(opt.total,opt.output)
