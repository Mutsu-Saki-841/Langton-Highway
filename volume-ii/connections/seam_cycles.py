"""Cycle lifts in seam_cycles.md. Counts K include the original band."""
from collections import Counter
from seams import extend,need
from seams_check import synthetic,paths,trace,expand_seed


class Graph:
    def __init__(self,path,strips):
        self.path,self.strips=path,strips
        self.belong={}
        self.vertex={}
        self.next={}
        self.bound=[0]*len(strips)
        self.cycles=[]
        def table(d,axis):
            def label(t):
                p,q=path[t],path[t+1]
                return (p[1-axis],q[0]-p[0],q[1]-p[1])
            return [(t,label(t)) for t in range(len(path)-1)
                    if (path[t][axis]<d)!=(path[t+1][axis]<d)]
        for i,(axis,a,b) in enumerate(strips):
            lo,hi=table(a,axis),table(b,axis)
            need([z for t,z in lo]==[z for t,z in hi],"matching")
            ports={}
            for (l,_),(r,_) in zip(lo,hi):
                ports[l],ports[r]=r,l
            for t,p in enumerate(path):
                if not a<=p[axis]<b:
                    continue
                need(t not in self.belong and 0<t<len(path)-1,"disjoint finite band")
                self.belong[t]=i
                h=path[t+1][axis]
                if h<a or h>=b:
                    self.next[t]=(ports[t]+1,-1 if h<a else 1)
                else:
                    self.next[t]=(t+1,0)
        need(sorted(t for t,d in self.next.values())==sorted(self.next),"permutation")
        for t in self.next:
            if t in self.vertex:
                continue
            j,h,i=t,0,self.belong[t]
            chain=[]
            while j not in self.vertex:
                self.vertex[j]=len(self.cycles),h
                chain.append(j)
                need(self.belong[j]==i,"same band")
                j,delta=self.next[j]
                h+=delta
            need(j==t and abs(h)==1,"unit winding",h)
            shifts=[self.vertex[e][1] for e in chain]
            s,l=min(shifts),max(shifts)
            self.cycles.append((i,h,chain,s,l))
            self.bound[i]=max(self.bound[i],l-s)

    def run(self,size):
        t,k=0,0
        trail=[]
        expected=len(self.path)+sum(size[i]-1 for i in self.belong.values())
        while t<len(self.path):
            trail.append((t,k))
            need(len(trail)<=expected,"loop")
            if t in self.belong:
                i=self.belong[t]
                j,delta=self.next[t]
                if 0<=k+delta<size[i]:
                    t,k=j,k+delta
                    continue
            t+=1
            k=0
            if t in self.belong:
                i=self.belong[t]
                axis,a,b=self.strips[i]
                val=self.path[t-1][axis]
                need(val<a or val>=b,"entry")
                if val>=b:
                    k=size[i]-1
        need(len(trail)==expected and len(set(trail))==expected,"all visited")
        return trail

    def shortened(self,size,trail):
        # Replace each whole power by a single marker. Compare independent K.
        seen=set()
        ans=[]
        r=0
        while r<len(trail):
            t,k=trail[r]
            if t in self.vertex:
                idx,offset=self.vertex[t]
                i,sign,chain,lo,hi=self.cycles[idx]
                if -lo<=k-offset<=size[i]-1-hi:
                    need(idx not in seen and t==chain[0],"single powered block")
                    seen.add(idx)
                    ans.append(-1-idx)
                    n=size[i]-hi+lo
                    for j in range(n):
                        g= -lo+j if sign>0 else size[i]-1-hi-j
                        for z in chain:
                            need(trail[r]==(z,g+self.vertex[z][1]),"block")
                            r+=1
                    continue
            ans.append(t)
            r+=1
        need(len(seen)==len(self.cycles),"full powers")
        return ans

    def positions(self,size,trail):
        out=[]
        for t,k in trail:
            pp=list(self.path[t])
            for i,(axis,a,b) in enumerate(self.strips):
                old=self.path[t][axis]
                copies=size[i]-1
                v=k if a<=old<b else copies*(old>=b)
                pp[axis]+=(b-a)*(v-copies*(b<=0))
            out.append(tuple(pp))
        return out


def sample():
    stats=Counter()
    for steps,nx in ((14,2),(15,3)):
        for w in paths(steps,nx):
            for sign in (1,-1):
                path=synthetic(w,sign)
                cuts=[3+4*j for j in range(nx)]
                if sign<0:
                    cuts=[1-x for x in reversed(cuts)]
                x=list(zip(cuts,cuts[1:]))
                graph=Graph(path,[(0,a,b) for a,b in x])
                stats["paths"]+=1
                stats["cycles"]+=len(graph.cycles)
                stats["negative"]+=sum(r<0 for _,r,*_ in graph.cycles)
                stats["positive"]+=sum(r>0 for _,r,*_ in graph.cycles)
                base=None
                for offset in (1,5):
                    size=[val+offset for val in graph.bound]
                    trail=graph.run(size)
                    need(graph.positions(size,trail)==extend(path,x,[k-1 for k in size]),
                         "independent seams")
                    comp=graph.shortened(size,trail)
                    need(base is None or comp==base,"fixed skeleton")
                    base=comp
    print("Turning paths only, no ant colors required:",dict(stats))


def physical():
    seed=[(a+b,a-b) for a,b in [(-590,-567),(-25,-1129),(1082,-14)]]
    x=[(-578,-574),(532,536)]
    y=[(546,550)]
    path,_,_=trace(seed,128775)
    graph=Graph(path,[(0,*p) for p in x]+[(1,*p) for p in y])
    print("C 207 41  (band, winding, length, b):",
          [(i,r,len(z),hi-lo) for i,r,z,lo,hi in graph.cycles])
    base=None
    for size in ((1,1,1),(3,4,5),(35,12,18),(101,93,108)):
        trail=graph.run(size)
        more=[z-1 for z in size]
        seed2=expand_seed(expand_seed(seed,x,more[:2],0),y,more[2:],1)
        direct,_,_=trace(seed2,len(trail)-1)
        need(direct==graph.positions(size,trail),"direct ant agreement")
        stable=all(z>b for z,b in zip(size,graph.bound))
        if stable:
            comp=graph.shortened(size,trail)
            need(base is None or comp==base,"all bands compressed")
            base=comp
        print("K",size,"steps",len(trail)-1,"fixed skeleton regime",stable)


if __name__=="__main__":
    sample()
    physical()
