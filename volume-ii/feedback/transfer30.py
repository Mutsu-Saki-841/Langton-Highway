"""Independent finite stress test of both stretch arguments at active cap 30.

Add 97 periods to each of the 66 horizontal and 8 vertical templates.
The proof for all stretch factors is in the text, not inferred from this run.
"""
from collections import defaultdict
from pathlib import Path
import sys
from connections30 import read_table
from near import MARKS, BASE
from pristine import add, SHIFT, W, check, clean_tail
from verify import DF

OLD_PERIODS=256
EXTRA=97
R=18


def past():
    board=set(BASE)
    z,h=(0,0),0
    for t in range(104*OLD_PERIODS):
        check((z in board)==(W[(t+64)%104]=="1"))
        h=(h+(3 if z in board else 1))%4
        board.symmetric_difference_update((z,))
        z=add(z,SHIFT[h])
    check(z==(2*OLD_PERIODS,-2*OLD_PERIODS) and h==0)
    return {add(q,z,-1) for q in board}


BEFORE=past()
BYROW={(sum(p),(p[1]-p[0])%4):(j,p[1]-p[0]) for j,p in MARKS}
MASK=(1<<64)-1
TARGET=int(W[-64:],2)


def wake(slots):
    visited=set()
    board=set(BEFORE)
    pos=(0,0)
    h=mask=end=0
    for t in range(slots[-1]+5000):
        if t in slots:
            check(pos not in visited and pos not in board)
            board.add(pos)
        visited.add(pos)
        bit=pos in board
        mask=(2*mask+bit)&MASK
        h=(h+(3 if bit else 1))%4
        board.symmetric_difference_update((pos,))
        pos=add(pos,SHIFT[h])
        if not end and t>=slots[-1] and mask==TARGET and clean_tail(board,pos,h):
            check(h==0)
            end=t+1
            delta,f=DF(pos)
            check(abs(delta)>=12)
        if end and t+1==end+104*40:break
    else:raise RuntimeError("no validated return")
    material=defaultdict(set)
    for q in visited&board:
        d,f=DF(q)
        material[d].add(f)
    return delta,material


def signatures(delta,material):
    """For each lateral coordinate and longitudinal parity, find the earliest
    residual collision and keep a 37-by-37 neighborhood of all old black."""
    out={}
    for X in range(min(material)-4,max(material)+8):
        if X%2 or abs(X)<12 or abs(X-delta)<12:continue
        for parity in (0,2):
            best=None
            for d in range(-7,4):
                for f in material.get(X+d,()):
                    j,r=BYROW[d,(f-parity)%4]
                    item=(f-r,-j,X+d,f)
                    if best is None or item>best:best=item
            if best is None:continue
            F,m,x,y=best
            colors=tuple(sum(1<<(v-y+R) for v in material.get(k,()) if abs(v-y)<=R)
                         for k in range(x-R,x+R+1))
            out[X,parity]=(F,m,colors)
    return out


def trial(a,b,horizontal):
    d,r=wake(a)
    e,s=wake(b)
    check(e-d==(4*EXTRA if horizontal else 0))
    small=signatures(d,r)
    large=signatures(e,s)
    for (X,p),(F,j,c) in large.items():
        m=X
        if horizontal:
            if X>=e-80:m=X-4*EXTRA
            elif X>80:m=96+X%4
        G,i,z=small[m,p]
        check(i==j and c==z)
        check(F-G in ((0,) if horizontal else (0,4*EXTRA)))
    return len(large)


def main(exe):
    q24,_=read_table(exe,2,24)
    q26,_=read_table(exe,2,26)
    _,r25=read_table(exe,3,25)
    counts=[0,0]
    checks=[0,0]
    for j,k,t,x,y,h in q24:
        for u,v,_,_,_,_ in q26:
            m=7600+(t+64+u-7600)%104
            z=m+104*EXTRA
            checks[0]+=trial((j,k,m,m+v-u),(j,k,z,z+v-u),True)
            counts[0]+=1
    for j,k,l,t,*_ in r25:
        m=11900+(t+64+157-11900)%104
        checks[1]+=trial((j,k,l,m),(j,k,l,m+104*EXTRA),False)
        counts[1]+=1
    check(counts==[66,8])
    print("independent incoming periods",OLD_PERIODS,"inserted periods",EXTRA)
    print("horizontal and vertical forms",counts,"checked neighborhoods",checks)
    print("All enlarged contact neighborhoods matched.")


if __name__=="__main__":
    main(Path(sys.argv[1]))
