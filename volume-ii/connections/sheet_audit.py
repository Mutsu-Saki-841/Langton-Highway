"""Cross-check selected cases with the original Cartesian Python verifier.

Use a deterministic sample with small remainders. Exercise both periodic
cutoffs and both signs of large shifts against more distant placements.
"""
import collections
import subprocess
import sys
from pathlib import Path
from replay import PHASES, W, check, step
from meet import probe,old_grid


def incoming():
    x,y,h=32,-32,0
    known={}
    first={}
    for i,b in enumerate(17*W):
        p=i-16*104
        if p in PHASES:
            yield p,(x,y,h),(W+W)[104+p-7:104+p],known.copy(),first.copy()
        known[x,y]=1-int(b)
        if y-x > -58:
            first.setdefault((x,y),int(b))
        x,y,h=step(x,y,h,int(b))


def sample(path):
    have=set()
    for line in path.read_text(encoding='ascii').splitlines():
        data=line.split()
        role=data[0]
        if role not in ('A','B'):
            continue
        q,h,s=map(int,data[1:4])
        body=data[4]
        key=role,q,h,s if h==2 else 0
        if key in have:
            continue
        have.add(key)
        pairs=list(zip(map(int,data[6::2]),map(int,data[7::2])))
        # Include the largest allowance <=3, and both residues at infinity.
        if not any(r<=3 for t,r in pairs):
            continue
        choices=[max((r,t) for t,r in pairs if r<=3)]
        choices += [(r,t) for t,r in pairs if abs(t) in (140,142)]
        yield role,q,h,s,body,sorted(set(choices))


def run(exe,path):
    variants=list(incoming())
    check(len(variants)==7,'entry list')
    rows=list(sample(path))
    selected=path.with_name('selected.dat')
    with selected.open('w',encoding='ascii',newline='\n') as f:
        for role,q,h,s,body,cases in rows:
            print(role,q,h,s,body,len(cases),*(f'{t} {r}' for r,t in cases),file=f)
        print('END',len(rows),file=f)
    result=subprocess.run([str(exe),str(selected)],capture_output=True,text=True,check=True)
    print(result.stdout,end='')
    totals=collections.defaultdict(collections.Counter)
    for role,q,h,s,body,cases in rows:
        board,_=old_grid(h,body)
        cnt=totals[role]
        cnt['templates']+=1
        for allow,t in cases:
            cnt['offsets']+=1
            valid={(x,y) for x in range(-64,65) for y in range(-64,65)
                   if abs(x+y)<=52 and -64<=y-x<=48}
            def model(t0,g):
                d=-4-t0
                a,b=(d-g)//2,(d+g)//2
                return {(x,y):board[x-a,y-b] for x,y in valid if (x-a,y-b) in board}
            for g in range(-144,145,2):
                cnt['frames']+=1
                old=model(t,g)
                if abs(g)>=142:
                    check(old==model(t,g+(4 if g>0 else -4)),'longitudinal cutoff')
                if abs(t)>=140:
                    check(old==model(t+(4 if t>0 else -4),g),'large shift cutoff')
                for variant in variants:
                    depth,nodes=probe(*variant,old,allow)
                    if nodes:
                        cnt['tested']+=1
                        cnt['nodes']+=nodes-1
                        cnt['depth']=max(cnt['depth'],depth)
    for row in result.stdout.splitlines()[1:3]:
        key,*fields=row.split()
        cnt=totals[key]
        values=[cnt[k] for k in ('templates','offsets','frames','tested','nodes','depth')]
        check(values==list(map(int,fields[:6])),(key,values,fields))
    print('Cartesian replays and both periodic cutoffs agreed.')


if __name__=='__main__':
    run(Path(sys.argv[1]).resolve(),Path(sys.argv[2]))
