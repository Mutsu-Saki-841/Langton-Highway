"""Tight cycles and their auxiliary cell counts. Python 3.10+, standard library."""
from itertools import product

from isolation import D, W, trace, check
from eight_angles import TABLE, SUPPORT, graph

A = "00001001"
B = "00001101101011"
C = "0000111101"
D18 = "000010010000101111"
# Entries specify the actual starting direction of the word.
CYCLES = {
    (0,0): [(A,3), (B,1), (C,2)],
    (0,1): [(A,1)],
    (1,0): [(A,2), (B,1), (D18,3)],
    (2,0): [(B,0)],
    (3,0): [(A,2)],
    (3,1): [(A,0)],
}


def verify(edges,s,j):
    if s<3:
        a,b=SUPPORT[s][j]
        arcs=[(x,y,a*u+b*v+delta[s]-12) for x,y,u,v,delta,_ in edges]
    else:
        arcs=[(x,y,(8*j-4)*v-1) for x,y,u,v,delta,_ in edges]
    p={z:0 for x,y,_ in arcs for z in (x,y)}
    for _ in range(200):
        nxt=p.copy()
        for x,y,w in arcs:
            nxt[y]=max(nxt[y],p[x]+w)
        if nxt==p:
            break
        p=nxt
    check(all(p[y]>=p[x]+w for x,y,w in arcs))
    tight={(x,y) for x,y,w in arcs if p[y]==p[x]+w}
    initial=len(tight)
    for r in range(len(p)+1):
        vertices={x for x,y in tight}&{y for x,y in tight}
        next_edges={(x,y) for x,y in tight if x in vertices and y in vertices}
        if next_edges==tight:
            break
        tight=next_edges
    check(len(tight)==len(vertices))
    succ=dict(tight)
    print("table",s+1,"case",j+1,"max",max(p.values()),"tight",initial,
          "rounds",r,"vertices",len(vertices))
    for w,h in CYCLES.get((s,j),()):
        word=w*6
        path,heads,*_=trace(word,h)
        n=len(w)
        check(heads[n]==h)
        # The heading recorded in a vertex is the heading AFTER its 20 bits.
        seq=[(word[i:i+20],heads[i+20]) for i in range(n+1)]
        check(seq[0]==seq[-1])
        for a,b in zip(seq,seq[1:]):
            check(succ.pop(a)==b)
        if s<3:
            a,b=SUPPORT[s][j]
            x,y=path[n]
            residual=12*n-a*x-b*y
            check(residual%12==0)
            print(w,h,"motion",x,y,"required change",residual//12)
    check(not succ)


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
    centers={norm((a-i,b-j)) for a,b in path[:-1] for i,j in ((0,0),*D)}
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
    # Maximum possible changes of 12*J1, 12*J2 and the all-axis
    # isolated-cell indicator, with unvisited colors shared. Unread colors are arbitrary but unchanged.
    total=[0]*3
    for z in centers:
        tab=[history((z[0]+i,z[1]+j)) for i,j in ((0,0),*D)]
        H=(sum(z)+h)%2
        best=[-100]*3
        for mask in range(32):
            c=[entry if entry is not None else ((mask>>i)&1,)*2
               for i,entry in enumerate(tab)]
            def value(t):
                Z,N,E,S,W=(x[t] for x in c)
                m=N+2*E+4*S+8*W
                return H*Z*TABLE[0][m],H*Z*TABLE[1][m],int(Z and not m)
            old,new=value(0),value(1)
            for i in range(3):
                best[i]=max(best[i],new[i]-old[i])
        total=[a+b for a,b in zip(total,best)]
    return total


if __name__=="__main__":
    edges=graph()
    for i in range(4):
        for j in range(3 if i<3 else 2):
            verify(edges,i,j)
    for w,h in sorted(set(item for seq in CYCLES.values() for item in seq)):
        result=local_bounds(w,h)
        print(w,h,"upper changes 12 J1, 12 J2, isolated:",result)
        if w==A:
            check(result[2]==-1)
        if w==C:
            check(result[0]==-12)
        if w==D18:
            check(result[1]==3)
    # Periodic W cannot produce isolated black centers in the interior.
    path,heads,known,(before,after)=trace(W*30,0)
    band={z for z in after if -30<=z[0]<-28}
    check(len(band)==12)
    check(all(any((z[0]+i,z[1]+j) in after for i,j in D) for z in band))
    print("W isolated in the two mature columns:",0)
