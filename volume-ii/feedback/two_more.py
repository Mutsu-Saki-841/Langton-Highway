"""Diagonal and near cases with first insertion at depth >=320.

Run python -B two_more.py ./slabs[.exe] [diagonal|near].
Each finite run requires both infinite-ray and strip certificates.
"""
from collections import Counter
from slabs import N, I, V, HEADS, W, add, check, history, insert, coord
from slabs import execute, exits, residues
import sys

ANCHOR=320


def diagonal(out):
    jobs=[]
    for delta in range(-N+1,N):
        n=ANCHOR
        m=n-delta
        for jj in range(22):
            pair=insert(1,jj,n,m,out[1])
            check(coord(1,pair[0])>768+4 and coord(1,pair[1])<768)
            check(insert(1,jj,n+1,m+1,out[1])==(add(pair[0],V),pair[1]))
            jobs.append((1,jj,n,m,[(1,768,1,1)],pair))
    check(len(jobs)==5610)
    yield jobs


def near(out):
    total=0
    for j,(x,h,t) in enumerate(out):
        a=add(HEADS[j],V,ANCHOR)
        time=t+104*(ANCHOR-32)
        w,prev,p,hd=history(I|{a},time+104*N)
        off=p.index(a)
        check(w[off]=='1' and off<time and w[time:]==W*N and hd[time]==h)
        check(p[time]==add(x,V,ANCHOR-32))
        opts=[q for r,q in enumerate(p[:-1]) if r>off and w[r]=='0' and prev[r]<0]
        check(min(coord(1,z) for z in opts)>516 and coord(1,a)>516)
        jobs=[(j,i,ANCHOR,-1,[(1,512,1,0)],(a,b)) for i,b in enumerate(opts)]
        total+=len(jobs)
        yield jobs
    check(total==81786)


def run(exe,cases,out,pat,union):
    hist=Counter()
    steps=0
    maxt=0
    limit=0
    total=0
    sensitive=0
    for num,jobs in enumerate(cases(out)):
        rows=execute(exe,[(job,set()) for job in jobs],union)
        extra=[(jobs[r[0]],p) for r in rows if r[-1] for p in pat]
        total+=len(rows)
        sensitive+=len(extra)
        if extra:
            rows.extend(execute(exe,extra,union))
        hist.update(r[8] for r in rows)
        steps+=sum(r[2] for r in rows)
        maxt=max(maxt,max(r[1] for r in rows))
        limit=max(limit,max(r[2] for r in rows))
        print(cases.__name__,num,"basic",len(jobs),"extra",len(extra),
              "latest",max(r[2] for r in rows),flush=True)
    print(cases.__name__,"total basic, extra, max terminal, max prefix, steps",
          total,sensitive,maxt,limit,steps)
    print("strip crossings",sorted(hist.items()))
    check((total,sensitive,steps)==
          ((5610,2532,1159069421) if cases==diagonal else (81786,0,4886328811)))


if __name__=="__main__":
    patterns,combined=residues()
    out=exits()
    for cases in (diagonal,near):
        if len(sys.argv)<3 or cases.__name__==sys.argv[2]:
            run(sys.argv[1],cases,out,patterns,combined)
