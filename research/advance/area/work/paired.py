from shortblocks import *
from collections import Counter
from functools import lru_cache
def template(w,h,front):
    _,_,_,moves0 = replay(w)
    # isolated template may be inconsistent?
    def rot(a,b):return ((a,b),(b,-a),(-a,-b),(-b,a))[h]
    x,y,g=replay(w)[0]
    dx,dy=rot(x,y)
    if front:dx,dy=-dx,-dy
    sites=[]
    for a,b,_,c in moves0:
        i,j=rot(a,b)
        sites.append((i+dx,j+dy,c)if front else(i,j,c))
    if front:sites.reverse()
    return dx,dy,sites
def paint(hist,a,b,t,front):
    for i,j,c in t[2]:
        z=(i+a,j+b)
        if z not in hist:hist[z]=(c,c);continue
        l,r=hist[z]
        if (l if front else r)==c:return False
        hist[z]=(c,r)if front else(l,c)
    return True
def both(xmax=20,bmax=3,which='D'):
    P0=template(M+D,0,True)
    Q0=template(expand(which),0,False)
    pP=min(y for x,y,c in P0[2]);pQ=min(y for x,y,c in Q0[2])
    bc={('B',True):template(B,2,True),('B',False):template(B,0,False),('C',True):template(C,2,True),('C',False):template(C,0,False)}
    pP=min(pP,*(y for (k,t),(_,_,q)in bc.items()if t for x,y,c in q))
    pQ=min(pQ,*(y for (k,t),(_,_,q)in bc.items()if not t for x,y,c in q))
    center=template(D,2,False)
    board={}
    assert paint(board,0,0,center,False)
    def key(x,y,u,v,b,hist):
        floor=min(y+pP if x!=None else 10**7,v+pQ if u!=None else 10**7)
        o=x if x!=None else u
        return (None if x==None else (x-o,y-floor),None if u==None else(u-o,v-floor),b,
           tuple(sorted((i-o,j-floor,c,d)for(i,j),(c,d)in hist.items()if j>=floor)))
    S=[key(0,0,*center[:2],0,board)];paths=[('','')];ix=set(S);reach={};maxr=0;counts=Counter()
    for idx,(p,q,b,memo)in enumerate(S):
        x,y=p if p else(None,None);u,v=q if q else(None,None)
        a,r=paths[idx]
        front=bool(not q or (p and y+pP<=v+pQ))
        counts[bool(p),bool(q)]+=1
        for k in ('D','B','C'):
            if not front and k=='B'and b==bmax:continue
            g=(P0 if front else Q0)if k=='D'else bc[k,front]
            hist={(i,j):(c,d) for i,j,c,d in memo}
            if not paint(hist,x if front else u,y if front else v,g,front):continue
            xx,yy,uu,vv=x,y,u,v
            l,t=a,r;nb=b
            if front:
                l=k+l
                if k=='D':xx=yy=None
                else:xx+=g[0];yy+=g[1]
            else:
                t+=k
                if k=='D':uu=vv=None
                else:uu+=g[0];vv+=g[1];nb+=int(k=='B')
            if xx==None and uu==None:
                assert replay(M+expand(l+'D'+t[:-1]+which))
                reach.setdefault(nb,l+'D'+t[:-1]+which)
                continue
            if xx!=None and uu!=None:
                maxr=max(maxr,abs(xx-uu))
                if abs(xx-uu)>xmax:raise ValueError((xx,uu,l,t))
            w=key(xx,yy,uu,vv,nb,hist)
            if w not in ix:
                ix.add(w);S.append(w);paths.append((l,t))
    print(len(S),counts,maxr,reach)
    return S,paths
if __name__=='__main__':both(bmax=5)
