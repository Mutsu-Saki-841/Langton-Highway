"""Local feasibility experiment for 8-legal tracks. Floating LP for discovery.
A cell is either unvisited (and white), visited white, or visited black.
One patch is visited in excursions. Each frame is counted in all four rotations
and all translates consistent with the parity of its prescribed heading."""
from collections import defaultdict, Counter, deque
from functools import lru_cache
from itertools import product
from pathlib import Path
import time, argparse, sys

W='10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110'
D=(1j,-1,-1j,1)
@lru_cache(None)
def good(k):
    v=W*(2+k//104)
    return {v[i:i+k] for i in range(104)}

def words(length):
    if length<=8:return good(length)
    terms=[(w,history(w)) for w in good(8)]
    for _ in range(8,length):
        nxt=[]
        for w,(z,h,a) in terms:
            for c in '01':
                if w[-7:]+c not in good(8) or a.get(z,c)!=c:continue
                g=(h-1+2*int(c))%4
                b=a.copy();b[z]=str(1-int(c))
                nxt.append((w+c,(z+D[g],g,b)))
        terms=nxt
    return {w for w,_ in terms}


def history(w):
    z=h=0
    a={}
    for c in w:
        assert a.get(z,c)==c
        a[z]=str(1-int(c))
        h=(h-1+2*int(c))%4
        z+=D[h]
    return z,h,a

def trim(terms):
    while True:
        a={w[1:] for w in terms}
        b={w[:-1] for w in terms}
        s={w for w in terms if w[:-1] in a and w[1:] in b}
        if len(s)==len(terms):return s
        terms=s

def headings(z):
    return (1,3) if int(z.real+z.imag)%2 else (0,2)

def patches(name):
    if name=='tri':return [x+y*1j for x in range(3) for y in range(3-x)]
    if name=='plus':return [0,1,-1,1j,-1j]
    if name=='dia':return [x+y*1j for x in range(4) for y in range(4) if abs(x-1.5)+abs(y-1.5)<=2]
    return [x+y*1j for x in range(int(name[0])) for y in range(int(name[1]))]

def tours(P,parity=0):
    P=[z+parity for z in P]
    root=bytes(len(P))
    states={root}
    waiting=deque([root])
    ports=[(z,h) for z in P for h in headings(z) if z-D[h] not in P]
    while waiting:
        a=waiting.popleft()
        for z,h in ports:
            b=bytearray(a)
            positions=[]
            w=''
            while z in P:
                j=P.index(z)
                c=int(b[j]==2)
                w+=str(c)
                if w[-8:] not in good(min(len(w),8)):break
                positions.append((z,h,int(b[j]==0)))
                b[j]=2-c
                h=(h-1+2*c)%4
                z+=D[h]
            else:
                b=bytes(b)
                if b not in states:
                    states.add(b);waiting.append(b)
                yield a,b,w,positions


def obs(w,z,h,P,left,right):
    # Inverse rotations from a time mark at offset left.
    i=left; j=left+1
    p=z; d=h
    while i>0:
        p-=D[d]
        if p not in P:break
        i-=1
        d=(d+1-2*int(w[i]))%4
    while j<=left+right:
        h=(h-1+2*int(w[j-1]))%4
        z+=D[h]
        if z not in P:break
        j+=1
    return w[i:left],w[left:j]


class Data:
    def __init__(self):
        self.keys=[]
        self.rows={}
        self.bounds=[]
        self.entries=[]
    def var(self,key):
        self.keys.append(key)
        return len(self.keys)-1
    def add(self,k,j,a,ineq=False):
        if k not in self.rows:
            self.rows[k]=len(self.bounds)
            self.bounds.append(ineq)
        self.entries.append((self.rows[k],j,a))
    def sparse(self):
        import numpy as np
        from scipy.sparse import coo_matrix
        i,j,x=zip(*self.entries)
        self.M=coo_matrix((x,(i,j)),shape=(len(self.bounds),len(self.keys)),dtype=np.float64).tocsr()
        self.M.sum_duplicates();self.M.eliminate_zeros()
        self.ub=np.zeros(len(self.bounds))
        self.lb=np.where(self.bounds,-np.inf,0.)
    def query(self,c,kind='mass',presolve='on'):
        import highspy as H
        import numpy as np
        lp=H.Highs()
        lp.setOptionValue('output_flag',False)
        lp.setOptionValue('threads',1)
        lp.setOptionValue('presolve',presolve)
        M=self.M
        C=np.array(c,dtype=np.float64)
        n=len(self.keys)
        lp.addCols(n,-C,np.zeros(n),np.full(n,np.inf),0,[],[],[])
        lp.addRows(M.shape[0],self.lb,self.ub,M.nnz,M.indptr,M.indices,M.data)
        row=np.flatnonzero(self.mass if kind=='mass' else C).astype(np.int32)
        lp.addRow(1.,1.,len(row),row,np.ones(len(row)))
        lp.run()
        status=lp.modelStatusToString(lp.getModelStatus())
        print(status, -lp.getObjectiveValue(), 'iterations',lp.getInfo().simplex_iteration_count,flush=True)
        return lp


def build(left,right,names,show=True):
    G=Data()
    X=defaultdict(dict)
    words0=words(left+right+1)
    S=sorted(trim(words0))
    for w in S:
        z,h,a=history(w[:left])
        fresh=(z not in a and w[left]=='0')
        for f in range(1+fresh):
            k=G.var(('X',w,f))
            X[w][f]=k
            G.add(('flow',w[:-1]),k,1)
            G.add(('flow',w[1:]),k,-1)
    if show:print('words',len(words0),len(S),'marked variables',len(G.keys),flush=True)
    nx=len(G.keys)
    for name in names:
        P=patches(name)
        p=0 if len(name)<3 or name[-1]!='b' else 1
        L=set(z+p for z in P)
        a0=bytes(len(P))
        labels={}
        def label(z,h,f,pre,post):
            key=(z,h,f,pre,post)
            return labels.setdefault(key,('match',name,len(labels)))
        start=len(G.keys)
        for w,v in X.items():
            for z in L:
                for h in headings(z):
                    pre,post=obs(w,z,h,L,left,right)
                    for f,j in v.items():G.add(label(z,h,f,pre,post),j,1)
        states=set()
        for a,b,w,path in tours(P,p):
            j=G.var(('Y',name,a,path[0][:2]))
            states.add(b)
            if a!=a0:G.add(('mask',name,a),j,1,True)
            if b!=a0:G.add(('mask',name,b),j,-1,True)
            for t,(z,h,f) in enumerate(path):
                G.add(label(z,h,f,w[max(0,t-left):t],w[t:t+right+1]),j,-1)
        if show:print(name,'states',len(states),'tours',len(G.keys)-start,'labels',len(labels),flush=True)
    G.mass=[int(i<nx) for i in range(len(G.keys))]
    G.sparse()
    if show:print('matrix',G.M.shape,'nonzeros',G.M.nnz,flush=True)
    return G,X

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('left',type=int)
    ap.add_argument('right',type=int)
    ap.add_argument('names',nargs='+')
    a=ap.parse_args()
    t=time.time()
    G,X=build(a.left,a.right,a.names)
    print('built',time.time()-t,flush=True)
    c=[0]*len(G.keys)
    for w,v in X.items():
        if w not in good(len(w)) and 1 in v:c[v[1]]=1
    lp=G.query(c)
    print('time',time.time()-t)
    sol=lp.getSolution().col_value
    print('active',sum(x>1e-8 for x in sol),'top')
    for x,j in sorted(((x,j) for j,x in enumerate(sol) if c[j] and x>1e-8),reverse=True)[:12]:
        print(G.keys[j],x)
