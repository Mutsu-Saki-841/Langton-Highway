"""Read up to a bad-window budget, skipping arbitrarily long highways.

Fixed simulation conventions: clockwise from north, white=0, black=1.
The engine changes geometry only. It never assumes convergence.
"""
from functools import lru_cache
from board import Board,need
from dataclasses import dataclass
from bisect import bisect_right

W='10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110'
M=104
MASK=(1<<M)-1
W2=W+W
CLOCK={(int(W2[i:i+M],2)):i for i in range(M)}
GOOD=[set()]+[{int(W2[i:i+r],2) for i in range(M)} for r in range(1,22)]
MOVES=((1,-1),(1,1),(-1,1),(-1,-1))
need(len(W)==M and len(GOOD[20])==len(CLOCK)==M,'phase uniqueness')
def cart(u,v):
    need((u-v)%2==0,'board parity')
    return ((u+v)//2,(u-v)//2)
def pair(a,u,v):return (u,v) if a==0 else (v,u)

@dataclass(frozen=True)
class Track:
    fixed:int
    residue:int
    events:tuple  # (base height in units of 4, time offset, colour)
    lo:int
    hi:int        # full track from here on
    first:int     # earliest time offset
    last:int
    def point(self,k):
        return self.residue+4*k

class Wheel:
    """A 104-step pattern at a chosen phase and heading."""
    def __init__(self,i,h):
        u=v=0;positions=[];direction=h
        for c in W2[i:i+M]:
            positions.append((u,v,direction,int(c)))
            direction=(direction+1+2*int(c))%4
            x,y=MOVES[direction]
            u+=x;v+=y
        need(h==direction and sorted([abs(u),abs(v)])==[0,4],'period displacement')
        a=int(u==0);sign=(u+v)//4
        self.base=positions;self.dx=u;self.dy=v;self.a=a;self.sign=sign;self.i=i
        groups={}
        for j,p in enumerate(positions):
            k,b=divmod(sign*p[a],4)
            groups.setdefault((p[1-a],b),[]).append((k,j-M*k,p[3]))
        self.tracks=[]
        for (f,b),L in groups.items():
            L.sort(key=lambda x:x[1])
            lo=min(k for k,_,c in L);hi=max(k for k,_,c in L)
            need(all(c==j%2 for j,(k,t,c) in enumerate(L)),'nonalternating',i,h,f,b)
            need(hi-lo<=3 and all(x[0]>=y[0] for x,y in zip(L,L[1:])))
            self.tracks.append(Track(f,b,tuple(L),lo,hi,L[0][1],L[-1][1]))
        need(len(self.tracks)==22)
    def after(self,p,j):
        n,l=divmod(j,M);u,v,h,c=self.base[l]
        return (p[0]+n*self.dx+u,p[1]+n*self.dy+v),h,c
    def first(self,board,p):
        best=None;a=self.a;s=self.sign
        for t in self.tracks:
            f=p[1-a]+t.fixed
            for k in range(t.lo,t.hi):
                r,c=next((r,c) for q,r,c in t.events if q<=k)
                stamp=k*M+r
                z=pair(a,p[a]+s*t.point(k),f)
                if (best is None or stamp<best) and board.read(z)!=c:best=stamp
            z=board.first(a,f,p[a]+s*t.point(t.hi),s)
            if z is not None:
                k,b=divmod(s*(z-p[a])-t.residue,4)
                need(b==0 and k>=t.hi)
                stamp=k*M+t.first
                if best is None or stamp<best:best=stamp
        need(best is None or best>=0)
        return best
    def write(self,board,p,length):
        # Execute offsets 0..length-1, i.e. strict prefix before the fault.
        if not length:return
        a=self.a;s=self.sign
        for t in self.tracks:
            f=p[1-a]+t.fixed
            last=(length-1-t.last)//M
            hit=(length-1-t.first)//M
            if last>=t.hi and len(t.events)%2:
                l=p[a]+s*t.point(t.hi);r=p[a]+s*t.point(last)
                board.change(a,f,min(l,r),max(l,r),True)
            # Warm-up near the initial point and the unfinished end of
            # the stripe have O(1) cells and need explicit parity checks.
            for vals in (range(t.lo,t.hi),range(max(last+1,t.hi),hit+1)):
                for k in vals:
                    if sum(q<=k and k*M+r<length for q,r,c in t.events)%2:
                        board.read(pair(a,p[a]+s*t.point(k),f),True)
wheel=lru_cache(M*4)(Wheel)

@dataclass(frozen=True)
class Fault:
    end:int
    x:int
    y:int
    heading:int
    word:int

class Orbit:
    """Prefix and possibly an infinite extension. Times are pre-read."""
    def __init__(self,seeds,budget=100000):
        seeds=list(seeds)
        need(type(budget)==int and budget>=0,'budget')
        need(all(len(z)==2 and all(type(v)==int for v in z) for z in seeds),'integer pairs')
        pts=sorted((x+y,x-y) for x,y in seeds)
        need(all(z!=w for z,w in zip(pts,pts[1:])),'distinct seeds')
        self.board=Board(pts,budget)
        self.budget=budget
        self.p=(0,0);self.h=0;self.t=0;self.tail=None
        self.history=self.shortcuts=self.jumped=0
        self.bad=[];self.chunks=[];self.starts=[]
        self.pending=''
    def flush(self):
        if self.pending:
            self.chunks.append(('digits',self.pre,self.preh,self.pending))
            self.starts.append(self.t-len(self.pending))
            self.pending=''
    def accept(self,c):
        if not self.pending:self.pre=self.p;self.preh=self.h
        self.pending+=str(c)
        self.history=((self.history<<1)|c)&MASK
        word=self.history&((1<<21)-1)
        bad=self.t>=20 and word not in GOOD[21]
        if bad:self.bad.append(Fault(self.t,*cart(*self.p),self.h,word))
        self.h=(self.h+1+2*c)%4
        dx,dy=MOVES[self.h]
        self.p=(self.p[0]+dx,self.p[1]+dy)
        self.t+=1
        if len(self.pending)==M:self.flush()
        return bad
    def run(self,gate=104):
        need(gate in (20,104))
        if self.tail is not None:return self
        index=CLOCK if gate==104 else {int(W2[i:i+20],2):(i+20)%M for i in range(M)}
        while len(self.bad)<=self.budget:
            self.board.ensure(len(self.bad)+1)
            phase=index.get(self.history&((1<<gate)-1)) if self.t>=gate else None
            if phase is None:
                self.accept(self.board.read(self.p,True))
                continue
            q=wheel(phase,self.h)
            h=q.first(self.board,self.p)
            self.flush()
            self.chunks.append(('cycle',self.p,self.h,phase,h))
            self.starts.append(self.t)
            if h is None:
                self.tail=phase
                return self
            if not h:
                # No zero-length chunks in the saved temporal order.
                self.chunks.pop();self.starts.pop()
            else:
                q.write(self.board,self.p,h)
                self.shortcuts+=1;self.jumped+=h
                self.p,self.h,_=q.after(self.p,h)
                l=(h+phase)%M
                self.history=int(W2[l:l+M],2) if self.t+h>=M and (gate==M or h>=M) else (
                    (self.history<<h)|int(W2[phase:phase+h],2))&MASK
                self.t+=h
            c=self.board.read(self.p,True)
            need(c!=int(W[(phase+h)%M]) and self.accept(c),'bad prediction',self.t)
        self.flush()
        return self
    @property
    def E(self):
        if self.tail is None:return None
        return self.bad[-1].end-19 if self.bad else 0
    def count(self,r):
        need(type(r)==int and r>=1)
        if self.tail is None:raise ValueError('only a prefix certified')
        if r<21:return sum((e.word>>(21-r)) not in GOOD[r] for e in self.bad)
        z=0;prev=-1
        for e in self.bad:
            end=e.end-20
            z+=min(end-prev,r-20)
            prev=end
        return z
    def visit(self,j):
        if j<0 or (j>=self.t and self.tail is None):raise IndexError(j)
        l=bisect_right(self.starts,j)-1
        q=self.chunks[l];kind,p,h=q[:3]
        k=j-self.starts[l]
        if kind=='cycle':
            z,h,c=wheel(q[3],h).after(p,k)
            return (*cart(*z),h,c)
        u,v=p
        for c in q[3][:k]:
            h=(h+1+2*int(c))%4
            a,b=MOVES[h];u+=a;v+=b
        return (*cart(u,v),h,int(q[3][k]))
