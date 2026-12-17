"""Tight directed components and a two-center incompatibility. Standard library."""
from collections import Counter, deque
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO

from eight_sixty import D, W, POINTS, SUPPORT, WINDOW, trace, value, graph, certificate, check

A="00001001"
B="00001101101011"
C="0000110010110011110011"
CYCLES={
    (0,0):[(A,3),(B,1)],
    (1,0):[(A,2),(A,3),(B,0),(B,1),(C,3)],
    (1,1):[(A,1)],
    (2,0):[(A,2)],
    (2,1):[(B,2)],
    (3,0):[(A,2)],
    (3,1):[(A,0)],
}


def components(edges,s,j):
    with redirect_stdout(StringIO()):
        tight=certificate(edges,s,j)
    label={}
    internal=set()
    details=[]
    for t,(w,h) in enumerate(CYCLES.get((s,j),())):
        n=len(w)
        word=w*(WINDOW//n+3)
        path,heads,*_=trace(word,h)
        check(heads[n]==h)
        seq=[(word[i:i+WINDOW],heads[i+WINDOW]) for i in range(n+1)]
        check(seq[0]==seq[-1])
        for u,v in zip(seq,seq[1:]):
            check(u not in label and (u,v) in tight)
            label[u]=t
            internal.add((u,v))
        dx,dy=path[n]
        a,b=SUPPORT[s][j]
        details.append((w,h,dx,dy,str(F(24*n-a*dx-b*dy,24))))
    # Contract listed cycles. No extra internal edge and no cycle may remain.
    pred=Counter()
    adj={}
    for u,v in tight:
        x=label.get(u,u)
        y=label.get(v,v)
        adj.setdefault(x,[])
        adj.setdefault(y,[])
        if x==y:
            check((u,v) in internal)
        else:
            adj[x].append(y)
            pred[y]+=1
    todo=deque(u for u in adj if not pred[u])
    seen=0
    while todo:
        x=todo.popleft()
        seen+=1
        for y in adj[x]:
            pred[y]-=1
            if not pred[y]:
                todo.append(y)
    check(seen==len(adj))
    print(s+1,j+1,"tight",len(tight),"acyclic quotient",seen,details)

def local_bounds(w,h):
    path,heads,*_=trace(w,h)
    dx,dy=path[-1]
    check(heads[-1]==h)
    ax=int(abs(dy)>abs(dx))
    d=(dx,dy)[ax]
    check(d!=0)
    def norm(z):
        t=z[ax]//d
        return z[0]-t*dx,z[1]-t*dy
    # All centers whose value may change, modulo the actual period vector.
    centers={norm((a-i,b-j)) for a,b in path[:-1] for i,j in POINTS}
    def history(z):
        events=[]
        for t,p in enumerate(path[:-1]):
            q=(z[ax]-p[ax])//d
            if z==(p[0]+dx*q,p[1]+dy*q):
                events.append((t+q*len(w),int(w[t])))
        if not events:
            return None
        events.sort()
        check(all(a[1]!=b[1] for a,b in zip(events,events[1:])))
        return events[0][1],1-events[-1][1]
    total=[0,0]
    collision={}
    for z in centers:
        tab=[history((z[0]+i,z[1]+j)) for i,j in POINTS]
        H=(sum(z)+h)%2
        best=[-1000,-1000]
        bounds={}
        for mask in range(128):
            pair=[entry if entry is not None else ((mask>>i)&1,)*2
                  for i,entry in enumerate(tab)]
            def estimate(t):
                bits=sum(x[t]<<q for q,x in enumerate(pair))
                return value(H,bits)[1],int(bits&1 and not bits&30)
            old,new=estimate(0),estimate(1)
            for i in range(2):
                best[i]=max(best[i],new[i]-old[i])
            bounds[mask]=new[0]-old[0]
        total=[a+b for a,b in zip(total,best)]
        if (w,h)==(B,0) and z in ((1,0),(3,-2)):
            # For the first center its NE neighbor must be white. The second
            # center must itself be black. Those two sites differ by (1,-3).
            i=5 if z==(1,0) else 0
            check(tab[i] is None)
            target=0 if i==5 else 1
            check(best[0]==(48 if i==5 else 24))
            check(all(((m>>i)&1)==target for m,b in bounds.items() if b==best[0]))
            point=z[0]+POINTS[i][0],z[1]+POINTS[i][1]
            collision[target]=point
    if (w,h)==(B,0):
        check(collision=={0:(2,1),1:(3,-2)} and (dx,dy)==(1,-3))
        check(total[0]==144)
        print("incompatible black/white maxima at",collision)
    return total


if __name__=="__main__":
    e=graph()
    for i in range(4):
        for j in range(3):
            components(e,i,j)
    for w,h in sorted(set((w,h) for seq in CYCLES.values() for w,h in seq)):
        b,iso=local_bounds(w,h)
        print(w,h,"upper middle",str(F(b,24)),"upper isolated",iso)
        if w==C:
            check(b==24)
        if w==A:
            check(iso==-1)
    path,heads,_,(initial,final)=trace(W*32,1)
    band={z for z in final if 32<=z[0]<34}
    check(len(band)==12)
    check(all(any((x+i,y+j) in final for i,j in D) for x,y in band))
    print("mature W isolated",0)

