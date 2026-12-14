"""Generate the finite graphs and the geometric checks for the one-counter proof.

Python standard library only. No precomputed graph is read. Coordinates:
start at (0,0) facing north. Time, vertex and phase indices start at zero.
"""
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'local'))
from memory import U, T, W, A, B, walk, legal, bbox, replay, DIRECTIONS, require
from bounded import physical_words, factors, components, digraph
from spiral import first_conflict, run

def step(word,n):
    return (word*((n+len(word)-1)//len(word)))[-n:]


def rotor(v,u):
    [z]=[w for w in factors(u,len(u)) if step(w,len(v))==v]
    return z


def advance(v,w,out):
    for c in w:
        t=v[1:]+c
        require(t in out[v])
        v=t
    return v


def offset(a,w):
    x,y,h=walk(a)
    u,v,d=walk(w,(x,y,h))
    require(h==d)
    return u-x,v-y


def recent(v):
    return [(x,y,b) for i,x,y,b in run(v)]


def inverse(x,y,h):
    for j in range(h):
        x,y=-y,x
    return x,y


def normal_form(prefix,x,y):
    a,b,h=walk(prefix)
    return inverse(x-a,y-b,h)


def check_connector(z,m):
    """Replay the first six equal-arm folds and locate a fixed conflict."""
    v=z+m
    for p in range(1,7):
        f=v+A*p+B+A*p
        require(first_conflict(f) is not None)
    l,t,x,y,c=first_conflict(f)
    a,b=normal_form(v,x,y)
    item=l-len(v),len(f)-t,a,b,int(c)
    require(item in ((-54,92,3,-1,0),(-14,76,1,1,0),(-94,76,1,1,0)))
    trail=recent(v)
    require(l==max(j for j,row in enumerate(trail) if row[:2]==(x,y)))
    require(len(f)-t<=112 and a>0 and 11-4*5+5<b and 12-4*6<b)
    return item


def fold_rows():
    require(walk(A)==(0,-4,0) and bbox(A)==(-3,0,-5,0))
    require(walk(B)==(1,11,2) and bbox(B)==(-2,4,-2,12))
    def row(v,x,y):
        return [(t,b) for t,a,c,b in run(v) if (a,c)==(x,y)]
    for v,x,y,pair in (
        (A,-2,0,[(4,'0')]),(A,-2,-4,[(20,'0'),(24,'1')]),
        (B,3,11,[(94,'0'),(98,'1')]),(B,0,2,[(32,'0')]),
        (B,1,9,[(82,'0'),(90,'1')]),(A,0,-2,[(8,'0'),(16,'1')])):
        require(row(v,x,y)==pair)
    for p in range(8):
        for r in range(8):
            v=A*p+B+A*(p+r)+B+A*r
            u=first_conflict(v)
            require(u==((4,len(v)-8,-2,0,'0') if p else (32,len(v)-20,0,2,'0')))
    print('Two-fold obstruction rows and 64 replays OK')


def cycle_map(out,H):
    moves={v:[u for u in out[v] if u in H] for v in H}
    first=min(v for v in H if len(moves[v])>1)
    todo=[(first,0)]
    phase={}
    while todo:
        v,i=todo.pop()
        if v in phase:
            require(phase[v]==i)
            continue
        phase[v]=i
        for t in moves[v]:
            if t[-1]==B[i]:
                j=(i+1)%102
            else:
                require(i==0 and t[-1]=='1')
                j=75
            todo.append((t,j))
    require(set(phase)==H and len(set(phase.values()))==102)
    require(A=='1'+B[75:] and len(A)==28 and len(B)==102)
    require(phase[step(A,149)]==0)
    return phase


class Graph:
    def __init__(self,k=10):
        self.k=k
        edges=set(physical_words(k,150))
        self.edges=edges
        out,rev=digraph(edges)
        self.out,self.rev=out,rev
        require(all(v not in out[v] for v in out))
        self.cc=cc=[c for c in components(out,rev) if len(c)>1]
        self.src={v:i for i,c in enumerate(cc) for v in c}
        require(list(map(len,cc))==[24,104,366])
        self.T,self.W,self.H=cc
        for comp,word in [(cc[0],T),(cc[1],W)]:
            require(comp==factors(word,149))
            for v in comp:
                require([t for t in out[v] if t in comp]==[v[1:]+rotor(v,word)[0]])
        self.phase=cycle_map(out,self.H)
        self.links=sorted(self.bridges())
        print(k,'vertices',len(out),'edges',len(edges),'components',list(map(len,cc)),
              'connectors',dict(sorted(Counter((i,j) for i,j,*_ in self.links).items())))

    def tails(self,z):
        if z in self.src:
            yield z,z[-1]
            return
        for y in self.out[z]:
            for t,w in self.tails(y):
                yield t,z[-1]+w

    def bridges(self):
        for z in self.src:
            for y in self.out[z]:
                if self.src.get(y)==self.src[z]:
                    continue
                for t,w in self.tails(y):
                    yield self.src[z],self.src[t],z,t,w

    def to_zero(self,t):
        return B[self.phase[t]:] if self.phase[t] else ''

    def arc(self,z,t):
        require(self.src[z]==self.src[t] and self.src[z]<2)
        a=''
        while z!=t:
            [z]=[v for v in self.out[z] if self.src.get(v)==self.src[z]]
            a+=z[-1]
            require(len(a)<104)
        return a

    def split(self,t,w):
        m=w+self.to_zero(t)
        e=int(m.endswith(B))
        if e:
            m=m[:-102]
        r=0
        while m.endswith(A):
            m=m[:-28]
            r+=1
        require(r>=1)
        require(w+self.to_zero(t)==m+A*r+B*e)
        return m,r,e

    def checks(self):
        rows=Counter()
        tw=[]
        wh=[]
        for i,j,z,t,w in self.links:
            require(advance(z,w,self.out)==t and i<j)
            f=rotor(z,(T,W)[i])
            a=walk(f)[:2]
            if j==1:
                d=offset(w,rotor(t,W))
                require(a in ((0,2),(2,0)) and d==(2,2))
                tw.append((z,t,w))
                continue
            m,r,e=self.split(t,w)
            h=offset(m,A)
            witness=check_connector(z,m)
            rows[i,a,m,h,witness]+=1
            require(a in ((0,2),(2,0),(2,2)) and h in ((0,4),(-4,0)))
            if h[0]:
                require(a==(0,2))
            if i==1:
                require(a==(2,2) and h==(0,4))
                wh.append((z,t,w,m,e))
        for z,t,w in tw:
            for y,_,_,m,_ in wh:
                require(offset(w+self.arc(t,y)+m,A)==(0,4))
        for key,num in sorted(rows.items()):
            print(' ',num,key)
        if self.k==10:
            require(len(tw)==2 and len(wh)==4 and len(self.links)==18)
            require(sorted(rows.values())==[4,4,4,4])
        require(len(tw)==2 and sum(e==0 for z,t,w,m,e in wh)==1)
        return tw,[(z,t,w,m) for z,t,w,m,e in wh if not e][0]


def main():
    require(__debug__)
    fold_rows()
    g=Graph(10)
    g.checks()
    g11=set(physical_words(11,150))
    require(g11==g.edges)
    print(11,'all edges identical to k=10')
    f=Graph(12)
    f.checks()
    require(f.edges<g.edges)
    print('PASS')


if __name__=='__main__':
    main()
