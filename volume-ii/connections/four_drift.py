"""Check finite identities only, not an enumeration of four-unit drifts."""

from collections import defaultdict
from itertools import product
from replay import W

DIR = [(0,1),(1,0),(0,-1),(-1,0)]


def test(ok, why):
    if not ok:
        raise ArithmeticError(why)


def columns():
    # All possible incoming axes and both choices of adjacent point.
    for eps in (1,-1):
        for row in range(5):
            vertical = (row%2 == (eps == 1))
            for i,(x,y) in enumerate(DIR):
                if (x == 0) != vertical:
                    continue
                sx,sy = DIR[(i+1)%4]
                edges = [(-x,-y),(sx,sy)]
                diffs = [3*b-eps*a for a,b in edges]
                if row%2 == 1:
                    test(any(abs(d)==1 and 0<=row+d<5 for d in diffs), "inner")
                else:
                    test(any(row+d in (1,3) for d in diffs),"outer")
                test(all(abs(a+eps*b)==1 for a,b in edges), "axial sign")
    for i in (1,3):
        x,y = DIR[i]
        sx,sy = DIR[(i+1)%4]
        test({-x+y,sx-sy} == {-1,1},"diagonal return")
    print("White-neighbor choices verified for axial, diagonal and both skew signs.")


def widths():
    for v,eps in [((4,0),1),((2,2),1),((3,1),1),((3,-1),-1)]:
        for s in range(1,25):
            bad_edges = defaultdict(int)
            for u in range(-20,21):
                if v[0]==2:
                    windows = [set(range(i,i+3)) for i in range(-s,s+1,2)]
                    jumps = (1,1)
                    limits = (2,1,1)
                else:
                    windows = [set(range(i,i+5)) for i in range(-s,s+1,2)]
                    jumps = (1,3)
                    limits = (3,2,1)
                for i,j in enumerate((0,*jumps)):
                    count=sum(u in w and u+j in w for w in windows)
                    bad_edges[i] = max(bad_edges[i],count)
                    test(count<=limits[i],"contaminated groups")
    print("Single-class and single-edge group counts checked.")


def check_line(positive,negative,p,q):
    # Orientation chosen so x is transverse. Negatives are black-to-white cells.
    incidence = sum((x+1,y) in positive for x,y in positive)
    lower,upper=sorted((p[1],q[1]))
    for y in range(lower+1,upper):
        gain = sum((-1)**x for x,u in positive if u==y)
        gain -= sum((-1)**x for x,u in negative if u==y)
        test(gain%4==2, "signed row")
    test(incidence<=len(positive)+len(negative)-2*abs(q[1]-p[1])+2, "adjacent debit")


def samples():
    # Exhaust finite physical words of length 13, including all board choices.
    count=0
    for bits in product((0,1), repeat=13):
        x=y=h=0
        start={}
        board={}
        for b in bits:
            if (x,y) in board and board[x,y]!=b:
                break
            start.setdefault((x,y),b)
            board[x,y]=1-b
            h=(h+1-2*b)%4
            dx,dy=DIR[h]
            x+=dx
            y+=dy
        else:
            up = {z for z in start if board[z]>start[z]}
            down = {z for z in start if board[z]<start[z]}
            check_line(up,down,(0,0),(x,y))
            check_line({(v,u) for u,v in up},{(v,u) for u,v in down},(0,0),(y,x))
            count+=1
    print("Checked two-axis adjacent debits on",count,"physical words of length 13.")


def standard():
    # W runs north first, displacement (-2,2). Rotating right gives (2,2).
    states=[]
    x=y=0
    h=1
    for b in map(int,W):
        states.append((x,y,h,b))
        h = (h+1-2*b)%4
        dx,dy=DIR[h]
        x+=dx
        y+=dy
    test((x,y,h)==(2,2,1),"standard drift")
    n=len(states)

    def at(t):
        k,j=divmod(t,n)
        x,y,h,b=states[j]
        return x+2*k,y+2*k,h,b

    def activity(t):
        colors={}
        for i in range(t,t+5*n):
            x,y,h,b=at(i)
            colors.setdefault((x,y),b)
        return sum(colors.values())

    def first(t):
        x,y,h,b=at(t)
        return x-y

    lo=min(map(first,range(n)))
    hi=max(map(first,range(n)))
    count=0
    for t in range(n):
        groups=defaultdict(list)
        for i in range(t,t+n):
            x,y,h,b=at(i)
            groups[x-y,(x+y)%4].append((x+y,i,b))
        gain=0
        for g,group in groups.items():
            s,j,b=min(group,key=lambda z:(z[0],-z[1]))
            visits=[]
            for i in range(j-5*n,j+5*n):
                x,y,_,u=at(i)
                if x-y==g[0] and x+y==s:
                    visits.append((i,u))
            test(visits[-1]==(j,b),"last event orbit")
            gain+=1-b
        test(gain==12,"net gain")
        if first(t)!=lo:
            continue
        for t1 in range(t+1,t+n):
            if first(t1)!=hi:
                continue
            odd=0
            edges=0
            exceptions=0
            for start,stop in ((t,t1),(t1,t+n)):
                cells=defaultdict(list)
                for i in range(start,stop):
                    x,y,h,b=at(i)
                    cells[x,y].append(b)
                pos={z for z,bs in cells.items() if len(bs)%2 and bs[0]==0}
                neg={z for z,bs in cells.items() if len(bs)%2 and bs[0]==1}
                odd+=len(pos)+len(neg)
                edges+=sum((x+1,y) in pos for x,y in pos)+sum((x,y+1) in pos for x,y in pos)
                exceptions+=sum(bs[0] for bs in cells.values())
            m=activity(t)+activity(t1)
            e0=2*(hi-lo+1)-gain
            test(odd<=gain+2*m and exceptions<=m,"seam costs")
            test(edges<=12+4*m-2*e0,"diagonal cancellation")
            count+=1
    print("W: 104 full-period origins,",count,"extremal splits, H =",hi-lo,"G =",gain)


if __name__ == "__main__":
    columns()
    widths()
    samples()
    standard()
