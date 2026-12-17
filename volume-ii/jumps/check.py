"""Independent Cartesian replays and data-structure checks for the jump engine."""
from engine import Orbit,wheel,W,M
from board import Board,each,need
import random,math,sys
from itertools import product

def size(x,low=None,high=None):
    if x is None:return 0
    need((low is None or low<x.k) and (high is None or x.k<high))
    a=size(x.lo,low,x.k);b=size(x.hi,x.k,high)
    need(abs(a-b)<=1 and x.level==1+max(a,b))
    return x.level
def material(B):
    out=set()
    count=0
    for a in [0,1]:
        for (f,m,x),_ in each(B.pts[a]):
            need(x%4==m)
            if a:need((f,x) in out)
            else:out.add((x,f))
    for a in [0,1]:
        for (f,m,x),y in each(B.runs[a]):
            count+=1
            need(x%4==m==y%4 and y>x)
            for i in range(x,y+1,4):
                p=(i,f) if a==0 else (f,i)
                need(p not in out)
                out.add(p)
        for T in (B.pts,B.runs,B.cross):size(T[a])
    need(B.blacks==len(out) and count==B.long)
    return out

def stripes():
    S=set();B=Board([],2)
    R=random.Random(562112)
    # Coordinates are projected, so odd parity combinations also check
    # that no implicit movement across residue classes takes place.
    n=0;q=0
    for j in range(1200):
        B.ensure(j+1)
        a=R.randrange(2);f=R.randrange(-40,40);x=R.randrange(-80,80)
        if j%4 in (0,1):
            y=x+4*R.randint(1,25)
            Z={(u,f) if not a else (f,u) for u in range(x,y+1,4)}
            if not (S&Z):
                B.change(a,f,x,y,True);S.update(Z);n+=1
        else:
            z=R.choice(sorted(S)) if S and j%4==2 else (f,x)
            need(B.read(z,True)==(z in S))
            S.symmetric_difference_update([z])
        for _ in range(3):
            pt=R.choice(sorted(S)) if S and R.randrange(2) else (f,x)
            r=pt[1-a];l=pt[a]+4*R.randrange(-21,22)
            for s in (-1,1):
                near=min([s*(z[a]-l) for z in S if z[1-a]==r and (z[a]-l)%4==0 and
                          s*(z[a]-l)>=0],default=None)
                t=B.first(a,r,l,s)
                need(t==(l+s*near if near is not None else None),j,near,t)
                q+=1
        if j%97==0:need(material(B)==S)
    need(material(B)==S)
    print('line insertions',n,'signed ray tests',q,flush=True)

def literal(seed,N):
    # Coordinates and orientation computed by complex multiplication.
    S={complex(x,y) for x,y in seed};z=0j;h=1j
    dirs={1j:0,1:1,-1j:2,-1:3}
    pos=[]
    for i in range(N):
        b=z in S
        pos.append((int(z.real),int(z.imag),dirs[h],int(b)))
        if b:S.remove(z)
        else:S.add(z)
        h*=1j if b else -1j
        z+=h
    return pos,{(int(a.real+a.imag),int(a.real-a.imag)) for a in S}

def incidences():
    # Every possible rotation and heading. The black site introduced in
    # the future is chosen independently on one full track.
    tot=0;R=random.Random(20261216)
    for i,h in product(range(M),range(4)):
        A=wheel(i,h)
        d={};x=y=0;face=h
        for j in range(104*9):
            b=int(W[(i+j)%104])
            d.setdefault((x+y,x-y),(j,b))
            face=(face+(-1 if b else 1))%4
            x+=[0,1,0,-1][face];y+=[1,0,-1,0][face]
        seeds=[p for p,(t,c) in d.items() if c]
        B=Board(seeds,100)
        need(A.first(B,(0,0)) is None,i,h)
        for tail in [False,True]:
            P=R.choice([p for p,(t,b) in d.items() if (t>330)==tail])
            B.read(P,True)
            t=A.first(B,(0,0))
            need(t==d[P][0],i,h,P,t,d[P])
            B.read(P,True);tot+=1
        # Replay a finite stripe, checking the resulting full state.
        length=R.randrange(160,796)
        A.write(B,(0,0),length)
        F=set(seeds)
        for j in range(length):
            p,hh,c=A.after((0,0),j)
            need(c==(p in F))
            F.symmetric_difference_update([p])
        need(F==material(B))
    print('phase-heading replays',M*4,'first mismatches',tot,flush=True)

def experiment(seeds,budget,gate,all_steps=False):
    A=Orbit(seeds,budget).run(gate)
    end=A.t
    tr,F=literal(seeds,end)
    need(material(A.board)==F,'final board',seeds)
    if A.tail is not None:
        tr=literal(seeds,end+720)[0]
        need(all(x[3]==int(W[(t-end+A.tail)%104]) for t,x in enumerate(tr[end:],end)))
    stream=''.join(str(x[3]) for x in tr)
    ref=stream[-104:] if A.tail is not None else W
    need(ref in W*2)
    def bad(r):
        S={ref[j:]+ref[:j] for j in range(104)}
        good={(z*((r+103)//104))[:r] for z in S}
        return [i for i in range(len(stream)-r+1) if stream[i:i+r] not in good]
    errs=bad(21)
    need([p+20 for p in errs]==[e.end for e in A.bad])
    need(all((q.x,q.y,q.heading)==tr[q.end][:3] and
             q.word==int(stream[q.end-20:q.end+1],2) for q in A.bad))
    if A.tail is not None:
        need(A.E==(1+errs[-1] if errs else 0))
        for r in [1,2,5,8,9,14,19,20,21,22,29,104,213]:
            need(A.count(r)==len(bad(r)),'count',r)
    else:need(len(A.bad)==budget+1)
    n=len(tr)
    tests=range(n) if all_steps else sorted({0,n-1,*A.starts[::5],*range(0,n,157)})
    for j in tests:need(A.visit(j)==tr[j],'step',j,A.visit(j),tr[j])
    return A,n,len(tests)

def main():
    # Verify the orientation and phase of W independently.
    t,_=literal([],9977+104)
    need(''.join(str(x[3]) for x in t[9977:])==W)
    one=Orbit(iter([(0,0)]),0).run()
    need(one.visit(0)==(0,0,0,1),'single-use iterator')
    stripes();incidences()
    tests=[([],11000,104,True),([],11000,20,True),([(0,0)],0,20,True),
           ([(-143,-115)],25000,104,False),([(-483,-455)],25000,20,False),
           ([(-1243,-1215)],25000,104,False)]
    R=random.Random(71603)
    for i in range(36):
        seeds=R.sample(list(product(range(-5,6),repeat=2)),i%10)
        tests.append((seeds,R.randrange(31,1468),[20,104][i%2],False))
    L=jump=n=pieces=done=0
    for s,b,g,t in tests:
        A,m,q=experiment(s,b,g,t)
        L+=m;jump+=A.jumped;n+=q;pieces+=len(A.chunks);done+=A.tail is not None
    print('trajectories',len(tests),'settled',done,'literal steps',L,
          'indexed visits',n,'chunks',pieces,'skipped',jump,flush=True)
    large=10**100+1
    S=[(-143-2*large,-115-2*large)]
    for gate in (20,104):
        A=Orbit(S,30000).run(gate)
        need(A.E==28938+104*large)
        need([A.count(k) for k in (5,9,14,21,104,10**103)]==[485,8669,15427,19212,22564,A.E])
        need(A.t-A.jumped<30000)
        print('large gate',gate,'N21',len(A.bad),'direct',A.t-A.jumped,'skipped',A.jumped,'E',A.E)
    print('all checks passed')

if __name__=='__main__':main()
