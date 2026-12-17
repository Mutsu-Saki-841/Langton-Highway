"""Two widely separated insertions. Run python -B slabs.py ./slabs[.exe]."""
from collections import Counter
from pathlib import Path
import subprocess
import sys
from verify import DF, history
from pristine import I, V, HEADS, W, add, check, replay, rot, in_guard

N = 128
STRIDES = ((2,2),(-2,2),(-2,-2),(2,-2))


def residues():
    words, prev, p, h = history(I,400)
    patterns={}
    for i in range(104):
        seed={p[t] for t in range(i,i+116) if prev[t]<i and words[t]=='1'}
        for j in range(i,104):
            check((p[j] in seed)==(W[j]=='1'))
            seed.symmetric_difference_update([p[j]])
        d=frozenset(set(add(q,V,-1) for q in seed)^I)
        check(all(in_guard(q) for q in d))
        patterns.setdefault(d,[]).append(i)
    return list(patterns), set().union(*patterns)


def exits():
    out=[]
    for j,q in enumerate(HEADS):
        z=add(q,V,32)
        t,safe=replay(z)
        check(safe,j)
        w,_,p,h=history(I|{z},t)
        check(w[-104:]==W)
        out.append((p[t],h[t],t))
    check(Counter(h for p,h,t in out)==Counter({0:9,1:7,2:1,3:5}))
    check(out[1][1]==2)
    check(max(t for p,h,t in out)==54550)
    return out


def insert(j,jj,n,m,exit):
    x,h,t=exit
    p=add(x,V,n-32)
    a=add(HEADS[j],V,n)
    b=add(p,rot(add(HEADS[jj],V,m),h))
    return a,b


def coord(r,p):
    a=DF(p)[r%2]
    return a if r<2 else -a


def generate(out):
    for j,exit in enumerate(out):
        x,h,t=exit
        for jj in range(22):
            if h==2:
                options=[(2*N,N,[(1,2*N,1,0),(1,6*N,1,1)]),
                         (N,2*N,[(1,2*N,1,1),(3,2*N,0,1)])]
            else:
                axis={0:1,1:0,3:2}[h]
                options=[(N,N,[(1,2*N,1,0),(axis,(6 if h==0 else 2)*N,0,1)])]
            for n,m,spec in options:
                pair=insert(j,jj,n,m,exit)
                for r,line,dn,dm in spec:
                    new=insert(j,jj,n+dn,m+dm,exit)
                    for v,z in zip(pair,new):
                        check(coord(r,v)<line or coord(r,v)>=line+4)
                        check(z==(v if coord(r,v)<line else add(v,STRIDES[r])))
                    for R,L,_,_ in spec:
                        if R%2!=r%2:
                            check(coord(R,STRIDES[r])==0)
                yield j,jj,n,m,spec,pair


def execute(exe,items,union):
    opening=[len(union),*(v for p in sorted(union) for v in p)]
    lines=[" ".join(map(str,opening))]
    for i,(item,res) in enumerate(items):
        j,jj,n,m,spec,pair=item
        points=list(pair)+sorted(I^res)
        check(len(points)==len(set(points)))
        fields=[i,len(points),len(spec),*(v for r,L,_,_ in spec for v in (r,L)),
                *(v for p in points for v in p)]
        lines.append(" ".join(map(str,fields)))
    proc=subprocess.run([str(Path(exe).resolve())],text=True,input="\n".join(lines)+"\n",
                        stdout=subprocess.PIPE)
    results=[list(map(int,x.split())) for x in proc.stdout.splitlines()]
    if len(results)<len(items):
        print("First unverified job",len(results),items[len(results)])
    check(proc.returncode==0 and len(results)==len(items))
    for i,row in enumerate(results):
        check(row[0]==i and len(row)==11)
    return results


def main(exe):
    pat,union=residues()
    print("phase residual sets, union",len(pat),len(union))
    check(len(pat)==len(union)==12)
    check(max(abs(a) for q in I|union for a in DF(q))<=10)
    out=exits()
    jobs=list(generate(out))
    check(len(jobs)==506)
    print("single exits by heading",dict(sorted(Counter(h for p,h,t in out).items())))
    rows=execute(exe,[(job,set()) for job in jobs],union)
    extra=[]
    for i,t,n,x,y,h,t1,t2,s1,s2,o in rows:
        j,jj,a,b,spec,pair=jobs[i]
        check(t2>=out[j][2]+104*(a-32))
        if o:
            print("residual-sensitive",j,jj,a,b)
            extra.extend((jobs[i],p) for p in pat)
    if extra:
        rows.extend(execute(exe,extra,union))
    check(len(extra)==12 and sum(r[2] for r in rows)==26772564)
    print("base cases, residual cases",len(jobs),len(extra))
    print("max terminal, max finite prefix",max(r[1] for r in rows),max(r[2] for r in rows))
    print("total finite steps",sum(r[2] for r in rows))
    print("crossing counts",sorted(Counter(tuple(r[8:10]) for r in rows).items()))
    print("All independent strip tests passed.")


if __name__=="__main__":
    main(sys.argv[1])
