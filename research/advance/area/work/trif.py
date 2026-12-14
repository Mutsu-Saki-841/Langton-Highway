from pairedceg import *
def rev_piece(w):
    return template(w,(2-replay(w)[0][2])%4,True)
def run3(x=M+D,p=-2,q=4,z=B,limit=30000,tu=True):
    # D2 starts facing south at (0,0), Q has q B (default 4), D3+B leads x=q-1.
    X=rev_piece(x)
    center=template(D,2,False)
    last=template(z,2,False)
    connector=template(D+B,0,False)
    bc={('B',True):rev_piece(B),('B',False):template(B,0,False),('C',True):rev_piece(C),('C',False):template(C,0,False),('T',False):template(T22,0,False)}
    third=[bc['C',True]]+([rev_piece(T22)]if tu else[])
    assert connector[:2]==(-4,-8)
    assert min(y for x,y,c in X[2])>=0
    delta=min(y for x,y,c in last[2])
    assert delta<=0
    pack=lambda h,x,y:tuple(sorted((a-x,b-y,l,r)for (a,b),(l,r) in h.items()))
    unpack=lambda h:{(a,b):(l,r)for a,b,l,r in h}
    # T as integer height or None, Q=(x,y) real, P=(x,y) or None, O for horizontal offset
    def key(P,Q,T,O,a,b,h,g):
        # T or Q inactive if None. Once Q is inactive, the tail is connected.
        floor=min(P[1] if P else 10000,Q[1]-8 if Q else 10000,T if T!=None else 10000)
        low=floor+(delta if T==None and Q else 0)
        for k in list(g):
            if k[1]>=low:continue
            if k in h and h[k][1]==g[k][0]:return False
            del g[k]
        for k in list(h):
            if k[1]<low:del h[k]
        if not P and not Q:return True
        if not Q:O=P[0]
        if P and Q and abs(P[0]-O)>20:raise ValueError("large gap",P,Q,T,O,a,b)
        return (None if not P else(P[0]-O,P[1]-floor),None if not Q else(Q[0]-O,Q[1]-floor),None if T==None else T-floor,a,b,pack(h,O,floor),pack(g,O,floor))
    h={}
    assert paint(h,0,0,center,False)
    S=[key((0,0),center[:2],None,0,p,q,h,{})]
    g={}
    assert paint(g,0,0,last,False)
    front=[pack({k:v for k,v in g.items()if k[1]>=0},0,0)]
    for board in front:
        for f in third:
            assert f[0]==0 and f[1]>0 and min(y for x,y,c in f[2])>=0
            g=unpack(board)
            if not paint(g,0,0,f,True):continue
            for height in range(-3-f[1],-3):
                hh={(a+q-1,b+height):t for (a,b),t in g.items()}
                k=key((0,0),center[:2],height+f[1],0,p,q,h.copy(),hh)
                if k and k not in S:S.append(k)
            m=pack({k:v for k,v in g.items()if k[1]>=f[1]},0,f[1])
            if m not in front:front.append(m)
    ids=set(S);parent=['']*len(S);metrics=Counter()
    def ins(s,tag):
        if s==True:
            print('success',parent[i]+tag);raise ValueError("found")
        if s!=False and s not in ids:
            ids.add(s);S.append(s);parent.append(parent[i]+tag)
            if len(S)>limit:raise ValueError('over',len(S))
    for i,(P,Q,T,a,b,hh,gg) in enumerate(S):
        metrics[bool(P),bool(Q),T!=None]+=1
        H=unpack(hh);G=unpack(gg)
        if Q and T==None:
            for t in range(4):
                g={}
                if paint(g,q-1,t,last,False):
                    ins(key(P,Q,t,0,a,b,H.copy(),g),'!'+str(t))
        if P and P[1]==0:
            for k in ('B','C','X'):
                if k=='B'and not a or k=='X'and a not in (-1,0):continue
                f=X if k=='X'else bc[k,True]
                h=H.copy()
                if paint(h,*P,f,True):
                    L=None if k=='X'else (P[0]+f[0],P[1]+f[1])
                    aa=a
                    if k=='B':aa=a-1 if a>0 else min(-1,a+1)
                    ins(key(L,Q,T,0,aa,b,h,G.copy()),k.lower())
        elif Q and Q[1]==8:
            if T==0 and b==0:
                assert Q[0]==q+3
                h=H.copy()
                if paint(h,*Q,connector,False):
                    if not any(k in h and h[k][1]==G[k][0]for k in G):
                        for k in G:h[k]=G[k] if k not in h else(h[k][0],G[k][1])
                        ins(key(P,None,None,0,a,b,h,{}),"*")
            for k in ('B','C','T'):
                if k=='B'and not b:continue
                f=bc[k,False]
                h=H.copy()
                if paint(h,*Q,f,False):
                    R=(Q[0]+f[0],Q[1]+f[1])
                    ins(key(P,R,T,0,a,b-(k=='B'),h,G.copy()),k)
        else:
            assert T==0
            for f in third:
                g=G.copy()
                if paint(g,q-1,0,f,True):
                    ins(key(P,Q,T+f[1],0,a,b,H.copy(),g),'^')
    print('states',len(S),metrics)
    return S
if __name__=='__main__':run3()
