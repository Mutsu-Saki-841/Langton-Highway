"""Direct sparse simulation versus gap lifting, including joint crossings."""
import random
from stretch import Plan,Template,need,Orbit,M

rng=random.Random(10421)
def point(k):return (-78-2*k,-50-2*k)
def sample(seed,budget,gate,rep=2):
    t=Template(seed,budget,gate);p=t.plan
    need(Plan(p.seed,budget).seed==p.seed)
    need(not any(Plan(p.seed,budget).extra))
    need(t.lift((0,)*len(p.gaps)).bad==t.base.bad)
    sig=t.delays()
    queries=0
    for d in range(rep):
        v=p.extra if d==0 else tuple(rng.randrange(2**73) for _ in p.extra)
        moved=p.expand(v)
        q=Plan(moved,budget)
        need(p.seed==q.seed and v==q.extra)
        y=t.lift(v)
        z=Orbit(iter(moved),budget).run(gate)
        need((y.t,y.tail,y.E,y.jumped)==(z.t,z.tail,z.E,z.jumped))
        need(y.chunks==z.chunks and y.starts==z.starts and y.bad==z.bad)
        dot=lambda a:M*sum(x*y for x,y in zip(a,v,strict=True))
        need(y.t==t.base.t+dot(sig))
        if y.E is not None:
            need(y.E==t.base.E+dot(sig))
            for r in (1,5,9,13,21,45,104,p.C,10**110):
                need(y.count(r)==z.count(r))
                if r<=p.C:need(y.count(r)==t.base.count(r))
        J={0,y.t-1,*y.starts[::7]}
        for f in [0,len(y.bad)//2,len(y.bad)-1]:
            if not 0<=f<len(y.bad):continue
            need(y.bad[f].end==t.base.bad[f].end+dot(t.delays(f)))
            J.add(y.bad[f].end)
        if z.E is not None:J.add(z.E+10**200)
        for j in J:
            if j>=0:need(y.visit(j)==z.visit(j))
        queries+=len(J)
    print('m',len(seed),'gate',gate,'budget',budget,'gaps',len(p.gaps),'delays',sig,
          'defects',len(t.base.bad),'visits',queries,'settled',t.base.tail is not None,flush=True)
    return t
def main():
    n=10**50+3
    for k in [0,1,37,2048]:
        seed=[(rng.randrange(-n,n),rng.randrange(-n,n)) for _ in range(8)]
        sample(seed,k,20)
    for gate in (20,104):
        t=sample([(-143-2*n,-115-2*n)],25000,gate)
        need(t.delays()==(1,) and t.lift().E==28938+104*n)
    t=sample([(-77-2*n,-55-2*n),(-56-2*n,-69-2*n)],65000,20)
    need(t.delays()==(5,) and t.lift().E==74145+520*n)
    # The second seed is chosen strictly inside the clean continuation
    # of an already settled one-seed orbit. It forces a new fault.
    x=Orbit([point(n)],20000).run(20)
    need(x.E==16757+104*n)
    seed=[point(n),x.visit(x.E+M*(10**68+1)+15)[:2]]
    t=sample(seed,13000,20)
    need(len(t.plan.gaps)>=2 and min(t.delays())>0)
    t=sample(seed,60000,20)
    need(len(t.plan.gaps)>=2 and min(t.delays())>0)
    # Check ties in coordinate orders and gaps straddling the cutoff.
    for B in (0,2,17):
        cut=65536*(B+2)
        for d in (-3,-2,-1,0,1,2,3,4,5):
            u=cut+d
            p=Plan([(u,0),(0,u),(0,-u),(u+4,4)],B)
            need(p.seed==Plan(p.seed,B).seed and p.initial==p.expand(p.extra))
    print('all tests passed')
if __name__=='__main__':main()
