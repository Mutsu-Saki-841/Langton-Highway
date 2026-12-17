"""Three angular black-cell tables. Integer proof checks, Python 3.10+."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product

from isolation import D, W, trace, words, add, check
from eight_rollback import rollback, WIDTH, seed

# Four bits, low to high: north, east, south, west. Values are in twelfths.
TABLE = (
    (12,12,12,0,12,12,12,0,0,0,0,0,0,0,0,0),
    (27,12,27,3,24,12,24,3,12,12,3,3,3,3,3,3),
    (18,0,18,0,18,0,18,0,0,0,0,0,0,0,0,0),
)
SUPPORT = (
    ((-48,-36),(48,12),(0,0)),
    ((-44,-48),(30,12),(0,0)),
    ((-36,-56),(24,44),(0,0)),
)


def change(hist, first, points, key):
    """Largest possible change for one center, unobserved colors shared."""
    times=sorted(t for p in points for t in hist.get(p,()))
    i,j=rollback(times,WIDTH),rollback(times,WIDTH+1)
    check(i<=j)
    if i==j:
        return [0]*len(key)
    before=after=0
    missing=[]
    for k,p in enumerate(points):
        if p not in hist:
            missing.append(k)
            continue
        before |= ((int(p in first)+sum(t<i for t in hist[p]))%2)<<k
        after  |= ((int(p in first)+sum(t<j for t in hist[p]))%2)<<k
    if before==after:
        return [0]*len(key)
    best=[-100]*len(key)
    for assn in product((0,1),repeat=len(missing)):
        add_mask=sum(b<<k for k,b in zip(missing,assn))
        A,B=before|add_mask,after|add_mask
        for s,f in enumerate(key):
            diff=(f[B>>1] if B&1 else 0)-(f[A>>1] if A&1 else 0)
            best[s]=max(best[s],diff)
    return best


def graph():
    edges=[]
    for w in words(21,21):
        for h in range(4):
            path,heads,known,(first,_) = trace(w,h)
            hist={}
            centers=set()
            for k,z in enumerate(path[:-1]):
                hist.setdefault(z,[]).append(k)
                for a,b in ((0,0),*D):
                    p=z[0]-a,z[1]-b
                    if (sum(p)+h)%2:
                        centers.add(p)
            delta=[0,0,0]
            iso=0
            for z in centers:
                ds=change(hist,first,[z,*[add(z,d) for d in D]],TABLE)
                for i in range(3):
                    delta[i]+=ds[i]
                # Separate 3-site rollback for E-W isolation.
                iso+=change(hist,first,[z,add(z,D[1]),add(z,D[3])],[(1,0,0,0)])[0]
            a=(w[:-1],heads[20])
            b=(w[1:],heads[21])
            dx,dy=D[b[1]]
            dh=(1-2*int(w[-1]))*(a[1]%2)
            edges.append((a,b,dx,dy,delta,dh+iso))
    return edges


def verify(edges):
    vertices=sorted({q for a,b,*_ in edges for q in (a,b)})
    check((len(vertices),len(edges))==(2372,2808))
    print("vertices",len(vertices),"edges",len(edges))
    index={q:i for i,q in enumerate(vertices)}
    tests=[(i,x,y) for i in range(3) for x,y in SUPPORT[i]]+[(3,0,0)]
    for i,x,y in tests:
        weights=[]
        for a,b,u,v,delta,iso in edges:
            c=x*u+y*v+delta[i]-12 if i<3 else 8*iso-3
            weights.append((index[a],index[b],c))
        p=[0]*len(vertices)
        for r in range(1,151):
            nxt=p.copy()
            for a,b,w in weights:
                nxt[b]=max(nxt[b],p[a]+w)
            if nxt==p:
                break
            p=nxt
        check(min(p)==0 and max(p)<=(425 if i<3 else 35))
        check(all(p[b]>=p[a]+w for a,b,w in weights))
        sig=sha256("".join(str(x)+"\n" for x in p).encode("ascii")).hexdigest()
        print((i+1,x,y) if i<3 else "E-W", "rounds",r,"max",max(p),"SHA256",sig)


def confirm():
    for m in range(16):
        nw=int(m&9==0)
        ew=int(m&10==0)
        a,b,c=(s[m] for s in TABLE)
        check(3*a<=12*(2+nw+ew))
        check(8*b<=12*9*(1+nw))
        check(4*c<=12*3*(1+nw))
        for mask in (1,2,4,8):
            check(all(t[m]>=t[m|mask] for t in TABLE))
    for i,ends in enumerate([((1,0),(3,1)),((3,1),(1,1)),((1,1),(0,1))]):
        (x,y),(a,b),_=SUPPORT[i]
        for u,v in ends:
            check(-x*u-y*v>=max(44*u+48*v,48*u-44*v))
            check(a*u+b*v>=max(48*u-44*v,44*v-48*u,4*u,4*v,0))
    seed()
    for h in range(4):
        path,heads,known,(first,final)=trace(W*32,h)
        step=path[104][0]
        masks=[sum((add(z,d)in final)<<k for k,d in enumerate(D))
               for z in final if 16<=z[0]/step<17 and (sum(z)+h)%2]
        scores=[sum(s[i] for i in masks) for s in TABLE]
        if h==1:
            check(scores[2]==0)
        check(max(scores)<=9*12*abs(step))
        print("W heading",h,"masks",sorted(masks),"scores/12",scores)
    check(20*(56-12)+50*27+25*27+425<=12*280)
    check(8*(10+30+12)-3*20+35<=400)
    check(F(1,3)*(F(1,3)+F(3,8))<F(1,4))
    check(F(1,3)*(F(153,3)+F(400,8))<=F(153,4))
    check(F(23,3)+2*F(23,3)+20==43)
    check(56*F(1,75)+F(1,4)<1 and 56*15+F(153,4)<900)
    check(56*F(1,100)+F(3,8)<1 and 56*F(45,4)+F(153*3,8)<900)
    check(43*F(1,75)+F(3,8)<1 and 43*15+F(153*3,8)<900)


if __name__=="__main__":
    confirm()
    verify(graph())
