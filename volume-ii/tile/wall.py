"""Flow through finite layers next to an outermost vertical column.
Heuristic LP only. x=0 is the highest occupied column. Sources from the left."""
from flux import *
import math

def paths(w,left,h):
    # x horizontal position normalized by x_left
    tr=[0]*(len(w)+1)
    hd=[0]*(len(w)+1);hd[left]=h
    for i in range(left-1,-1,-1):
        tr[i]=tr[i+1]-D[hd[i+1]]
        hd[i]=(hd[i+1]+1-2*int(w[i]))%4
    for i in range(left,len(w)):
        hd[i+1]=(hd[i]-1+2*int(w[i]))%4
        tr[i+1]=tr[i]+D[hd[i+1]]
    return tr,hd

def hits(P,xstop):
    # binary mask, whole P is initially white
    root=0
    states={root}
    waiting=deque([root])
    ports=[(z,h) for z in P for h in headings(z) if z-D[h] not in P and (z-D[h]).real<=xstop]
    while waiting:
        a=waiting.popleft()
        for z,h in ports:
            b=a
            positions=[]
            w=''
            while z in P:
                j=P.index(z)
                c=(b>>j)&1
                w+=str(c)
                if w[-8:] not in good(min(len(w),8)):break
                positions.append((z,h,b))
                b^=1<<j
                h=(h-1+2*c)%4
                z+=D[h]
            else:
                if z.real>xstop:continue
                if b not in states:
                    states.add(b);waiting.append(b)
                yield a,b,w,positions

@lru_cache(None)
def terms(left,right):
    S=sorted(trim(words(left+right+1)))
    tr={}
    for w in S:
        for h in range(4):
            q,d=paths(w,left,h)
            tr[w,h]=(int(max(z.real for z in q)),q,d)
    return tr


def wall(left,right,width,names,show=True):
    G=Data()
    X=defaultdict(dict)
    S=terms(left,right)
    for (w,h),(p,tr,hs) in S.items():
        for x in range(1-width,1-p):
            j=G.var(('X',w,h,x))
            X[x,h][w]=j
            if x+tr[left-1].real>=1-width:G.add(('flow',w[:-1],h,x),j,1)
            u=x+int(tr[left+1].real)
            if u>=1-width:G.add(('flow',w[1:],hs[left+1],u),j,-1)
    if show:print('words',len(S)//4,'times',len(G.keys),flush=True)
    nx=len(G.keys)
    for name in names:
        P=patches(name)
        p=0 if len(name)<3 or name[-1]!='b' else 1
        R=int(max(z.real for z in P))
        L=[z+p for z in P]
        maps={(z,h,w):obs(w,z,h,L,left,right) for z in L for h in headings(z) for w,t in S if t==h}
        a0=0
        start=len(G.keys)
        for j0 in range(1-width,1-R):
            labels={}
            def label(z,h,pre,post):
                key=(z,h,pre,post)
                return labels.setdefault(key,('match',name,j0,len(labels)))
            for z in L:
                x=j0+int(z.real)-p
                for h in headings(z):
                    for w,j in X[x,h].items():
                        pre,post=maps[z,h,w]
                        G.add(label(z,h,pre,post),j,1)
            states=set()
            for a,b,w,path in hits(L,p-j0):
                j=G.var(('Y',name,j0,a,path[0][:2]))
                states.add(b)
                if a!=a0:G.add(('mask',name,j0,a),j,1,True)
                if b!=a0:G.add(('mask',name,j0,b),j,-1,True)
                for t,(z,h,m) in enumerate(path):
                    G.add(label(z,h,w[max(0,t-left):t],w[t:t+right+1]),j,-1)
        if show:print(name,'tours',len(G.keys)-start,flush=True)
    G.mass=[int(i<nx) for i in range(len(G.keys))]
    G.sparse()
    if show:print('matrix',G.M.shape,'nonzeros',G.M.nnz,flush=True)
    return G,X


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('left',type=int)
    ap.add_argument('right',type=int)
    ap.add_argument('width',type=int)
    ap.add_argument('names',nargs='+')
    a=ap.parse_args()
    t=time.time()
    G,X=wall(a.left,a.right,a.width,a.names)
    print('built',time.time()-t,flush=True)
    c=[0]*len(G.keys)
    for w,i in X[0,3].items():c[i]=1
    lp=G.query(c,'top')
    print('time',time.time()-t)
    sol=lp.getSolution().col_value
    print('active',sum(x>1e-8 for x in sol),'top')
    for x,j in sorted(((x,j) for j,x in enumerate(sol) if c[j] and x>1e-8),reverse=True)[:15]:
        print(G.keys[j],x)
