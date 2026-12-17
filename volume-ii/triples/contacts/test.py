"""Finite tests for the chart counts. Directly enumerate small first contacts."""
import math,itertools,random
from collections import Counter
from pathlib import Path
from counts import add_cone,second,triple,prefix,need,D,at,Fraction

def poly():
    masks3=[(1,2,4),(1,2,6),(1,2,7),(1,3,4),(1,3,5),(1,3,6),(1,3,7),
            (1,4,6),(1,5,7),(2,3,4),(2,3,6),(2,5,6),(4,5,7),(4,6,7),(5,6,7)]
    rng=random.Random(4411)
    n=0
    for d in range(4):
        for M in (masks3 if d==3 else itertools.combinations_with_replacement(range(1<<d),3)):
            if M[0]|M[1]|M[2]!=(1<<d)-1:continue
            V=[tuple(sum(z[j] for j in range(d) if mask>>j&1) for mask in M)
               for z in itertools.product(range(11),repeat=d)]
            for _ in range(16):
                r=[rng.randint(0,15) for i in M]
                X=(max(r),) if not d else ((max(r),max(x for mask,x in zip(M,r) if mask))
                   if d==1 else tuple(itertools.chain.from_iterable(zip(M,r))))
                Z=Counter(max(r[0]+2*a,r[1]+2*b,r[2]+2*c) for a,b,c in V)
                for e in (0,1):
                    A=Counter()
                    add_cone(A,d,X,e,1)
                    for u,p in enumerate(prefix(A,10)):
                        R=2*u+e
                        ans=sum(c for v,c in Z.items() if v<=R)
                        need(ans==p,d,M,r,R,ans,p)
                        n+=1
    print(n,'box checks on random offsets in all mask patterns')

def fast_tables(root):
    H=[list(map(int,s.split())) for s in (root/'finite.txt').read_text('ascii').splitlines()[1:]]
    P={}
    for s in (root/'tail.txt').read_text('ascii').splitlines()[1:]:
        m,e,t,*a=s.split()
        P[int(m),int(e)]=(int(t),[Fraction(c) for c in a])
    for j,h in enumerate(H):
        r,*q=h
        need(j==r)
        for m,val in enumerate(q,1):
            t,B=P[m,r%2]
            if r>=t:need(at(B,r)==val)
            if r==t-2:need(at(B,r)!=val)
    return H

def small(root):
    # All active sets in the box arise by switching a cell at its first
    # read after the latest known contact. The cutoff is certified for
    # each 0-,1-,2-cell orbit by five identical clean periods.
    H=fast_tables(root)
    moves=[(0,1),(1,0),(0,-1),(-1,0)]
    def extra(seed,R):
        x=y=h=0
        board=set(seed);seen=set();free=set()
        ink=[];dirs=[];track=[]
        for i in range(200000):
            if i%104==0 and i>=520 and seed<=seen and max(abs(x),abs(y))>R+20:
                if ink[-520:-104]==ink[-416:] and h==dirs[-104]:
                    a,b=track[-104];dx,dy=x-a,y-b
                    if abs(dx)==abs(dy)==2:
                        def z(t):return t[0]*dx+t[1]*dy
                        b0=min(z(t) for t in track[-104:])
                        if (b0>max(z(t) for t in list(seed)+track[:-520]+[(R*(dx//2),R*(dy//2))])
                           and max(z(t) for t in track[-104:])-b0<4*(dx*dx+dy*dy)):
                            return free
            cell=x,y
            if cell not in seen:
                if seed<=seen and max(abs(x),abs(y))<=R:free.add(cell)
                seen.add(cell)
            track.append(cell)
            black=cell in board
            ink.append(black);dirs.append(h)
            if black:board.remove(cell)
            else:board.add(cell)
            h=(h+1+2*black)%4
            dx,dy=moves[h]
            x+=dx;y+=dy
        raise ValueError(('no clean tail',seed))
    for r in range(4):
        S=[frozenset()]
        out=[]
        for m in range(1,4):
            S=[v|{q} for v in S for q in extra(v,r)]
            need(len(S)==len(set(S)))
            out.append(len(S))
        print('direct',r,out)
        need(H[r][1:]==out)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--small',action='store_true')
    p.add_argument('--root',type=Path,default=D)
    a=p.parse_args()
    poly()
    if a.small:small(a.root)
