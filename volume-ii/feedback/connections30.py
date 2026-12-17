"""Finite and periodic checks for the active cap 30. Run with a C11
build of folds.c. No network, third-party package, or earlier log needed.
"""
from collections import Counter
from pathlib import Path
import subprocess
import sys
from connections28 import MP, singles
from near import MARKS, play
from pristine import add, SHIFT, check, clean_tail
from verify import DF, history


def read_table(exe,n,price):
    lines=subprocess.run([str(Path(exe).resolve()),str(n),str(price),"160","detail"],
                         check=True,text=True,stdout=subprocess.PIPE).stdout.splitlines()
    turns,folds=[],[]
    for s in lines:
        fields=s.split()
        if fields[0]=="fold":
            folds.append(tuple(map(int,fields[3:])))
        elif fields[0]=="pass":
            a=tuple(map(int,fields[3:]))
            if a[-1]==1:turns.append(a)
            if n==1:check(a[-3:]==(0,-4,2) and a[-4]<=280)
        else:
            print(s)
            if fields[0]=="headroom":
                check(int(fields[1])<=7)
                if n==2 and price<=27:
                    check(int(fields[3])<400 and int(fields[5])>=-2 and int(fields[6])<=2)
            if fields[0]=="contacts":
                check(tuple(map(int,fields[1::2]))==(747854,740426,7428,18,543))
    return turns,folds


def trace(slots,t):
    """Rebuild a short pilot directly, from first-contact times."""
    board=set(MP)
    pos=(0,0)
    h=0
    path=[]
    for j in range(t):
        if j in slots:
            check(pos not in board and pos not in path)
            board.add(pos)
        path.append(pos)
        h=(h+(3 if pos in board else 1))%4
        board.symmetric_difference_update((pos,))
        pos=add(pos,SHIFT[h])
    check(clean_tail(board,pos,h))
    return path,board,pos,h


def turns24(rows):
    for j,k,t,x,y,h in rows:
        path,b,p,h1=trace((j,k),t)
        check((p,h1)==((x,y),h) and h==1)
        c=y-x+2
        d,f=DF(path[j])
        check(d in (0,1) and abs(f-c)<=3)
        check(t<=520 and min(map(sum,path))>=-7)
        check(all(abs(Y-X-c)<=5 for X,Y in path if X+Y>=12))
    print("cheap corners",len(rows))


def three(rows,cap):
    offsets=Counter()
    for row in rows:
        j,k,l,t,D,F,*bounds=row
        p,board,z,h=trace((j,k,l),t)
        check(DF(z)==(D,F) and h==0)
        check(t<=930 and max(abs(a) for q in p for a in DF(q))<=23)
        check(min(map(sum,p))>=-9 and max(map(sum,p))<=D+7)
        levels=sorted(sum(p[i]) for i in (j,k,l))
        check(levels[1]>=2 and levels[2]<=D-1)
        offsets[D]+=1
    print("three-site reversal profile",cap,sorted(offsets.items()))
    check(offsets==({12:8} if cap==25 else {12:49,14:15,16:10,18:6}))


def parallel():
    # After a three-site U turn at offset +12, rotate the far phase-64
    # cut to north. The old incoming lane then occupies D=5,...,15.
    for residue in (0,2):
        side=set()
        for q in MP:
            d,f=DF(q)
            if not 20<=f<24:continue
            X=8-d
            for k in range(-10,11):
                Y=residue-f+20+4*k
                side.add(((X-Y)//2,(X+Y)//2))
        check(len(side)==252)
        ok=[]
        radius=last=0
        for ks,z in singles():
            seed=set(MP|side|z)
            st,t,_,data=play(seed,26,2048,True)
            if st=="terminal":
                check(data[:2]==((0,-4),2))
                ok.append((ks[0],t))
            radius=max(radius,max(abs(v) for p in history(seed,t)[2] for v in DF(p)))
            last=max(last,t)
        print("far side lane",residue,"survivors",ok,"radius",radius,"last",last)
        check(ok==[(157,268)] and radius<=14 and last<=366)


def representatives(q24,q26,r25,r26):
    # Matching by exact insertion times, not by displacement alone.
    wide={}
    for j,k,t,x,y,h in q24:
        for u,v,_,_,_,_ in q26:
            m=7600+(t+64+u-7600)%104
            wide[j,k,m,m+v-u]=1
    deep={}
    for j,k,l,t,*_ in r25:
        m=11900+(t+64+157-11900)%104
        deep[j,k,l,m]=1
    rows={p[:4]:p for p in r26}
    check(len(rows)==len(r26)==9115)
    check(len(wide)==66 and len(deep)==8)
    for key in wide:check(290<=rows[key][-6]<=302)
    for key in deep:check(rows[key][-6]==12 and rows[key][-5]>=440)
    print("periodic representatives",len(wide),len(deep))


def turns27(rows):
    # Coordinate system of the return lane: (D,F)=(-f,d).
    byrow={(sum(z),(z[1]-z[0])%4):(j,z[1]-z[0]) for j,z in MARKS}
    check(len(byrow)==22)
    trials=radius=last=0
    for j,k,t,x,y,h in rows:
        path,board,p,h1=trace((j,k),t)
        check((p,h1)==((x,y),1) and t<=615)
        check(all(max(map(abs,DF(z)))<=20 for z in path))
        for i in range(32*104):
            h1=(h1+(3 if p in board else 1))%4
            board.symmetric_difference_update((p,))
            p=add(p,SHIFT[h1])
        wake={ (u-v,u+v) for u,v in board }
        for delta in (12,14,16,18):
            d=x-y-delta
            for parity in (1,3):
                # Choose the very first black of this lane, in time order.
                candidates=[]
                for X,Y in wake:
                    if -7<=X-d<=3:
                        j1,f0=byrow[X-d,(Y-parity)%4]
                        candidates.append((Y-f0,-j1))
                F,negj=max(candidates)
                check(-13<=d<=1 and 9<=F<=11)
                old={((X-d-Y+F)//2,(X-d+Y-F)//2) for X,Y in wake}
                check(not (old&MP))
                seen=set()
                seed=set(MP)|old
                z=(0,0)
                heading=0
                new=[]
                for s in range(205):
                    radius=max(radius,max(map(abs,DF(z))))
                    if z in old and z not in seen:
                        new.append(s)
                        if len(new)==6:break
                    seen.add(z)
                    heading=(heading+(3 if z in seed else 1))%4
                    seed.symmetric_difference_update((z,))
                    z=add(z,SHIFT[heading])
                check(len(new)==6 and new[0]==-negj)
                trials+=1
                last=max(last,new[-1]+1)
    print("right-angle then reversal",trials,"sixth site by",last,"cut radius",radius)
    check(trials==104 and last<=205 and radius<=15)


def viable(w):
    for m in range(2,len(w)+1):
        inner=w[1-m:-1]
        if max(inner,default=0)<=2 and inner.count(2)<=2:
            if sum(w[-m:])>8-int(w[-m]==1):return False
    if w[-9:]==(2,)*9:return False
    q=tuple(v for v in w if v>=3)
    if len(q)>=4 and q[-3:-1]==(3,3):return False
    if len(q)>=5 and q[-4]==q[-2]==3:return False
    if len(q)>=5 and q[-4:-2]==(4,4):return False
    return True


def chains():
    words=[()]
    hist=[]
    for i in range(20):
        words=[p+(q,) for p in words for q in range(1,9) if viable(p+(q,))]
        hist.append(len(words))
    print("chains",hist)
    check(hist==[8,27,88,266,712,1632,3253,5591,8264,10454,11251,10158,
                 7543,4506,2105,738,182,28,2,0])


def main(exe):
    chains()
    parallel()
    for cap in (23,25,26,28,29):read_table(exe,1,cap)
    q24,_=read_table(exe,2,24)
    q26,_=read_table(exe,2,26)
    q27,_=read_table(exe,2,27)
    read_table(exe,2,29)
    check(tuple(map(len,(q24,q26,q27)))==(6,11,13))
    turns24(q24)
    turns27(q27)
    _,r25=read_table(exe,3,25)
    _,r27=read_table(exe,3,27)
    three(r25,25)
    three(r27,27)
    _,r26=read_table(exe,4,26)
    representatives(q24,q26,r25,r26)
    print("All 30-active connection checks passed.")


if __name__=="__main__":
    main(sys.argv[1])
