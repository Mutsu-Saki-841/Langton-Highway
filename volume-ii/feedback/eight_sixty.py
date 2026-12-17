"""Six-neighbor potentials for sparse length-eight defects. Python 3.10+, standard library."""
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256

from isolation import D, W, trace, words, add, check
from eight_rollback import seed

POINTS=((0,0),*D,(1,1),(-1,-1))
WINDOW=30
GAP=10
# Local order N,E,S,W,NE,SW, low bit first. Only for horizontal arrivals.
MIDDLE=(
    2,1,1,0,1,1,0,0,0,0,0,0,0,0,0,0,
    1,1,1,0,1,1,0,0,0,0,0,0,0,0,0,0,
    2,1,1,0,2,1,1,0,1,1,0,0,0,0,0,0,
    1,1,1,0,1,1,1,0,1,1,0,0,0,0,0,0,
)
# All three tables and all supports in units of 1/24.
SUPPORT=(
    ((-99,-71),(96,0),(0,0)),
    ((-96,-96),(96,0),(0,0)),
    ((-72,-112),(48,96),(0,0)),
    ((0,-96),(0,96),(0,0)),  # dense slabs
)


def value(par,mask):
    if not(mask&1):
        return (0,0,0)
    m=mask>>1
    if not par:
        return (6*int(not(m&27)),0,0)
    horiz=not(m&2) and (not(m&8) or bool(m&32 and not(m&4)))
    return 19*int(horiz),24*MIDDLE[m],32*int(not(m&9))


def cut(times,t):
    z=t
    for i in reversed(times):
        if i>=t:
            continue
        if i<z-GAP or i<t-WINDOW:
            break
        z=i
    return z


@lru_cache(maxsize=None)
def changes(par,A,B,U):
    """Unseen colors must be identical on either side of a settlement."""
    check(not((A|B)&U))
    best=[-1000]*3
    extra=U
    while True:
        a=value(par,A|extra)
        b=value(par,B|extra)
        for j in range(3):
            best[j]=max(best[j],b[j]-a[j])
        if extra==0:
            return best
        extra=(extra-1)&U


def graph():
    edges=[]
    for w in words(WINDOW+1,WINDOW+1):
        for h in range(4):
            path,heads,_,(first,_) = trace(w,h)
            hist={}
            for t,z in enumerate(path[:-1]):
                hist.setdefault(z,[]).append(t)
            # Every center whose seven sites have nonempty history.
            centers={(x-i,y-j) for x,y in hist for i,j in POINTS}
            ds=[0,0,0,0]
            for z in centers:
                pts=[add(z,d) for d in POINTS]
                times=sorted(t for p in pts for t in hist.get(p,()))
                a,b=cut(times,WINDOW),cut(times,WINDOW+1)
                check(a<=b)
                if a==b:
                    continue
                A=B=U=0
                for i,p in enumerate(pts):
                    if p not in hist:
                        U|=1<<i
                        continue
                    A|=((int(p in first)+sum(t<a for t in hist[p]))%2)<<i
                    B|=((int(p in first)+sum(t<b for t in hist[p]))%2)<<i
                if A==B:
                    continue
                bounds=changes((sum(z)+h)%2,A,B,U)
                for j in range(3):
                    ds[j]+=bounds[j]
            start=(w[:-1],heads[WINDOW])
            end=(w[1:],heads[-1])
            x,y=D[end[1]]
            edges.append((start,end,x,y,ds))
    return edges


def certificate(edges,s,j):
    a,b=SUPPORT[s][j]
    arcs=[(u,v,a*x+b*y+ds[s]-24) for u,v,x,y,ds in edges]
    vertices=sorted({z for u,v,_ in arcs for z in (u,v)})
    check((len(vertices),len(edges))==(11536,13412))
    p=dict.fromkeys(vertices,0)
    for r in range(1,200):
        nxt=p.copy()
        for u,v,w in arcs:
            nxt[v]=max(nxt[v],p[u]+w)
        if nxt==p:
            break
        p=nxt
    check(all(p[v]>=p[u]+w for u,v,w in arcs))
    check(min(p.values())==0 and max(p.values())<=24*35)
    dig=sha256("".join(str(p[v])+"\n" for v in vertices).encode("ascii")).hexdigest()
    print(s+1,j+1,"rounds",r,"max",max(p.values()),"sha256",dig)
    return {(u,v) for u,v,w in arcs if p[v]==p[u]+w}


def confirm():
    seed()
    for par in (0,1):
        for m in range(64):
            f=value(par,m*2+1)
            check(f[0]<=(19 if par else 6))
            check(f[1]<=24*par*(1+int(not(m&9))))
            check(f[2]<=16*par*(1+int(not(m&9))))
            for bit in (1,2,4,8,16,32):
                b=value(par,2*(m|bit)+1)
                for i in range(3):
                    gain=(19,24,0)[i] if bit==32 and par else 0
                    check(b[i]<=f[i]+gain)
            if m&16:
                check(f[1]<=24)
    for s,ends in enumerate([((1,0),(25,3)),((25,3),(1,2)),((1,2),(0,1))]):
        (x,y),(a,b),_=SUPPORT[s]
        for u,v in ends:
            check(-x*u-y*v>=96*(u+v))
            check(a*u+b*v>=96*abs(u-v))
    path,heads,_,(first,final)=trace(W*32,1)
    check(path[104]==(2,2))
    masks=sorted(sum((add(z,d) in final)<<k for k,d in enumerate(POINTS[1:]))
                 for z in final if 32<=z[0]<34 and (sum(z)+1)%2)
    check(len(masks)==4 and all(MIDDLE[m]==0 for m in masks))
    print("W mature H masks",masks)
    check(30*(112-24)+(30+10)*7*48+35*24<=24*900)
    check(F(19,72)+(56-F(19,18))/75<1)
    check(F(56*25-4*3,28)<50)
    check(F(2,9)+F(56,75)<1)
    check(F(3,5)+F(28,75)<1)
    check(F(4,3)**17>2**7 and 8*(5+F(17,7))<60)


if __name__=="__main__":
    confirm()
    e=graph()
    print("vertices",11536,"edges",len(e))
    for i in range(4):
        for j in range(3):
            certificate(e,i,j)

