"""Fixed-point search among overestimates of possible time windows in a finite
set of virgin columns ending at x=0. Spatial mask before the centre of each
window is partially visible from the entire window. All choices must be reachable
from the all-white mask by entering only through the allowed ports."""
from wall import *

class Support:
    def __init__(self, left,right,width):
        self.left=left
        self.right=right
        self.width=width
        v=terms(left,right)
        self.w=[]
        self.idx={}
        self.r=defaultdict(list)
        for (w,h),(p,tr,hs) in v.items():
            for x in range(1-width,1-p):
                i=len(self.w)
                self.w.append((w,h,x,tr,hs))
                self.r[x,h].append(i)
                self.idx[w,h,x]=i
        # Nearest neighbours and temporal consistency.
        a=defaultdict(list);b=defaultdict(list)
        for i,(w,h,x,q,d) in enumerate(self.w):
            a[w[:-1],h,x].append(i)
            b[w[1:],d[left+1],x+int(q[left+1].real)].append(i)
        self.neighbours=[]
        for i,(w,h,x,q,d) in enumerate(self.w):
            pred=b[w[:-1],h,x] if x+q[left-1].real> -width else [i]
            post=a[w[1:],d[left+1],x+int(q[left+1].real)] if x+q[left+1].real> -width else [i]
            self.neighbours.append((pred,post))
        self.active=bytearray(b'\1'*len(self.w))

    def prune(self):
        A=self.active
        while True:
            n=sum(A)
            for i,(prev,nxt) in enumerate(self.neighbours):
                if A[i] and (not any(A[j] for j in prev) or not any(A[j] for j in nxt)):
                    A[i]=0
            if sum(A)==n:return
    def stats(self):
        x=sum(self.active[i] for i in self.r[0,3])
        return (sum(self.active),x)

class Table:
    def __init__(self,S,name,x0):
        base=name.rstrip('b')
        par=int(name!=base)
        self.name=name
        self.x0=x0
        L=[z+par for z in patches(base)]
        self.L=L
        cells={z:1<<j for j,z in enumerate(L)}
        steps=[]
        index={}
        covered=defaultdict(list)
        for a,b,w,path in hits(L,par-x0):
            st=[]
            for t,(z,h,m) in enumerate(path):
                key=(z,h,m)
                k=index.setdefault(key,len(index))
                st.append(k)
                covered[z,h].append(m)
            steps.append((a,b,st))
        self.states=1<<len(L)
        self.steps=steps
        self.columns=len(index)
        matches=[]
        view={}
        for z in L:
            x=x0+int(z.real)-par
            for h in headings(z):
                rows=set(covered[z,h])
                for i in S.r[x,h]:
                    w,_,_,q,d=S.w[i]
                    yes=no=0
                    for t in itertools.chain(range(S.left,len(w)), range(S.left-1,-1,-1)):
                        bit=cells.get(z+q[t],0)
                        if bit==0 or bit&(yes|no):continue
                        if int(w[t])^(t<S.left):yes|=bit
                        else:no|=bit
                    key=(z,h,yes,no)
                    if key not in view:
                        view[key]=[index[z,h,m] for m in rows if (yes&m)==yes and not(no&m)]
                    matches.append((i,view[key]))
        self.matches=matches

    def update(self,S):
        n=self.columns
        A=S.active
        allowed=bytearray(n)
        for i,js in self.matches:
            if A[i]:
                for j in js:allowed[j]=1
        out=defaultdict(list)
        for a,b,st in self.steps:
            if all(allowed[j] for j in st):out[a].append((b,st))
        reachable=bytearray(n)
        masks={0}
        stack=[0]
        while stack:
            for b,st in out[stack.pop()]:
                for j in st:reachable[j]=1
                if b not in masks:
                    masks.add(b);stack.append(b)
        changed=0
        for i,js in self.matches:
            if A[i] and not any(reachable[j] for j in js):
                changed+=1
                A[i]=0
        return changed,len(masks)

import itertools
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('left',type=int)
    ap.add_argument('right',type=int)
    ap.add_argument('width',type=int)
    ap.add_argument('names',nargs='+')
    a=ap.parse_args()
    t=time.time()
    S=Support(a.left,a.right,a.width)
    print('start',S.stats(),flush=True)
    S.prune()
    print('temporal',S.stats(),time.time()-t,flush=True)
    tabs=[]
    for name in a.names:
        P=patches(name.rstrip('b'))
        R=int(max(z.real for z in P))
        for j0 in range(-R,-a.width,-1):
            tb=Table(S,name,j0)
            tabs.append(tb)
            c,n=tb.update(S)
            S.prune()
            print(name,j0,len(tb.steps),n,c,S.stats(),round(time.time()-t,2),flush=True)
    while True:
        c=0
        for tb in tabs:
            n,_=tb.update(S)
            c+=n
        S.prune()
        print('again',c,S.stats(),round(time.time()-t,2),flush=True)
        if c==0:break
    print('surviving words', [S.w[i][0] for i in S.r[0,3] if S.active[i]][:20])
