"""Small numbers of new black sites in two-sided P104 connections.

Compile priced.c with a C11 compiler. Run python -B connections28.py ./priced.
The infinite continuation argument, and the cut after a long prefix with no
further imported sites, are in the accompanying proof.
"""
from collections import Counter
from pathlib import Path
import subprocess
import sys
from near import BASE,MARKS,play
from twoimport import inwards,old
from pristine import add,rot,check,S
from geometry import prior,old_rays
from verify import history

MP=old()
REPS=old_rays()


def birth(axis,q):
    return (q[1]-q[0],q[0]+q[1],q[0]-q[1],-q[0]-q[1])[axis]


def singles():
    return [((j,),frozenset({z})) for j,z in MARKS]


def expand(items,cap,limit):
    out=[]
    last=0
    minfront=0
    ahead=0
    terminals=Counter()
    for ks,extras in items:
        seed=set(MP|extras)
        status,t,white,data=play(seed,cap,8192,True)
        last=max(last,t)
        n=max(t,limit) if status=="terminal" else t
        w,prev,p,h=history(seed,n)
        minfront=min(minfront,min(map(inwards,p)))
        if status=="terminal":
            check(h[t] in (1,2) and p[t]==data[0])
            check(min(inwards(add(p[t],rot(z,h[t]))) for z in S)>=-48)
            terminals[h[t]]+=1
            ahead=max(ahead,max(birth(h[t],q) for q in p[:t+1]+REPS)-birth(h[t],p[t]))
            white=[(j,q) for j,q in enumerate(p[:limit]) if prev[j]<0 and w[j]=='0']
        for j,q in white:
            if ks[-1]<j<limit and not prior(q,REPS):
                out.append((ks+(j,),extras|{q}))
    check(minfront>=-48 and last<=limit-3000 and ahead<=20)
    print("expand",len(items),"cap",cap,"end",last,"lowest",minfront,
          "ahead",ahead,"terminal",dict(sorted(terminals.items())),"children",len(out))
    return out


def run(exe,items,cap,alternate=None):
    data=[" ".join(map(str,[len(MP),*(k for z in sorted(MP) for k in z)]))]
    for i,(ks,extras) in enumerate(items):
        check(len(ks)==len(extras) and not any(prior(z,REPS) for z in extras))
        rec=[i,cap,len(extras),*(k for z in sorted(extras) for k in z)]
        data.append(" ".join(map(str,rec)))
    res=subprocess.run([str(Path(exe).resolve())],text=True,input="\n".join(data)+"\n",
                       stdout=subprocess.PIPE,check=True)
    rows=[tuple(map(int,s.split())) for s in res.stdout.splitlines()]
    check(len(rows)==len(items))
    hist=Counter()
    reversals=[]
    steps=0
    worst=0
    low=0
    for i,row in enumerate(rows):
        idx,t,lo,hi=row[:4]
        check(idx==i and t and lo>=-48)
        low=min(low,lo)
        steps+=abs(t)
        worst=max(worst,abs(t))
        if t<0:continue
        x,y,h=row[4:]
        hist[h]+=1
        if h==0:
            coords={x+y+sum(q) for q in S}
            check(not set(range(-7,4))&coords)
            reversals.append((items[i][0],t,x,y))
        else:
            check(min(inwards(add((x,y),rot(z,h))) for z in S)>=-48)
    print("classify",len(items),"cap",cap,"max time",worst,"lowest",low,
          "steps",steps,"headings",dict(sorted(hist.items())))
    if alternate:validate(alternate,items,cap,rows)
    return hist,reversals


def validate(alternate,items,cap,rows):
    # Recompute the entire incoming arm, with twice as many periods as the
    # compressed board. Independently replay every success in Python.
    from pristine import clean_tail
    offset=(64,-64)
    lines=[]
    for i,(_,extra) in enumerate(items):
        seed=BASE|{add(q,offset) for q in extra}
        v=[i,len(seed),*(k for z in sorted(seed) for k in z)]
        lines.append(" ".join(map(str,v)))
    result=subprocess.run([str(Path(alternate).resolve()),str(cap),"detail"],text=True,
                          input="\n".join(lines)+"\n",stdout=subprocess.PIPE,check=True)
    sampled=[list(map(int,line.split())) for line in result.stdout.splitlines()]
    check(len(rows)==len(sampled))
    for i,(row,trial) in enumerate(zip(rows,sampled)):
        idx,t=trial[:2]
        check(idx==i and (t>0)==(row[1]>0))
        if t<=0:continue
        x,y,h=trial[2:]
        check(t==row[1]+32*104 and (x-64,y+64,h)==row[4:])
        ks,extra=items[i]
        seed=MP|extra
        stop=max(row[1],1+max(ks))
        w,prev,p,heads=history(seed,stop)
        check(p[row[1]]==(x-64,y+64) and heads[row[1]]==h)
        board=set(seed)
        for z in p[:row[1]]:board.symmetric_difference_update([z])
        check(clean_tail(board,p[row[1]],h))
        check(tuple(j for j,z in enumerate(p[:-1]) if prev[j]<0 and z in extra)==ks)
    print("32-period independent replay",len(items),"passed")


def main(exe,alternate=None):
    check(min(sum(q) for q in REPS)==-7 and max(sum(q) for q in REPS)==3)
    a=singles()
    h,r=run(exe,a,27,alternate)
    check(h==Counter({2:2}))
    b=expand(a,26,4096)
    h,r=run(exe,b,27,alternate)
    check(len(b)==2677 and h==Counter({1:13,2:161}))
    c=expand(a,23,4096)
    d=expand(c,24,4096)
    h,r=run(exe,d,25,alternate)
    check(len(d)==32746 and h==Counter({1:369,2:254,3:11,0:8}))
    for slots,t,x,y in r:
        check(x+y==12)
        print("reverse",slots,"terminal",t,x,y)
    print("All low-cost connection checks passed.")


if __name__=="__main__":
    main(*sys.argv[1:])
