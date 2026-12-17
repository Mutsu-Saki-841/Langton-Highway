"""First perturbation in bounded depths; arbitrarily far second insertion.

Run python -B bounded.py ./bounded[.exe] ./slabs[.exe].
The other ranges are covered by slabs.py and two_more.py.
"""
from collections import Counter
from pathlib import Path
import subprocess
import sys
from pristine import I, S, V, W, add, rot, check, HEADS
from verify import history, DF
from slabs import N, coord, execute, exits, residues


def initial():
    words,prev,p,h=history(I,400)
    cases=set()
    for i in range(104):
        required={p[t] for t in range(i,i+116) if prev[t]<i and words[t]=='1'}
        base=frozenset(rot(add(q,p[i],-1),-h[i]) for q in required)
        for q in set(p[i:104])-required:
            a=rot(add(q,p[i],-1),-h[i])
            cases.add((base,a))
    print("early pilots",len(cases))
    patterns,union=residues()
    for d in patterns:
        base=frozenset(I^d)
        for q in S-I:
            cases.add((base,q))
        for q in HEADS:
            for n in range(1,N):
                cases.add((base,add(q,V,n)))
    return sorted(cases,key=lambda v:(sorted(v[0]),v[1]))


def pilots(exe,seeds):
    data=[]
    for i,(base,a) in enumerate(seeds):
        seed=base|{a}
        check(len(seed)==len(base)+1 and len(seed)<=32)
        fields=[i,len(seed),*(k for q in sorted(seed) for k in q)]
        data.append(" ".join(map(str,fields))+"\n")
    proc=subprocess.run([str(Path(exe).resolve())],text=True,input="".join(data),
                        stdout=subprocess.PIPE,check=True)
    rows=[list(map(int,line.split())) for line in proc.stdout.splitlines()]
    check(len(rows)==len(seeds))
    for j,r in enumerate(rows):
        check(r[0]==j and len(r)==7 and r[1]>0)
    return rows


def hazards(exe,out):
    check(out[1][1]==2 and sum(out[1][0])==-74)
    check(min(map(sum,S))==-7 and max(map(sum,S))==3)
    low=0
    for j,(p,h,t) in enumerate(out):
        seed=I|{add(HEADS[j],V,32)}
        w,prev,path,heads=history(seed,t)
        check(path[-1]==p and heads[-1]==h and w[-104:]==W)
        low=min(low,min(DF(q)[1] for q in path))
        if h!=2:
            low=min(low,min(DF(add(p,rot(q,h)))[1] for q in S))
    seeds=initial()
    rows=pilots(exe,seeds)
    top=max(r[5] for r in rows)
    bound=max(t for i,t,x,y,h,high,risk in rows)
    print("finite pilots, max terminal, total steps",len(rows),bound,sum(r[1] for r in rows))
    print("low f in insertion paths and nonreversed rays, max f of previous support",low,top)
    check(4*(320-32)+low>top and bound<120000)
    risky=[]
    for i,t,x,y,h,high,risk in rows:
        if not risk:continue
        base,a=seeds[i]
        b=add((x,y),rot(add(HEADS[1],V,320),h))
        axis=(1,0,3,2)[h]
        line=coord(axis,(x,y))+768
        check(line>0 and max(coord(axis,z) for z in base|{a})<line)
        check(coord(axis,b)>=line+4)
        job=(i,1,-1,320,[(axis,line,0,1)],(a,b))
        risky.append((job,base^I))
    print("unsafe reverse projections",len(risky),flush=True)
    check(len(seeds)==35416 and len(risky)==9864)
    check(low==0 and top==508 and bound==96921)
    return risky


def main(pilot,slab):
    out=exits()
    risky=hazards(pilot,out)
    rows=execute(slab,risky,set())
    check(sum(r[2] for r in rows)==1500417318)
    print("max terminal and prefix in reverse cases",max(r[1] for r in rows),max(r[2] for r in rows))
    print("reverse total steps",sum(r[2] for r in rows))
    print("reverse crossings",sorted(Counter(r[8] for r in rows).items()))


if __name__=="__main__":
    main(*sys.argv[1:])
