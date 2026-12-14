from regceg import *
import regshort
from paired import template,paint
T22='110000110110000110000110'
def oracle(x,z,p,q):
    mid=D
    if ':' in x:
        x,mid=x.split(':')
    # Left prefix x ending heading South. Right suffix z starts heading North. B,C filling with p,q counts. Negative p/q >= -number no upper bound encoded via special number.
    if not replay(x)or not replay(z):return True
    P0=template(x,(2-replay(x)[0][2])%4,True)
    Q0=template(z,0,False)
    pP=min(y for x,y,c in P0[2]);pQ=min(y for x,y,c in Q0[2])
    bc={('B',True):template(B,2,True),('B',False):template(B,0,False),('C',True):template(C,2,True),('C',False):template(C,0,False)}
    bc['T',False]=template(T22,0,False)
    pP=min(pP,*(y for (k,t),(_,_,q0)in bc.items()if t for x,y,c in q0))
    pQ=min(pQ,*(y for (k,t),(_,_,q0)in bc.items()if not t for x,y,c in q0))
    center=template(mid,2,False)
    board={}
    assert paint(board,0,0,center,False)
    def key(x,y,u,v,a,b,hist):
        floor=min(y+pP if x!=None else 10**7,v+pQ if u!=None else 10**7)
        o=x if x!=None else u
        return (None if x==None else (x-o,y-floor),None if u==None else(u-o,v-floor),a,b,
           tuple(sorted((i-o,j-floor,c,d)for(i,j),(c,d)in hist.items()if j>=floor)))
    S=[key(0,0,*center[:2],p,q,board)];ix=set(S)
    for idx,(pt,qt,a,b,memo)in enumerate(S):
        x,y=pt if pt else(None,None);u,v=qt if qt else(None,None)
        front=bool(not qt or (pt and y+pP<=v+pQ))
        for k in (('D','B','C')if front else('D','B','C','T')):
            qty=a if front else b
            if (k=='B'and qty==0)or(k=='D'and qty not in (0,-1)):continue
            g=(P0 if front else Q0)if k=='D'else bc[k,front]
            hist={(i,j):(c,d) for i,j,c,d in memo}
            if not paint(hist,x if front else u,y if front else v,g,front):continue
            xx,yy,uu,vv=x,y,u,v;aa,bb=a,b
            if front:
                if k=='D':xx=yy=None
                else:xx+=g[0];yy+=g[1];aa=a-(k=='B')if a>=0 else min(-1,a+(k=='B'))
            else:
                if k=='D':uu=vv=None
                else:uu+=g[0];vv+=g[1];bb=b-(k=='B')if b>=0 else min(-1,b+(k=='B'))
            if xx==None and uu==None:return False
            if xx!=None and uu!=None and abs(xx-uu)>20:return False
            w=key(xx,yy,uu,vv,aa,bb,hist)
            if w not in ix:
                ix.add(w);S.append(w)
                if len(S)>7000:return False
    return len(S)
def makepaired(patterns):
    if not patterns:return (),lambda b,h:()
    mid=defaultdict(set)
    left=defaultdict(set)
    for x,p,q,z in patterns:
        mid[z].add(q)
        left[z,q].add((x,p))
    initial=frozenset((z,0,z)for z in mid)
    def options(e):
        # tag 1 right loop, tag 2 left loop, tag 3 final x
        tag,t=e
        if tag==0:
            z=t
            for q in mid[z]:yield from options((1,(z,q,q)))
        if tag==1:
            z,q,b=t
            yield (C,1,t)
            yield (T22,1,t)
            if b!=0:yield (B,1,(z,q,b-1 if b>=0 else min(-1,b+1)))
            if b in (0,-1):
                for x,p in left[z,q]:yield (D,2,(x,p))
        if tag==2:
            x,p=t
            yield (C,2,t)
            if p!=0:yield (B,2,(x,p-1 if p>=0 else min(-1,p+1)))
            if p in (0,-1):yield (x,3,None)
    @lru_cache(None)
    def branch(e):return tuple(options(e))
    @lru_cache(None)
    def feed(b,h):
        new=set(initial)
        for w,tag,t in h:
            if w[-1]!=b:continue
            if len(w)>1:new.add((w[:-1],tag,t))
            elif tag==3:return None
            else:new.update(branch((tag,t)))
        return frozenset(new)
    return initial,feed
regshort.makefold=makepaired
def basic():
 return {(M+D,-1,q,D)for q in range(4)}
if __name__=='__main__':
 for x,p,q,z in sorted(basic()):
    print(p,q,oracle(x,z,p,q),flush=True)
 z,_=get('reg1');pat=basic()
 rawtest(z,pat)
