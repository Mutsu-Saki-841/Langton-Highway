"""Make the complete finite pilot list for the two-cell theorem.
Usage: python -B jobs.py pilots.txt
No other project files are read. All coordinates are Cartesian, y north.
"""
from pathlib import Path
import hashlib
import sys

V=(-2,2)
RAYS=319
HORIZON=131094

def require(test,*detail):
    if not test:
        raise ValueError(detail)

def move(p,q,n=1):
    return p[0]+n*q[0],p[1]+n*q[1]

def turn(p,h):
    x,y=p
    for _ in range(h%4):
        x,y=y,-x
    return x,y

def normalized():
    x=(0,0)
    h=0
    b=set()
    word=""
    path=[]
    heading=[]
    for i in range(9977+18*104):
        if i==9977:
            origin,init=x,h
        if i>=9977:
            path.append(turn(move(x,origin,-1),-init))
            heading.append((h-init)%4)
            word+="1" if x in b else "0"
        h=(h+(3 if x in b else 1))%4
        b.symmetric_difference_update((x,))
        x=move(x,turn((0,1),h))
    require(path[104]==V and heading[104]==0 and word==word[:104]*18)
    return path,heading,word

def setup():
    p,h,w=normalized()
    def seed(i):
        seen={}
        for j in range(i,len(p)):
            seen.setdefault(p[j],j)
        hits=[t for t in seen.values() if w[t]=='1']
        require(max(hits)<i+116)
        return {p[t] for t in hits}
    I=seed(0)
    S=set(p[:104])
    H={x for x in S if move(x,V) not in S}
    require(len(S)==40 and len(H)==22 and len(I)==13)
    # Every residue along V is an interval in S, with a unique last point.
    require(len({(x+y,(y-x)%4) for x,y in H})==len(H))
    early=set()
    masks=set()
    for i in range(104):
        ink=seed(i)
        rel=lambda x:turn(move(x,p[i],-1),-h[i])
        base=tuple(sorted(rel(x) for x in ink))
        for q in set(p[i:104])-ink:
            early.add((base,rel(q)))
        for k in range(i,104):
            require((p[k] in ink)==(w[k]=='1'))
            ink.symmetric_difference_update((p[k],))
        pose={move(q,V,-1) for q in ink}
        require(I<=pose)
        masks.add(tuple(sorted(pose-I)))
    union=set().union(*map(set,masks))
    for x in union:
        require(x not in S and all(x!=move(a,V,k) for a in H for k in range(1,RAYS+1)))
    masks=sorted(masks,key=lambda row:(len(row),row))
    late=(S-I)|{move(q,V,j) for q in H for j in range(1,RAYS+1)}
    require((len(early),len(masks),len(union),len(late))==(1564,12,12,7045))
    jobs=[(0,x,a) for x,a in sorted(early)]
    jobs.extend((1,tuple(sorted(I)),a) for a in sorted(late))
    return w[:104],masks,jobs

def line(seq):
    return " ".join(map(str,[len(seq)]+[x for q in seq for x in q]))

def data():
    w,masks,jobs=setup()
    main=[w,f"{len(masks)} {len(jobs)} {HORIZON}"]
    main.extend(line(m) for m in masks)
    for j,(mode,base,z) in enumerate(jobs):
        main.append(f"{j} {mode} {z[0]} {z[1]} "+line(base))
    return ("\n".join(main)+"\n").encode('ascii')

if __name__=='__main__':
    out=data()
    if len(sys.argv)>1:
        with Path(sys.argv[1]).open("xb") as f:
            f.write(out)
    print("groups 8609, pilots",1564+7045*12,"bytes",len(out),"SHA256",hashlib.sha256(out).hexdigest())
