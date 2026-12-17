"""Exact counts for C_1, C_2, C_3, split into even and odd radii.

The arrays hold step-two fourth differences, not floating point fits.
"""
from pathlib import Path
import csv,gzip,math,hashlib,itertools,io,argparse,sys
from fractions import Fraction
from collections import Counter
from collect import D,parts,need,extract
from plan import parents

def tri(t):
    return (t+1)*(t+2)//2 if t>=0 else 0

def tet(t):
    return (t+1)*(t+2)*(t+3)//6 if t>=0 else 0

def rectangle(a,b,c):
    # 0<=x<=a, 0<=y<=b and possibly x+y<=c
    if c is None:return (a+1)*(b+1)
    return tri(c)-tri(c-a-1)-tri(c-b-1)+tri(c-a-b-2)

def second(u,masks,bds):
    if u<max(bds):return 0
    a=b=u;c=None
    for row,t in zip(masks,bds,strict=True):
        if row==1:a=min(a,u-t)
        elif row==2:b=min(b,u-t)
        elif row==3:c=u-t if c is None else min(c,u-t)
    return rectangle(a,b,c)

def prism(a,b,l):
    # sum_{z=0}^l (a-z+1)(b-z+1)
    return (l+1)*(a+1)*(b+1)-(a+b+2)*l*(l+1)//2+l*(l+1)*(2*l+1)//6

def triple(masks,a,b,c):
    if min(a,b,c)<0:return 0
    if masks==(1,2,4):return (a+1)*(b+1)*(c+1)
    if masks in ((1,2,6),(1,4,6)):
        return (a+1)*rectangle(b,c,c)
    if masks in ((2,3,4),(1,3,4)):
        return (c+1)*rectangle(a,b,b)
    if masks in ((1,3,5),(2,3,6)):
        return prism(b,c,min(a,b,c))
    if masks in ((1,3,6),(2,5,6)):
        if masks==(2,5,6):b,c=c,b
        # a limits the variable appearing in the first pair only.
        k=min(b,c)
        h=min(b-a-1,k)
        return prism(b,c,k)-(prism(b-a-1,c,h) if h>=0 else 0)
    if masks==(1,2,7):
        return tet(c)-tet(c-a-1)-tet(c-b-1)+tet(c-a-b-2)
    if masks==(5,6,7):
        h=min(a,b,c)
        return (tet(c)-tet(c-h-1)
                -(h+1)*(tri(c-a-1)+tri(c-b-1))
                +tet(c-a-b-2+h)-tet(c-a-b-3))
    if masks in ((1,3,7),(1,5,7),(4,5,7),(4,6,7)):
        # 0<=s1<=s2<=s3, si capped by a,b,c respectively.
        k=min(b,c);h=min(a,k)
        # s2=0..h, then h+1..k
        return (tet(c)-tet(c-h-1)-(h+1)*tri(c-h-1)
                +(a+1)*(tri(c-h-1)-tri(c-k-1)))
    raise ValueError(('unexpected rank-three incidence',masks))

def shapes(folder,base):
    raw=(base/'parents.csv').read_bytes().replace(b'\r\n',b'\n')
    need(hashlib.sha256(raw).hexdigest()=='4ee2c0f1ca0a534c6d75e75bdb4562a4addda876a977662b7f00e40d9ce39be0')
    G=Counter()
    for row in csv.DictReader(io.StringIO(raw.decode('ascii'))):
        x,y=int(row['x1']),int(row['y1'])
        r=max(abs(x),abs(y))
        if int(row['c']):
            need(x+y<0)
            G[1,1,(r,r)]+=1
        else:G[1,0,(r,)]+=1
    for d,n in enumerate(parts):
        for i in range(n):
            path=folder/f'{d}-{i:02d}.txt.gz'
            extract(d,i,path,None,None)
            for line in gzip.decompress(path.read_bytes()).splitlines()[1:]:
                if line.startswith((b'count',b'end')):break
                m,k,*r,t=map(int,line.split())
                G[m,k,tuple(r)]+=t
    return G

def add(A,i,q,v):
    # First d+1 values of a polynomial of degree d at i, i+1, ...
    # Store the fourth differences at its left endpoint.
    need(1<=len(v)<=4 and i>=0)
    while len(v)<4:
        if len(v)==1:v.append(v[0])
        elif len(v)==2:v.append(2*v[1]-v[0])
        else:v.append(3*v[2]-3*v[1]+v[0])
    for j in range(4):A[i+j]+=q*sum(v[j-k]*[1,-4,6,-4][k] for k in range(j+1))

def add_cone(A,d,X,e,q):
    if d==0:
        add(A,(X[0]+1-e)//2,q,[1])
    elif d==1:
        b,c=((r+1-e)//2 for r in X)
        add(A,b,q,[b-c+1,b-c+2])
    else:
        masks=X[::2]
        B=tuple((r+1-e)//2 for r in X[1::2])
        start=max(B)
        if d==2:
            cuts=[start]
            x,y,z=(max((b for r,b in zip(masks,B) if r==j),default=0) for j in (1,2,3))
            if 3 in masks and x+y-z-1>start:cuts.append(x+y-z-1)
            # Only the last inclusion-exclusion term changes at this
            # cutoff. Use the unrestricted quadratic on its left.
            if len(cuts)>1:
                def poly(t):return (x+y-z-t)*(x+y-z-t-1)//2
                i=cuts[-1]
                add(A,start,q,[poly(t) for t in range(start,start+3)])
                add(A,i,-q,[poly(t) for t in range(i,i+3)])
                add(A,start,q,[tri(t-z)-tri(x-z-1)-tri(y-z-1) for t in range(start,start+3)])
            else:add(A,start,q,[second(t,masks,B) for t in range(start,start+3)])
        else:
            need(d==3)
            # Beyond 2*start the expression is a single polynomial.
            v=[0]*4
            for t in range(start,2*start+6):
                z=triple(masks,t-B[0],t-B[1],t-B[2])
                u=z-4*v[-1]+6*v[-2]-4*v[-3]+v[-4]
                if t>=2*start+4:need(u==0,masks,B,t)
                if u:A[t]+=q*u
                v=v[1:]+[z]

def prefix(A,maxu):
    a=[A.get(t,0) for t in range(maxu+1)]
    for _ in range(4):a=list(itertools.accumulate(a))
    return a

def differences(s):
    while s:
        yield s[0]
        s=[y-x for x,y in zip(s,s[1:])]

def coefficients(A,e,m):
    # Newton interpolation at u=0 in the polynomial tail; R=2u+e.
    last=max(t for t,v in A.items() if v)
    u=last+3
    f=prefix(A,u+m+2)[u:]
    v=list(differences(f))
    need(v[m]>0 and all(x==0 for x in v[m+1:]),v)
    P=[Fraction(0)]*(m+1);poly=[Fraction(1)]
    for k in range(m+1):
        for j,c in enumerate(poly):P[j]+=v[k]*c
        new=[Fraction(0)]*(k+2)
        for j,c in enumerate(poly):
            new[j]-=c*(e+2*u+2*k)/(2*k+2)
            new[j+1]+=c/(2*k+2)
        poly=new
    table=prefix(A,u+20)
    diff=[2*t+e for t,a in enumerate(table) if at(P,2*t+e)!=a]
    onset=max(diff,default=e-2)+2
    need(onset<=2*last+e and last<=len(table)-4)
    return onset,P
def at(P,r):
    return sum(a*r**j for j,a in enumerate(P))
def run(a):
    G=shapes(a.folder,a.pair)
    S={(m,e):Counter() for m in (1,2,3) for e in (0,1)}
    totals=Counter()
    for (m,k,x),q in G.items():
        totals[m,k]+=q
        for e in (0,1):add_cone(S[m,e],k,x,e,q)
    print('multiplicities',sorted(totals.items()),'distinct shapes',len(G))
    need(totals[1,1]==22 and totals[2,2]==506 and totals[3,3]==13750)
    polys=[];delta=['m parity u fourth_difference']
    for (m,e),data in sorted(S.items()):
        t,P=coefficients(data,e,m)
        print('contacts',m,'parity',e,'from',t,'power coefficients',*P)
        if m==3:need(P[3]==Fraction(4411,12))
        polys.append(' '.join(map(str,[m,e,t,*P])))
        delta+=[' '.join(map(str,[m,e,i,x])) for i,x in sorted(data.items()) if x]
    upper=2*max(max(k for k,v in s.items() if v) for s in S.values())+18
    H={(m,e):prefix(s,upper//2) for (m,e),s in S.items()}
    body=['radius C1 C2 C3']
    before=[0]*3
    for r in range(upper+1):
        v=[H[m,r%2][r//2] for m in range(1,4)]
        need(all(z<=x<=math.comb((2*r+1)**2,m)
                 for m,(z,x) in enumerate(zip(before,v),1)))
        body.append(' '.join(map(str,[r,*v])))
        before=v
    for fname,rows in [('tail.txt',['m parity first coefficients_low_to_high']+polys),
                       ('numerator.txt',delta),('finite.txt',body)]:
        raw=('\n'.join(rows)+'\n').encode('ascii')
        if a.out:
            (a.out/fname).write_bytes(raw)
        else:need((D/fname).read_bytes().replace(b'\r\n',b'\n')==raw,'record mismatch',fname)
        print(fname,'sha256',hashlib.sha256(raw).hexdigest())
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--pair',type=Path,default=parents.BASE)
    p.add_argument('--folder',type=Path,default=D/'parts')
    p.add_argument('--out',type=Path)
    run(p.parse_args())
