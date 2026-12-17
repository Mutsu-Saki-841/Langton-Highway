"""Local checks for GRID.md. Inputs are actual initial boards on the two parities.
Reads at t=0 have even parity. A missing entry is white, except in the indicated
switch checks where finitely many unused sites are explicitly set to black.
"""
from check import A, B, W, Z, STEPS, box, factors, failures, need, trace, legal, product

T = '000011011000011000011011'
D = T[:8] + W[27:]
E = W[:61] + A[26:]

def parts(i, j, p, q):
    return [T*i, D, W*j, E, A*p, B, A*q]

def initial(w, extra=()):
    first = {pt:int(v[0][1]) for pt,v in trace(w)[1].items()}
    need(not failures(w))
    need(set(extra).isdisjoint(first))
    return [pt for pt in first if first[pt]] + list(extra)

def check_legal(w,k):
    F = factors(k)
    return all(w[i:i+k] in F for i in range(len(w)-k+1))

def mixed(row, col, n):
    dark = {z for r,v in enumerate([row,col]) for z in v if sum(z)%2 == r}
    out = []
    x=y=h=0
    for _ in range(n):
        bit=(x,y) in dark
        out.append('1' if bit else '0')
        h=(h+1-2*bit)%4
        dark.symmetric_difference_update([(x,y)])
        dx,dy=STEPS[h]
        x+=dx
        y+=dy
    return ''.join(out)

def relative(w, h):
    end, v=trace(w)
    def rotate(x,y):
        for _ in range(h):
            x,y=y,-x
        return x,y
    return (*rotate(*end[:2]),(end[2]+h)%4),box([rotate(x,y) for x,y in v])

def local():
    need((len(T),len(D),len(E))==(24,85,63))
    for h,w,d,b in [(0,T,(0,-2,0),(-2,1,-3,0)),(0,D,(-1,-2,3),(-3,2,-8,0)),
            (3,W,(-2,-2,3),(-4,1,-8,0)),(3,E,(-1,-6,0),(-4,0,-7,0)),
            (0,A,(0,-4,0),(-3,0,-5,0)),(0,B,(1,11,2),(-2,4,-2,12)),
            (2,A,(0,4,2),(0,3,0,5))]:
        need(relative(w,h)==(d,b),len(w),relative(w,h))
    need(all(len(factors(k))==2**k for k in range(1,5)))
    need('01010' not in factors(5))
    for i,z in enumerate(Z):
        need(z.endswith('010') and z[0]==str(i))
        if i:
            need(trace(z)[1][-1,0][0]==(1,'1'))
        else:
            need((-1,0) not in trace(z)[1])
        for t in Z:
            need(not failures(t+z) and legal(t+z,9))
    w = ''.join(parts(12,12,30,12))
    need(not failures(w) and legal(w,12))
    wp= W*12 + E + A*12
    need(not failures(wp) and check_legal(wp,13))
    l1 = 24*12+8
    l2 = 24*12+85+104*12+61
    l3 = 24*12+85+104*12+63+28*30
    for cut,a,b,coord,hit,forbid in [
            (l1,W[27:],T[8:]+T*12,(-3,-26),None,'0000110101'),
            (l2,A[26:],W[61:]+W*12,(-26,-57),(9,'0'),'0100001010'),
            (l3,B,12*A+B+12*A,(-25,-176),(12*28+102+8*28+27,'1'),'0000101101')]:
        need(w[cut:cut+len(a)]==a and a[0]!=b[0])
        need(trace(w)[1][coord][0]==(cut+1,a[1]))
        other=trace(w[:cut]+b)[1].get(coord)
        need((other[0] if other else None)==((cut+hit[0],hit[1]) if hit else None))
        need(w[cut-8:cut+1]+str(1-int(a[1]))==forbid and forbid not in factors(10))
        print('switch',cut,'first off-axis read on late board',hit,'forbidden',forbid)
    need(trace(A)[1][0,-5]==[(27,'1')])
    print('Seven oriented boxes, seams and forbidden words OK.')

def triangular(words, extras, k):
    boards=[initial(w,u) for w,u in zip(words,extras)]
    n=len(words[0])
    for i,w in enumerate(words):
        need(len(w)==n and check_legal(w,k))
        need(mixed(boards[i],boards[i],n)==w)
        for j in range(i+1,len(words)):
            v=words[j]
            d=next(t for t,(a,b) in enumerate(zip(w,v)) if a!=b)
            out=mixed(boards[i],boards[j],d+2)
            need(out[:-1]==(w if d%2==0 else v)[:d+1])
            need(not check_legal(out,min(k,10)),i,j,d,out[-10:])
    print('k',k,'length',n,'diagonal',len(words),'forbidden off-diagonal',len(words)*(len(words)-1)//2)

def check_grid():
    local()
    for n in [46*4+48,46*4+93]:
        words=[(Z[0]+''.join(Z[b] for b in bits)+2*Z[0])[:n] for bits in product([1,0],repeat=4)]
        triangular(words,[[] for _ in words],5)
        need(all(legal(w,9) for w in words))
    for n in [6400, 6427]:
        words=[]
        ext=[]
        for i,j,p in product([12,22],[12,22],[95,105]):
            q=(n-(250+24*i+104*j+28*p)+27)//28
            need(q>=10 and p-q>=10)
            w=''.join(parts(i,j,p,q))[:n]
            words.append(w)
            ext.append([(-3,-2*h-2) for h in [12,22] if h<i])
        triangular(words,ext,12)
    n=5007
    w13=[(W*j+E+A*180)[:n] for j in [42,32,22,12]]
    triangular(w13,[[] for w in w13],13)
    print('OK')

if __name__=='__main__':
    check_grid()
