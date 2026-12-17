"""Autonomous Langton dot-product counter. No direction tape.
Predict exact defects and the vertical coordinate before running the ant.
Use --bits 1010 0110 [--csv PATH] to export an actual finite initial board.
"""
from itertools import product
from math import comb
from pathlib import Path
from boards import B0,B1,DUMMY,H,Z,J,loc,seeds,play
import check as c
import argparse

X,Y=Z
K='111100001001000010000111101001010000100001111010010101010000111101000010'
def source(bit):
    return B0 if bit=='0' else B1|{DUMMY}

def shape(s,guards=None):
    g=10*s//23+1 if guards is None else guards
    n=2*s+g+1
    return g,n,92*n+498-46*g

def inputs(a,b,g=None):
    """First component is fixed, next two are local functions of a and b."""
    s=len(a)
    c.need(s==len(b) and s>0 and set(a+b)<=set('01'))
    g,n,T=shape(s,g)
    fixed={loc(n,z) for z in seeds(J)}
    for i in [*range(g),n-1,*range(g,n-1,2)]:
        fixed.update(loc(i,z,t) for z in B0 for t in (False,True))
    fixed.update(loc(i,H) for i in range(g,n-1))
    sides=[]
    for t,msg in enumerate((a,b)):
        sites={loc(g+2*j+1,z,t) for j,bit in enumerate(msg) for z in source(bit)}
        c.need(len(sites)==7*s)
        sides.append(sites)
    c.need(len(set.union(fixed,*sides))==30*s+14*g+83)
    return fixed,*sides

def out(a):
    return X+Z[int(a)]
def back(a,b):
    return K if a==b=='1' else Z[int(b)]+X
def designed(a,b,g):
    return (X*g+''.join(map(out,a))+X+J+X+
            ''.join(back(i,j) for i,j in zip(a[::-1],b[::-1]))+X*g)

def visits(w,dx=0,dy=0,sign=1):
    pose,v=c.trace(w)
    return {(dx+sign*x,dy+sign*y):''.join(bit for i,bit in u) for (x,y),u in v.items()}

def tile(a,b):
    O=visits(out(a))
    I=visits(back(a,b),-1,11,-1)
    M={loc(j,H) for j in (0,1)}
    for rev,bit in enumerate((a,b)):
        M.update(loc(0,z,rev) for z in B0)
        M.update(loc(1,z,rev) for z in source(bit))
    c.need(len(M)==30)
    c.need(c.trace(out(a))[0]==(2,14,0) and c.trace(back(a,b))[0]==(2,14,0))
    special={(-2,12):'0',(-1,12):'10'} if b=='1' else {}
    for p in O.keys()|I.keys()|M:
        seq=O.get(p,'')+I.get(p,'')
        if p in special:
            c.need(p not in M and p not in O and seq==special[p])
        else:
            bit=int(p in M)
            c.need(all(int(u)==(bit^(j&1)) for j,u in enumerate(seq)),a,b,p,seq)
    c.need(I[-4,-2]=='01' and I[-3,-2]=='0')
    c.need(all(p not in M and p not in O for p in [(-4,-2),(-3,-2)]))
    S=set(O)|set(I)|M
    c.need(c.box(S)[2:]==(-2,13))
    return S,M,set(special)

def check_tiles():
    c.need(len(K)==72 and K[:8]==Y[:8] and K[-8:]==X[-8:])
    c.need(all(q[-8:]==X[-8:] for q in (Y,J)))
    c.need(all(c.legal(p+q,9) for p,q in product(Z,repeat=2)))
    c.need(c.legal(X+J+X,9))
    # Only the interiors of K blocks contribute short bad windows.
    for r,d in zip(range(5,10),(4,10,16,18,22)):
        F=c.factors(r)
        c.need(sum(K[i:i+r] not in F for i in range(73-r))==d)
    T=[tile(a,b) for a,b in product('01',repeat=2)]
    O=visits(X); I=visits(X,-2,4,-1)
    M={loc(0,p,rev) for p in B0 for rev in (0,1)}
    S=set(O)|set(I)|M
    c.need(len(M)==14 and not (set(O)&set(I)) and c.box(S)[2:]==(-2,6))
    c.need(I[-4,-2]=='01' and I[-3,-2]=='0')
    c.need(all(p not in M and p not in O for p in [(-4,-2),(-3,-2)]))
    c.need(not c.failures(X) and seeds(X)==B0)
    G=set(visits(J))
    c.need(c.box(G)[2:]==(-2,32) and len(seeds(J))==69 and not c.failures(J))
    c.need(not S & c.move(S,1) and not S & c.move(G,1))
    for A,D,shared in T:
        for B,E,_ in T+[(S,M,set())]:
            c.need(A & c.move(B,2)==shared)
            c.need(not D & c.move(E,2))
        c.need(not S & c.move(A,1))
    print('All tiles and seams certified: 92/72 return steps; defects 4 10 16 18 22.')

def height(w,j):
    return c.trace(w[:j])[0][1]
def advance(h):
    d,r=divmod(20*h,46)
    return 7*d+height(X,r)

def check_rank():
    increments=[advance(j+1)-advance(j) for j in range(23)]
    c.need(set(increments)=={2,4} and sum(increments)==70 and increments[:2]==[2,4])
    print('Height increments',*increments)
    def co(k):
        return sum((-1)**(k-j)*comb(k,j)*advance(j) for j in range(k+1))
    cc=[co(i) for i in range(56)]
    c.need(cc[2]==2 and cc[23]%23==1 and all(x%23==0 for x in cc[24:]))
    c.need(all(sum(comb(23,i)*cc[m+i] for i in range(1,24))==0 for m in range(1,33)))
    print('Newton c_2, c_23, c_23 mod 23:',cc[2],cc[23],cc[23]%23)
    print('First 12 coefficients:',*cc[:12])

def run(a,b,export=None,verbose=False):
    s=len(a);g,n,T=shape(s)
    sets=inputs(a,b);M=set.union(*sets)
    if export:
        with export.open('x',encoding='ascii') as f:
            print('x,y,part',file=f)
            for label,zs in zip(('fixed','A','B'),sets):
                for x,y in sorted(zs):print(x,y,label,sep=',',file=f)
    h=sum(i==j=='1' for i,j in zip(a,b))
    w,pts,end,state=play(M,T)
    predicted=designed(a,b,g)
    c.need(len(predicted)==T+46*g-20*h and w==predicted[:T],a,b)
    f=[advance(j) for j in range(s+1)]
    decoded=f.index(7*g-3-end[1])
    c.need(h==decoded and end[1]==7*g-3-advance(h))
    vec=[]
    for r in range(5,10):
        F=c.factors(r)
        vec.append(sum(w[j:j+r] not in F for j in range(T-r+1)))
    c.need(vec==[h*d for d in (4,10,16,18,22)])
    if verbose:
        print('bits',s,'guards',g,'initial black',len(M),'steps',T)
        print('observed position',end[:2],'height lookup',*[7*g-3-y for y in f])
        print('decoded',decoded,'defects',*vec)
    return decoded

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bits',nargs=2)
    p.add_argument('--csv',type=Path)
    args=p.parse_args()
    check_tiles()
    check_rank()
    if args.bits:
        run(*args.bits,export=args.csv,verbose=True)
        return
    for s in range(1,5):
        seen=set()
        for a,b in product(range(1<<s),repeat=2):
            seen.add(run(f'{a:0{s}b}',f'{b:0{s}b}'))
        c.need(seen==set(range(s+1)))
        print('length',s,'all',4**s,'pairs; T',shape(s)[2],'counts',min(seen),'to',max(seen))
    for s in (5,22,23,24,46,47,100):
        for r in (0,1,s//2,s):
            c.need(run('1'*s,'1'*r+'0'*(s-r))==r)
    print('28 guard and phase boundary tests through 100 bits passed.')
    print('OK')

if __name__=='__main__':
    main()
