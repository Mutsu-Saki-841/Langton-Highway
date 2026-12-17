"""No eight-window assumption. Enumerate all short cases for cap 25.

Run python -B twentyfive.py ./scattering[.exe] after compiling scattering.c.
For a still-unseen last insertion, the pilot has budget at most 24 until
that insertion is read. Long pilots are classified by their exit direction.
"""
from collections import Counter
from pathlib import Path
import subprocess
import sys
from near import BASE, MARKS, play
from pristine import W, add, check
from verify import DF, history

R = 8192


def short_and_long():
    tally = Counter()
    jobs = []
    pilots = []
    for j,q in MARKS:
        jobs.append((j,-1,-1,BASE | {q}))
        status,end,white,data = play(BASE | {q},23,1000,True)
        check(status == "excess")
        pilots.append((j,-1,BASE | {q}))
        for i,z in white:
            if i>j:
                pilots.append((j,i,BASE | {q,z}))
    check(len(pilots)==825)
    for j,i,b in pilots:
        t_last = max(j,i)
        kind,end,white,data = play(b,24,3000,True)
        tally[(len(b),kind)] += 1
        if kind=="terminal":
            check(end<=560 and data[1] in (1,2))
            w,last,p,h = history(b,R)
            check(w[end:] == (W*((R-end)//104+1))[:R-end])
            check(p[end]==data[0] and h[end]==data[1])
            dis = max(abs(q) for v in p[:end+1] for q in DF(add(v,p[j],-1)))
            # The second insertion may itself be a required read on this
            # newly certified standard ray, as for (171,256), end=244.
            check(dis<=18 and end>j and t_last<R)
            print("long",j,i,"stable",end,"heading",h[end],"extent",dis)
            white = [(t,p[t]) for t in range(R) if w[t]=='0' and last[t]<0]
        for r,q in white:
            if r>t_last:
                check(q not in b)
                jobs.append((j,i,r,b | {q}))
    print("pilot classification",dict(tally))
    print("finite jobs",len(jobs),dict(Counter(len(b) for *_,b in jobs)))
    return jobs


def run(exe):
    jobs=short_and_long()
    stats=Counter()
    mx=Counter()
    steps=0
    for base in range(0,len(jobs),4000):
        batch = jobs[base:base+4000]
        inp=[]
        for z,(_,_,_,b) in enumerate(batch):
            points=" ".join(f"{x} {y}" for x,y in sorted(b))
            inp.append(f"{z} {len(b)} {points}\n")
        result = subprocess.run([str(Path(exe).resolve()),"25"],text=True,
                            input="".join(inp),stdout=subprocess.PIPE,check=True)
        out=result.stdout.splitlines()
        check(len(out)==len(batch))
        for cnt,line in enumerate(out):
            num,bound=map(int,line.split())
            check(num==cnt and bound!=0)
            steps+=abs(bound)
            key=(len(batch[num][3]),"terminal" if bound>0 else "excess")
            stats[key]+=1
            mx[key]=max(mx[key],abs(bound))
    print("verified finite jobs",sum(stats.values()),dict(stats))
    print("largest certificate times",dict(mx))
    print("finite job steps",steps)


if __name__ == "__main__":
    run(sys.argv[1])
