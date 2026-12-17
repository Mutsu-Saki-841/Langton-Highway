"""Independently check finite V histograms; extract the exact contact-law tails."""
import subprocess,random,hashlib
from touch import D,Path,Fraction,Counter,comb,need,pieces,choose_sum,law,moments,tables,argparse
from counts import at,differences

radii=[0,1,2,3,4,7,8,9,29,57,71,72,80,96,135,139,140,141,142,143,144,145,177,300,1000]
def replay(path,exe):
    if exe:
        r=subprocess.run([exe.resolve(),*map(str,radii)],capture_output=True,text=True,check=True)
        print(r.stderr.strip())
        lines=r.stdout.splitlines()
    else:lines=path.read_text(encoding='utf-8-sig').splitlines()
    counts=[0,0]
    for R,line in zip(radii,lines,strict=True):
        t,a,b,c,*L=map(int,line.split())
        need(t==R)
        V=Counter()
        for v,h,k,n in pieces(t):
            for j in range(k):V[v+h*j]+=n
        C,_,_,w=moments(t)
        need(C[1]==a and (t>3 or (b==C[2] and w==c)),t)
        need(sorted(V.items())==list(zip(L[::2],L[1::2],strict=True)),t)
        counts[0]+=a;counts[1]+=b
    print(len(radii),'radii',*counts,'single and pair orbits','transcript sha256',
          hashlib.sha256(('\n'.join(lines)+'\n').encode('ascii')).hexdigest())

def extremes(base):
    from footprint import inputs,sites
    data=inputs(base)
    for R in range(8,142):
        positions=list(sites(data,R))
        lo=min(v for _,_,v,_ in positions)
        hi=max(v for _,_,v,_ in positions)
        need([p for p,k,v,s in positions if v==lo]==[(0,2)])
        need(lo==11*R+(35 if R==8 else 37))
        if R>=71:
            need([p for p,k,v,s in positions if v==hi]==[(7,7)])
            need(hi==11*R+(7690 if R==71 else 7692))
        if R>=140:
            reach=max(v for p,k,v,s in positions if s=='special' and k)
            need([p for p,k,v,s in positions if s=='special' and k and v==reach]
                 ==[(-105-2*(R%2),-86-2*(R%2))])
            need(reach==33*R+4548-2*(R%2))
            ordinary=sorted((v-11*R,p) for p,k,v,s in positions if s=='moving' and k==0)
            need(ordinary[0]==(1207,(-77,-51)) and ordinary[1][0]==1213)
    for e,(b,B,F) in enumerate(tables()[1]):
        need(b==7074 and 37<min(x for x,n in B)<max(x for x,n in B)<7692)
        need(7074-22*(140+e)<4548-2*e)
        for d,lo,hi in [(11,37,7692),(33,2578 if e else 2652,4548-2*e)]:
            A=Counter({h:n for a,h,n in F if a==d})
            need(min(A)==lo and max(A)==hi and A[hi]==1)
            if d==11:need(A[lo]==1)
    print('extreme single-seed coordinates and offsets checked')

def recurrence():
    def row(R):
        A=Counter()
        for v,h,k,n in pieces(R):
            for j in range(k):A[v-11*R+j*h]+=n
        return A
    for e,(b,B,F) in enumerate(tables()[1]):
        need(B==tables()[1][0][1] and len(B)==21 and all(n==1 for h,n in B))
        D=Counter({b-22*(140+e)+44:1})
        for a,h,n in F:
            if a==33:D[h+44]+=n;D[h]-=n
        need(sum(D.values())==1)
        for r in range(90+e,142,2):
            A=row(r+2);A.subtract(row(r))
            A.subtract(dict(B))
            for i,j in D.items():A[22*r+i]-=j
            expect={} if r>=92 else {4939:1,4933+4*e:-1}
            need({i:j for i,j in A.items() if j}==expect)
        print('recurrence parity',e,'from',92+e,'one earlier offset',4933+4*e,'instead of',4939)

def poly(deg,tail):
    Q=[Fraction(0)]*(deg+1)
    V=[Fraction(1)]
    for i,c in enumerate(differences([a for t,a in tail[:deg+1]])):
        for j,v in enumerate(V):Q[j]+=c*v
        T=[Fraction(0)]*(len(V)+1)
        for j,v in enumerate(V):
            T[j]-=tail[i][0]*v/(2*i+2)
            T[j+1]+=v/(2*i+2)
        V=T
    need(all(at(Q,t)==a for t,a in tail))
    return Q

def check():
    rng=random.Random(4433)
    for i in range(1000):
        d=rng.randrange(17)
        h=rng.choice([-44,-3,-1,0,1,7,44])
        k=rng.randint(1,602)
        a=max(0,-h*(k-1))+rng.randrange(40)
        need(sum(comb(a+h*j,d) for j in range(k))==choose_sum(a,h,k,d))
    print('1000 marked binomial sums')
    H={}
    for r in range(1,231):
        C,u,v,w=moments(r)
        N=(2*r+1)**2
        z=law(r,3)
        need(z[2]==C[2]*N-w and sum(z)==comb(N,3))
        need(z[1]==(C[1]*N*(N-1)-(2*N-1)*u+v)//2)
        H[r]=[u,v,w,*z]
    out=['quantity parity first coefficients_low_to_high']
    for i,(name,d) in enumerate(zip(('V1','V1^2','V2','J0','J1','J2','J3'), (2,3,3,6,5,4,3))):
        for e in (0,1):
            values=[(r,a[i]) for r,a in H.items() if r%2==e]
            P=poly(d,[(r,n) for r,n in values if r>=195])
            last=max(r for r,n in values if at(P,r)!=n)
            out.append(' '.join(map(str,(name,e,last+2,*P))))
            print(out[-1])
    return ('\n'.join(out)+'\n').encode('ascii')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--exe',type=Path)
    g.add_argument('--transcript',type=Path)
    p.add_argument('--pair',type=Path,help='also check extremizers against the two seed archive')
    p.add_argument('--write',type=Path)
    a=p.parse_args()
    if a.pair:extremes(a.pair)
    if a.exe or a.transcript:replay(a.transcript,a.exe)
    recurrence()
    raw=check()
    if a.write:a.write.write_bytes(raw)
    else:need(raw==(D/'law.txt').read_bytes().replace(b'\r\n',b'\n'))
    print('OK')
