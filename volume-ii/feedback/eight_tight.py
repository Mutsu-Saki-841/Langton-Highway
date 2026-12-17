"""Tight circuits for the oriented projection and their local black counts."""
from eight_projection import words, DIR, require


def tight_graph():
    edges = []
    for w in words():
        for h in range(4):
            g = (h + 1 - 2*int(w[0])) % 4
            dx,dy = DIR[g]
            edges.append(((w[:8],h),(w[1:],g),-10*dx-12*dy-3))
    pot = {u:0 for a,b,w in edges for u in (a,b)}
    for _ in range(31):
        old = pot.copy()
        for u,v,w in edges:
            pot[v] = max(pot[v],old[u]+w)
    require(all(pot[v] >= pot[u]+w for u,v,w in edges))
    tight = {(u,v) for u,v,w in edges if pot[v]==pot[u]+w}
    print("tight edges:",len(tight))
    for r in range(len(pot)+1):
        left = {u for u,v in tight}
        right = {v for u,v in tight}
        keep = {(u,v) for u,v in tight if u in right and v in left}
        if keep==tight:
            break
        tight=keep
    print("rounds:",r,"core vertices:",len(left),"core edges:",len(tight))
    require(len(left)==len(right)==len(tight)==22)
    succ=dict(tight)
    expected=[("00001001",2),("00001101101011",1)]
    for w,h in expected:
        start=u=(w[:8],h)
        for c in w:
            require(u[0][0]==c)
            u=succ.pop(u)
        require(u==start)
    require(not succ)
    return expected


def period(word, h0, index):
    x=y=0
    h=h0
    read=[]
    for c in word:
        read.append(((x,y),int(c)))
        h=(h+1-2*int(c))%4
        x+=DIR[h][0]
        y+=DIR[h][1]
    require(h==h0)
    require((x,y)==[(0,-2),(-3,-1)][index])
    # Choose the nonzero axis used for a slice. Expand from arbitrary integer
    # copies, using the axis to determine *all* possible visit indices.
    ax=1-index
    step=(x,y)[ax]
    def history(z):
        A=[]
        for t,(p,c) in enumerate(read):
            shift=(z[ax]-p[ax])//step
            if (p[0]+shift*x,p[1]+shift*y)==z:
                A.append((len(word)*shift+t,c))
        A.sort()
        require(all(a[1]!=b[1] for a,b in zip(A,A[1:])))
        if not A:
            return "?"
        return str(A[0][1])+str(1-A[-1][1])
    # All centers which could change: a read point, its west neighbor, or
    # its north neighbor. Keep centers with a horizontal incoming axis.
    shifts=((0,0),(1,0),(0,-1))
    centers=set()
    for (a,b),_ in read:
        for i,j in shifts:
            u,v=a-i,b-j
            k=-((u,v)[ax]//step)
            z=(u+k*x,v+k*y)
            require(step<z[ax]<=0)
            if (sum(z)-h0)%2:
                centers.add(z)
    print("period",word,"initial",h0,"displacement",x,y)
    total=0
    for z in sorted(centers):
        states=[history((z[0]+i,z[1]+j)) for i,j in shifts]
        best=-100
        for m in range(8):
            c=[s if s!="?" else str((m>>j)&1)*2 for j,s in enumerate(states)]
            def J(k):
                return int(c[0][k])*(1+2*int(c[1][k]==c[2][k]=="0"))
            best=max(best,J(1)-J(0))
        if best or any(s not in ("00","11","?") for s in states):
            print(z,*states,best)
        total+=best
    require(total==[0,-1][index])
    print("upper",total)


if __name__=="__main__":
    for index,(word,h) in enumerate(tight_graph()):
        period(word,h,index)
