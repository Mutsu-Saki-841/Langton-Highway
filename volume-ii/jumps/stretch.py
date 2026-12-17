"""Canonical representatives and exact lifting for any finite fault budget.

A parameter adds FOUR to one large gap in x+y or x-y. None of the
coefficient computations replays a longer trajectory.
"""
from bisect import bisect_right
from dataclasses import dataclass
from engine import Orbit,Fault,cart,need,wheel,M

@dataclass(frozen=True)
class Gap:
    axis:int
    lo:int                 # representative endpoint, below this gap
    hi:int                 # representative endpoint, above this gap
    extra:int              # actual gap = hi-lo + 4*extra

class Axis:
    def __init__(self,a,pts,C):
        raw=sorted(set([0]+[p[a] for p in pts]))
        self.snap={raw[0]:raw[0]}
        v=raw[0];gaps=[]
        for x,y in zip(raw,raw[1:]):
            h=y-x
            if h>=C:
                r=C+h%4
                gaps.append((a,v,v+r,(h-r)//4))
                h=r
            v+=h;self.snap[y]=v
        z=self.snap[0]
        self.snap={x:t-z for x,t in self.snap.items()}
        self.gaps=[Gap(a,l-z,h-z,e) for a,l,h,e in gaps]
        self.mid=[(g.lo+g.hi)//2 for g in self.gaps]
        self.zero=self.group(0)
        self.bounds=sorted(self.snap.values())
    def group(self,v):return bisect_right(self.mid,v)
    def nearest(self,x):
        i=bisect_right(self.bounds,x)
        return min(abs(x-a) for a in self.bounds[max(i-1,0):i+1])

class Plan:
    def __init__(self,seeds,budget):
        seeds=list(seeds)
        need(type(budget)==int and budget>=0)
        need(all(len(q)==2 and all(type(x)==int for x in q) for q in seeds))
        pts=sorted((x+y,x-y) for x,y in seeds)
        need(len(set(pts))==len(pts))
        self.C=65536*(budget+2);self.budget=budget
        self.ax=[Axis(a,pts,self.C) for a in (0,1)]
        self.gaps=tuple(g for a in self.ax for g in a.gaps)
        self.extra=tuple(g.extra for g in self.gaps)
        self.seed=tuple(cart(self.ax[0].snap[x],self.ax[1].snap[y]) for x,y in pts)
        self.initial=tuple(cart(x,y) for x,y in pts)
        need(self.expand(self.extra)==self.initial)
        need(max((max(abs(x),abs(y)) for x,y in self.seed),default=0)<=len(pts)*(self.C+3))
    def moves(self,extra):
        extra=tuple(extra)
        need(len(extra)==len(self.gaps) and all(type(k)==int and k>=0 for k in extra))
        it=iter(extra);out=[]
        for a in self.ax:
            v=[0]
            for _ in a.gaps:v.append(v[-1]+4*next(it))
            out.append(tuple(x-v[a.zero] for x in v))
        return out
    def expand(self,extra):
        v=self.moves(extra)
        return tuple(cart(*(z+v[j][self.ax[j].group(z)] for j,z in enumerate((x+y,x-y))))
                     for x,y in self.seed)

class Lifted:
    """Read-only trajectory facade. Only digit/cycle chunks, no updated board."""
    E=Orbit.E
    count=Orbit.count
    visit=Orbit.visit
    def __init__(self,template,extra):
        extra=tuple(extra)
        moves=template.plan.moves(extra)
        self.chunks=[];self.starts=[];offsets=[]
        self.tail=template.base.tail
        delay=0
        for start,q,lab,span in zip(template.base.starts,template.base.chunks,
                                     template.labels,template.spans,strict=True):
            p=(q[1][0]+moves[0][lab[0]],q[1][1]+moves[1][lab[1]])
            self.starts.append(start+delay);offsets.append(delay)
            if span is not None:
                a,l,h=span
                diff=moves[a][h]-moves[a][l]
                need(diff>=0 and diff%4==0)
                inc=M*(diff//4)
                self.chunks.append((q[0],p,*q[2:-1],q[-1]+inc))
                delay+=inc
            else:self.chunks.append((q[0],p,*q[2:]))
        self.bad=[]
        for b,i,lab in template.faults:
            x,y=cart(b.x+b.y+moves[0][lab[0]],b.x-b.y+moves[1][lab[1]])
            self.bad.append(Fault(b.end+offsets[i],x,y,b.heading,b.word))
        self.t=template.base.t+delay
        self.jumped=template.base.jumped+delay
        self.shortcuts=template.base.shortcuts

class Template:
    def __init__(self,seeds,budget,gate=20):
        self.plan=plan=Plan(seeds,budget)
        self.base=b=Orbit(plan.seed,budget).run(gate)
        self.labels=[];self.spans=[];self.faults=[]
        def label(p):
            need(all(a.nearest(z)<=4096*(budget+3)+500 for a,z in zip(plan.ax,p)))
            return tuple(a.group(z) for a,z in zip(plan.ax,p))
        for q in b.chunks:
            lab=label(q[1])
            self.labels.append(lab)
            flight=None
            if q[0]=='cycle' and q[-1] is not None:
                z=wheel(q[3],q[2])
                end=label(z.after(q[1],q[-1])[0])
                a=z.a
                need(lab[1-a]==end[1-a])
                l,h=(lab[a],end[a]) if z.sign>0 else (end[a],lab[a])
                need(l<=h)
                flight=(a,l,h)
            self.spans.append(flight)
        i=0
        for f in b.bad:
            while i+1<len(b.starts) and b.starts[i+1]<=f.end:i+=1
            need(b.chunks[i][0]=='digits')
            g=label((f.x+f.y,f.x-f.y))
            need(g==self.labels[i])
            self.faults.append((f,i,g))
    def delays(self,until=None):
        """Return coefficients of all extra parameters, in blocks of 104.

        With no argument the observable is E when settled, otherwise the
        certified prefix length. Or specify a zero-based bad-window index.
        """
        if until is None:limit=len(self.spans)
        else:
            need(0<=until<len(self.faults))
            limit=self.faults[until][1]
        inc=[[0]*(len(a.gaps)+1) for a in self.plan.ax]
        for f in self.spans[:limit]:
            if f:
                a,l,h=f;inc[a][l]+=1;inc[a][h]-=1
        out=[]
        for v in inc:
            k=0
            for d in v[:-1]:k+=d;out.append(k)
            need(k+v[-1]==0)
        return tuple(out)
    def lift(self,extra=None):return Lifted(self,self.plan.extra if extra is None else extra)

def main():
    import sys,argparse,json
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('initial',help='JSON [[x1,y1],...]')
    p.add_argument('--bad',type=int,default=100000)
    p.add_argument('--gate',type=int,choices=[20,104],default=20)
    p.add_argument('--extra',type=int,nargs='+',help='replace all large-gap stretch parameters')
    p.add_argument('--at',type=int,nargs='+',default=[])
    a=p.parse_args()
    t=Template(json.loads(a.initial),a.bad,a.gate)
    v=t.plan.extra if a.extra is None else a.extra
    z=t.lift(v)
    out=dict(representative=t.plan.seed,cut=t.plan.C,gaps=[vars(g) for g in t.plan.gaps],
             initial=t.plan.expand(v),extra=v,settled=z.tail is not None,base_entry=t.base.E,
             base_length=t.base.t,delay_in_periods=t.delays(),entry=z.E,
             check=z.t,faults=len(z.bad),visits={j:z.visit(j) for j in a.at})
    if z.E is not None:out['counts']={r:z.count(r) for r in (5,9,14,21,104)}
    print(json.dumps(out))
if __name__=='__main__':main()
