"""Independent, small replay of every successful closure and its geometry.

This does not claim to independently enumerate the dead branches of tree.py.
No C include or C geometry routine is used here.
"""
from collections import Counter, defaultdict
import gzip
import hashlib
import re
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110"
STEPS=((0,1),(1,0),(0,-1),(-1,0))
GOOD={(W+W)[i:i+8] for i in range(104)}
PHASES=[14,27,32,60,61,62,75]


def check(x,info):
    if not x:
        raise ValueError(info)


def step(x,y,h,b):
    h=(h+1-2*b)%4
    u,v=STEPS[h]
    return x+u,y+v,h


def runup():
    x=y=h=0
    pos=[]
    for b in W:
        pos.append((x,y,h))
        x,y,h=step(x,y,h,int(b))
    check((x,y,h)==(-2,2,0),'displacement')
    check(len({(W+W)[p:p+20] for p in range(104)})==104, 'phases')
    check(min(y-x for x,y,h in pos)==0 and max(y-x for x,y,h in pos)==10,'longitudinal')
    check(min(x+y for x,y,h in pos)==-7 and max(x+y for x,y,h in pos)==3,'transverse')
    board={}
    cost=0
    results={}
    for j in range(-40*104-40,104):
        n,i=divmod(j,104)
        a,b,h=pos[i]
        x,y=a-2*n,b+2*n
        bit=int(W[i])
        if j>=0 and (x,y) not in board and (W[-7:]+W[:i])[-7:]+'1' in GOOD:
            check(bit==0 and cost==22,'candidate')
            results[i]=(x,y,h,board.copy())
        check(board.get((x,y),bit)==bit,'physical runup')
        if (x,y) not in board:
            cost+=bit
        board[x,y]=1-bit
    check(list(results)==PHASES,'heads')
    print("First changes (phase, transverse, longitudinal)",[(p,x+y,y-x) for p,(x,y,h,b) in results.items()])
    return results


def verify(path):
    heads=runup()
    leaves=Counter()
    stats=Counter()
    nodecount=0
    extra=defaultdict(int)
    minima=defaultdict(lambda:[99]*11)
    seen=set()
    seen_11=[]
    max_prefix=0
    witness={}
    wide=[]
    limits=Counter()
    found=re.fullmatch(r'q(\d+)(?:-plain)?',path.name)
    check(found is not None,'name the budget directory qNN or qNN-plain')
    cap=int(found[1])
    for part in range(3):
        report=(path/f'run-{part}.txt').read_text(encoding='ascii')
        n,d,dead,low=map(int,re.search(r"nodes (\d+)  max length (\d+)  max dead (\d+)  lower bound f (-?\d+)",report).groups())
        check(0<d<3500 and 0<dead<3500 and low>=-130,'reported guards')
        split=[(int(p),int(cnt)) for p,cnt in re.findall(r'phase +(\d+)  nodes (\d+)',report)]
        check([p for p,cnt in split]==PHASES and sum(cnt for p,cnt in split)==n,'shards')
        for p,cnt in split:
            check((cnt>0)==(part==(1 if p==60 else 2 if p==62 else 0)),'phase partition')
        nodecount+=n
        byshard=Counter()
        src=path/f'leaves-{part}.txt.gz'
        hsh=hashlib.sha256()
        with gzip.open(src,'rb') as f:
            for line in f:
                hsh.update(line)
                s=line.decode('ascii').split()
                phase,target,cost,t=map(int,s[:4])
                word=s[4]
                check(len(s)==5 and len(word)==t and t>=728 and word.endswith(7*W),'terminal word')
                check((1 if phase==60 else 2 if phase==62 else 0)==part,'phase assignment')
                check(word[0]=='1' and (phase,word) not in seen,'duplicate')
                seen.add((phase,word))
                x,y,h,earlier=heads[phase]
                code=(W[-7:]+W[:phase])[-7:]
                painted={}
                imports=[]
                locations=[]
                for c in word:
                    check(code+c in GOOD,'eight-legality')
                    code=code[1:]+c
                    p=x,y
                    check(y-x>=-130,'discarded contacts')
                    b=int(c)
                    old=painted.get(p,earlier.get(p))
                    check(old is None or b==old,'colour')
                    if old is None and b:
                        imports.append(p)
                    painted[p]=1-b
                    locations.append(p)
                    x,y,h=step(x,y,h,b)
                check(target==h and len(imports)==cost and 11<=cost<=cap, 'header')
                a,b=((-1,1),(1,1),(1,-1),(-1,-1))[h]
                level=a*x+b*y
                check(all(a*i+b*j<level-20 for i,j in locations[:-728]),'clearance')
                if h!=2:
                    check(all(a*i+b*j<level-20 for i,j in earlier),'earlier points')
                else:
                    check(level>=22 and cost>=15,'return')
                    shift=x+y+4
                    stats[cost,shift]+=1
                    left=min(-7,shift-7)
                    right=max(3,shift+3)
                    over=max(max(left-i-j,i+j-right) for i,j in locations)
                    extra[cost]=max(extra[cost],over)
                    limits[cost,shift]=max(limits[cost,shift],over)
                    if shift==-24 and cost==21:
                        wide.append(([i+j+2 for i,j in imports],over))
                    for r in range(11):
                        num=sum(left+r<=i+j<=right-r for i,j in imports)
                        minima[cost][r]=min(minima[cost][r],num)
                    witness.setdefault((cost,shift),(phase,word[:-728]))
                if cost==11:
                    # W[:14] shifts the outgoing ray. The difference is
                    # immediately followed by the rest of the new W^7.
                    seen_11.append((phase,word))
                byshard[cost,target]+=1
                leaves[cost,target]+=1
                max_prefix=max(max_prefix,t-728)
        print('Shard',part,'nodes',n,'leaves',sum(byshard.values()),'text sha256',hsh.hexdigest())
        for line in report.split("heading 3")[1].split("cost")[0].strip().splitlines():
            k,*row=map(int,line.split())
            check([byshard[k,j] for j in range(4)]==row,'header totals')
    print("All nodes",nodecount,"leaves",len(seen),"longest prefix before W^7",max_prefix)
    print("q   headings 0,1,2,3   offsets:counts   overhang   minimum imports by margin 0..10")
    for k in sorted({k for k,j in leaves}):
        print(k,[leaves[k,j] for j in range(4)],dict(sorted((s,n) for (q,s),n in stats.items() if q==k)),extra[k],minima.get(k))
    check(seen_11==[(14,7*W)],'the unique 11-site connection')
    if cap>=20:
        check(leaves[12,0]+leaves[12,1]+leaves[12,2]+leaves[12,3]==0,"no cost 12")
        check([leaves[20,h] for h in range(4)]==[1067,29,9368,6927],"q20 outcomes")
        check(stats[15,-12]==1 and sum(v for (q,s),v in stats.items() if q==15)==1,"minimum shift")
        check(all(q>=15 and s%2==0 and abs(s)>=12 and
                  (q>=22 or -2*(q-9)<=s<=-12 or (q==21 and s==14))
                  for q,s in stats),"shift bound")
        check(max(a for q,a in extra.items() if q<=20)<=4 and
              min(v[3] for q,v in minima.items() if q<=20)>=14,"overhang and margin")
        if cap==20:
            check(sum(leaves.values())==25998 and nodecount==614757093725,"full reference counts")
    if max(k for k,_ in leaves)>=19:
        prior=[[1,0,0,0],[0,0,0,0],[3,0,0,7],[5,0,0,28],[9,1,1,42],[29,0,28,133],
               [75,2,195,384],[173,4,778,932],[440,11,2745,2581]]
        check([[leaves[k,j] for j in range(4)] for k in range(11,20)]==prior,'prior census')
        print("Old q<=19 heading counts agree")
    if cap>=21:
        print("q21 overhang by shift",sorted((s,c) for (q,s),c in limits.items() if q==21))
        print("Import rows around incoming centre for 24-spacing",wide)
        check(stats[21,14]>=1 and stats[21,-24]>=1,"exceptional offsets")
        print("First positive offset witness",witness[21,14])
        print("First widest offset witness",witness[21,-24])
        by_cost=[]
        for a in range(15,22):
            radius=max(0,extra[a]-1)
            by_cost.append((a,radius,min(minima[d][radius] for d in range(15,22))))
        print("A cost, protected margin, minimum protected D imports",by_cost)
        print("Disjoint-span minimum sum",min(a+15+c for a,r,c in by_cost))
        check(min(a+15+c for a,r,c in by_cost)>44,"insufficient span bound")
        if wide:
            wide=[(rows,o) for rows,o in wide if len(rows)==21]
            e=max(o for rows,o in wide)
            old=min(sum(r< -17 or r> -7 for r in rows) for rows,o in wide)
            lo=min(sum(r-12< -29-e or r-12>5+e for r in rows) for rows,o in wide)
            hi=min(sum(r+12< -29-e or r+12>5+e for r in rows) for rows,o in wide)
            print("Wide gap minima: old band / lower interlace / upper interlace",old,lo,hi)
            check(15+15+old>44 and 21+15+lo>44 and 21+22+hi>44,"interlacing bound")
    if cap>=22:
        print("Additional closures require a separate residual-continuation proof.")
        print("q22 overhang by shift",sorted((s,c) for (q,s),c in limits.items() if q==22))
    print("Every leaf replayed.")
    return witness


if __name__=='__main__':
    verify(HERE/(sys.argv[1] if len(sys.argv)>1 else "q20"))
