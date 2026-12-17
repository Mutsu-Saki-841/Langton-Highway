"""Finite certificates for RETURN.md and ARITHMETIC.md, using only Python 3.
No archives needed for the language proof. Use --spectra for the four roots.
All offsets are zero based. Only read sites count, not the final landing.
"""
import argparse
from collections import defaultdict
from itertools import product, combinations, permutations
from fractions import Fraction
from math import comb, gcd, prod, lcm
from pathlib import Path
import gzip

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
U = "0010111100001001000011110100"
C = ("0010000111101000010010000111101000010111100001001000"
     "0111101000010111100001001000011110100")
P = "010000111101000010"
Q = "1111000010010000111101000010"
Z = (P+Q, Q+P)
J = 9*P + U[14:] + 2*C + 5*U + U[:4]
A = "1100001001000011110100001011"
B = ("0011110011000011001011011010110000110100001011110000"
     "10010000111101000010111100001001000011110100001011")
STEPS = ((0, 1), (1, 0), (0, -1), (-1, 0))

def need(b, *msg):
    if not b:
        raise ValueError(*msg)

def trace(w):
    x = y = h = 0
    visits = defaultdict(list)
    for i, c in enumerate(w):
        visits[x, y].append((i, c))
        h = (h + (1 if c == "0" else -1)) % 4
        dx, dy = STEPS[h]
        x, y = x + dx, y + dy
    return (x, y, h), visits

def failures(w):
    return [(pt, i, j) for pt, v in trace(w)[1].items()
            for (i, a), (j, b) in zip(v, v[1:]) if a == b]

def read_on_white(n):
    x = y = 0
    dx, dy = 0, 1
    dark = set()
    out = []
    for _ in range(n):
        if (x, y) in dark:
            out.append("1")
            dark.remove((x, y))
            dx, dy = -dy, dx
        else:
            out.append("0")
            dark.add((x, y))
            dx, dy = dy, -dx
        x, y = x + dx, y + dy
    return ''.join(out)

def factors(k):
    t = W * (2 + k // len(W))
    return {t[i:i+k] for i in range(104)}

K = {k: factors(k) for k in (9, 12, 20)}
def legal(w, k):
    return all(w[i:i+k] in K[k] for i in range(len(w)-k+1))

def box(F):
    a, b = zip(*F)
    return min(a), max(a), min(b), max(b)

def move(F, j):
    return {(x+j, y+7*j) for x, y in F}

def check_nine():
    need(len(W) == 104 and read_on_white(9977+4*104)[9977:] == W*4)
    pose,sites=trace(W)
    need(pose==(-2,2,0) and len(sites)==40 and all(0<=y-x<=10 for x,y in sites))
    need(not failures(W*3))
    need(sum(len(factors(i)) for i in range(1,9))==231)
    need(len(K[20]) == 104 and "0000" in W and not failures("0000") and failures("00000"))
    need((len(P),len(Q),len(U),len(C),len(J)) == (18,28,28,89,498))
    need(Z[0] != Z[1])
    for z in Z:
        need(trace(z)[0] == (1,7,0) and len(z) == 46)
    need(trace(J)[0] == (-3,-3,2))
    seams = [x+y for x,y in product(Z, repeat=2)] + [x+J for x in Z] + [J+x for x in Z]
    for w in seams:
        need(legal(w,9) and not failures(w), 'seam', w[:10], len(w))
    F = set().union(*(trace(z)[1] for z in Z))
    D = {(-2-x,4-y) for x,y in F}
    G = set(trace(J)[1])
    need(box(F)==(-1,3,-1,6) and box(D)==(-5,-1,-2,5) and box(G)==(-5,12,-2,32))
    h = (-1,2)
    need([F & move(D,j) for j in (-1,0,1)] == [set(), {h}, set()])
    need(h not in trace(Z[0])[1] and trace(Z[1])[1][h]==[(17,"1")])
    print('W at step 9977; 104 distinct 20-factors. Z,J seams', len(seams), 'OK.')
    print('F,D,G boxes', box(F), box(D), box(G), 'only contact', h, 'Y[17]=1')
    for s in range(1,5):
        for u,v in product(range(1<<s), repeat=2):
            w = encode(f'{u:0{s}b}') + J + encode(f'{v:0{s}b}'[::-1])
            bad = failures(w)
            need(legal(w,9) and len(bad)==bin(u&v).count("1"),s,u,v)
            expected = {((-1+i,2+7*i),46*i+17,len(w)-46*(i+1)+17)
                        for i, c in enumerate(f'{u&v:0{s}b}') if c=='1'}
            need(set(bad)==expected)
    print('All 340 short two-arm tests (s=1..4) match, including conflict offsets.')

def encode(t):
    return ''.join(Z[int(b)] for b in t)

def check_twelve():
    need(len(A)==28 and len(B)==102)
    need(trace(A)[0]==(0,-4,0) and trace(B)[0]==(1,11,2))
    need(box(trace(A)[1])==(-3,0,-5,0) and box(trace(B)[1])==(-2,4,-2,12))
    need(trace(A)[1][-2,0][0]==(4,'0') and trace(A)[1][-2,-4][0]==(20,'0'))
    need(len(trace(A)[1][-2,0])==1)
    need(all(y<4 for x,y in trace(B)[1] if x==-2))
    w = 5*A+B+5*A
    need(legal(w,12) and not failures(w))
    for p,q,r in product(range(4,11), range(4,23), range(4,11)):
        w = p*A+B+q*A+B+r*A
        need(legal(w,12) and (not failures(w))==(q>p+r),p,q,r)
    print('A^5 B A^5 seam OK; two folds match q>p+r on 931 short triples.')
    for n,t in [(812,829),(1237,1809),(2053,973)]:
        rows,cols = triangular(n,t)
        for i,u in enumerate(rows):
            for j,v in enumerate(cols):
                need(len(u)==n and len(v)==t)
                need(legal(u+v,12) and (not failures(u+v))==(i<=j),i,j,n,t)
        print('Fixed cuts',n,t,'unit triangle order',len(rows))

def triangular(n,t):
    L,a=divmod(n-102,28)
    R,b=divmod(t-102,28)
    h=(L+R-3)//2
    p0=max(4,h-(R-4))
    p1=min(h-4,L-4)
    need(p0<=p1)
    rows,cols=[],[]
    for p in range(p0,p1+1,2):
        r=h-p
        rows.append(A[28-a:] + p*A+B+(L-p)*A)
        cols.append((R-r)*A+B+r*A+A[:b])
    return rows,cols

def check_diagonal():
    for m in range(1,512):
        L=m+m.bit_length()+2
        need(comb(L,L//2)>=1<<m)
    codes=['1100','1010','1001','0110']
    for x,y,z in product(codes,repeat=3):
        comp=z.translate(str.maketrans("01","10"))[::-1]
        w=encode(x)+encode(y)+J+2*encode(comp)
        need(legal(w,9) and (not failures(w))==(x==y==z))
    print('Three-party equality restriction: all 64 inputs correct.')

def det(M):
    return sum((-1)**sum(x>y for i,x in enumerate(p) for y in p[i+1:])
               * prod(M[i][j] for i,j in enumerate(p))
               for p in permutations(range(len(M))))

def phase_rank(roots):
    # For each cycle and each phase, record the first failed length.
    tests={k:factors(k) for k in range(5,67)}
    rows=[]
    for i,w in enumerate(roots):
        t=w+w
        need(w==min(t[p:p+len(w)] for p in range(len(w))))
        h=[next(k for k in tests if t[p:p+k] not in tests[k]) for p in range(len(w))]
        need(set(h)==set(range(5,(45,66,45,48)[i]+1)))
        residues=[h[r::4].count(5) for r in range(4)]
        need(min(residues)>0)
        print('period',len(w),'thresholds',5,max(h),'#5 by p mod 4',*residues)
        rows.append(h)
    need(all(gcd(len(x),len(y))==4 for x,y in combinations(roots,2)))
    periods=list(map(len,roots))
    n=sum(len(set(h)) for h in rows)
    need(n==188 and lcm(*periods)==540150740160)
    print('Synchronous phase CP rank',1+n-len(rows),'by CRT, common period',lcm(*periods))
    # Support lower bound: build mutually incompatible 1-entries.
    # Pick one witness for each threshold of each cycle, except (0,45).
    witnesses=[]
    for r in range(5,67):
        active=[i for i,h in enumerate(rows) if r<=max(h) and (i,r)!=(0,45)]
        choices=[[a for a in range(4) if r in rows[i][a::4]] for i in active]
        for residues in product(*choices):
            if all(max(rows[i][b::4])>r or max(rows[j][a::4])>r
                   for (i,a),(j,b) in combinations(zip(active,residues),2)):
                break
        else:raise ValueError('threshold',r)
        for i,a in zip(active,residues):
            # Choose this cycle's threshold r, other thresholds as high as possible,
            # then combine the specified phases by CRT.
            p=a
            step=4
            for j,h in enumerate(rows):
                phase=h[a::4].index(r if i==j else max(h[a::4]))
                mod=len(h)//4
                u=((phase-(p-a)//4)*pow(step//4,-1,mod))%mod
                p+=step*u
                step*=mod
            need(rows[i][p%periods[i]]==r and 0<=p<step==lcm(*periods))
            witnesses.append((i,r,p))
    for (i,r,p),(j,t,q) in combinations(witnesses,2):
        need(any(rows[a][c%periods[a]]>min(r,t) for a in (i,j) for c in (p,q)))
    need(len(witnesses)==187)
    print('Nonnegative and Boolean ranks',len(witnesses),'pairwise incompatible ones')
    # Alternative convention: zero-fill short rows. Find a triangular
    # 188 x 188 minor by removing one remaining row at a time.
    columns=[{(i,h[p]) for i,h in enumerate(rows) if p<len(h)} for p in range(max(periods))]
    remaining=set().union(*columns)
    pivots=[]
    while remaining:
        for p,c in enumerate(columns):
            left=c & remaining
            if len(left)==1:
                pivots.append((p,left.pop()))
                remaining.remove(pivots[-1][1])
                break
        else: raise ValueError('no unit pivot',len(remaining))
    need(len(pivots)==n and len({p for p,t in pivots})==n)
    for i,(p,t) in enumerate(pivots):
        need(t in columns[p] and all(s not in columns[p] for _,s in pivots[i+1:]))
    print('Zero-padded CP rank',n,'unit pivots',len(pivots))

def spectra(path):
    with gzip.open(path,'rt',encoding='ascii') as f:
        data=[next(f).split() for _ in range(4)]
    need([s for s,_ in data]==list("0123"))
    roots=[w for _,w in data]
    need([len(w) for w in roots]==[1780,2524,2752,2796])
    need(all((w+w).find(w,1)==len(w) and set(w)==set('01') for w in roots))
    D={}
    for k in range(1,67):
        allowed=factors(k)
        D[k]=tuple(sum(t[i:i+k] not in allowed for i in range(len(w)))
                   for w in roots for t in [w+w])
    need(all(D[k]==(0,0,0,0) for k in range(1,5)))
    need(D[66]==tuple(map(len,roots)))
    print('r=5..9, in order of increasing period')
    for r in range(5,10):print(r,*D[r])
    g=0
    for cols in combinations(range(5,15),4):
        d=det([D[c] for c in cols])
        if cols==(5,6,7,8):need(d==-748555)
        if gcd(g,d)!=g:
            g=gcd(g,d)
            print('minor', cols, d, 'gcd', g)
        if g==1:break
    need(g==1)
    def rays(k):
        x,y,z,t=D[k]
        return z,x,3*x+y,z+t
    for k in (6,9):
        vals=[Fraction(a,b) for a,b in zip(rays(5),rays(k))]
        need(len(set(vals))==4)
        print('5/'+str(k),*vals,'minimum gap',min(abs(a-b) for a,b in combinations(vals,2)))
    print('Cycle counts give rank 4 over every field.')
    phase_rank(roots)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--spectra',nargs='?',type=Path,
                        const=Path(__file__).resolve().parents[1]/'quartets'/'powers.txt.gz')
    args=parser.parse_args()
    check_nine()
    check_twelve()
    check_diagonal()
    if args.spectra:spectra(args.spectra)
    print('OK')
