"""Checks for the joint growth degree. Replays the archived K_11 rows.

No large q table is needed for this script. Completeness of the startup
catalogue is inherited from the original eight-general budget search.
"""
from collections import Counter
import gzip
from pathlib import Path
from replay import GOOD,W,step,check
from residual import alternatives
from insert import D,GOOD21


def thirteen():
    print("phase, nodes with <=12 defects, longest length with <=12")
    answer=[]
    for p,(x,y,h),code,old in alternatives():
        check((x,y) not in old,"change")
        end=(W+W)[104+p-20:104+p]+"1"
        check(end not in GOOD21 and end[-8:] in GOOD,"first defect")
        stack=[(*step(x,y,h,1),end[-20:],old|{(x,y):0},1,1)]
        longest=nodes=0
        while stack:
            x,y,h,u,grid,n,k=stack.pop()
            nodes+=1
            longest=max(longest,n)
            check(n<200,"unresolved length")
            for b in (0,1):
                if grid.get((x,y),b)!=b:
                    continue
                t=u+str(b)
                j=k+(t not in GOOD21)
                if j<=12 and t[-8:] in GOOD:
                    stack.append((*step(x,y,h,b),t[1:],grid|{(x,y):1-b},n+1,j))
        print(p,nodes,longest)
        answer.append(longest)
    check(answer==[12,3,12,12,71,57,12],"thirteen")


def calculate(s):
    board={}
    x=y=h=0
    events=[]
    bad=[]
    for t,b in enumerate(s):
        if t>=7:
            check(s[t-7:t+1] in GOOD,"eight")
        if t>=20 and s[t-20:t+1] not in GOOD21:
            bad.append(t)
        check(board.get((x,y),int(b))==int(b),"physical startup")
        events.append(((x,y),int(b)))
        board[x,y]=1-int(b)
        x,y,h=step(x,y,h,int(b))
    peak=c=0
    seen={}
    for z,b in reversed(events):
        c+=b-seen.get(z,0)
        seen[z]=b
        peak=max(peak,c)
    return c,peak,bad


def catalogue():
    f=Path(__file__).resolve().parents[2]/'research/advance/eight-general/catalogue.txt.gz'
    count=Counter()
    rows=[]
    all_rows=0
    with gzip.open(f,'rt') as source:
        for row in source:
            all_rows+=1
            v=row.split()
            if int(v[0])>11:
                continue
            c,t,e,p=map(int,v[:4])
            u=v[4] if e else ''
            check(len(u)==e and 0<=p<104,"header")
            start=u+(W*20)[p:]
            size,peak,bad=calculate(start)
            check(c==size,"replay")
            rows.append((c,len(bad),peak,e,p,u))
            count[c]+=1
    check(all_rows==21626,"complete input")
    check([count[c] for c in range(5,12)]==[1,4,6,9,17,46,106],"cost histogram")
    print("cost, rows here, minimum N21 for cost at most this large, peak, E, phase, prefix")
    for c,minimum in zip(range(5,12),(63,62,51,50,45,24,0)):
        k,peak,e,p,u=min((j,r,i,h,w) for a,j,r,i,h,w in rows if a<=c)
        print(c,count[c],k,peak,e,p,u or "(empty)")
        check(k==minimum and peak==22,"extremal startup")
        start=u+(W*20)[p:]
        for r in (1,2,3):
            a,z,bad=calculate(start+(D+20*W)*r)
            check((a,z,len(bad))==(c+11*r,22+11*r,k+13*r),"insertion test")
            for g in range(r):
                b=len(start)+g*(len(D)+20*104)
                check(bad[k+13*g:k+13*(g+1)]==list(range(b+14,b+27)),"window overlap")
    a,z,bad=calculate(8*W+D+8*W)
    check(z==33 and bad==list(range(846,859)),"independent boundary")
    print("W^8 D W^8 bad 21-window starts", [k-20 for k in bad])
    print("W^8 D W^8 bad 21-window ends  ", bad)


if __name__=='__main__':
    thirteen()
    catalogue()
