"""Exact finite witnesses for the two families with growing five-bit counts.

Python 3.10+ standard library. No simulator or numerical table is imported.
The 27 representatives below are inputs from the positive-branch census.
Run this file directly to check the enclosed tables, or pass --write to
regenerate them. See STRIPS.md for the induction and the exclusion scope.
"""
from __future__ import annotations
import argparse
import csv
import io
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOTION = ((0,1), (1,0), (0,-1), (-1,0))
# mask, bx, by, first onset at the specified census base
SHORT = (
    (0x1176, -144, -117, 34095), (0x1437, -143, -117, 25051),
    (0x1CE8, -147, -116, 25943), (0x1CFB, -147, -116, 25939),
    (0x453A, -145, -116, 25047), (0x639C, -145, -118, 27719),
    (0x6E3E, -141, -122, 49799), (0x738C, -145, -118, 27179),
    (0x7DEF, -141, -120, 43939), (0x9602, -141, -124, 25959),
    (0x9603, -141, -124, 25955), (0x9606, -141, -124, 25951),
    (0x96CE, -141, -124, 25947), (0xA3C8, -143, -122, 33359),
    (0xE8C1, -144, -121, 35995), (0xEFFC, -142, -122, 32339),
    (0xF273, -147, -118, 25355),
)
# Long branch anchors are (-146,-117) - (2,2)*(j+10q).
LONG_E = (142388,125481,141339,128776,125320,143616,137776,149312,138972,180588)
LONG_L = (5229,5989,6005,6565)
WIN = 0x453A

def require(condition, detail):
    if not condition:
        raise ArithmeticError(detail)

@dataclass
class Record:
    word: str
    copies: list
    arcs: dict

def run(mask, bx, by, e, lo=0, k=1, M=0, mass=None, cross=None,low=None):
    """Independently replay through E+104. Certify the tail on all future rays.

    For M>0, also record strip events; for M=1, construct the excursion
    permutation from the two independent complete crossing logs.
    """
    low = (k==1) if low is None else low
    mass = (220 if k==1 else 6912) if mass is None else mass
    cross = (60 if k==1 else 145) if cross is None else cross
    u = 4*k
    hi = lo + M*u
    black = {(bx+i%4,by+i//4) for i in range(16) if mask>>i & 1}
    if M:
        require(lo>0 and all(-a-b>=hi for a,b in black), "initial strip")
    copies = [[] for _ in range(M)]
    levels = {lo:[],hi:[]}
    entering = None
    arcs = {}
    word = bytearray()
    x=y=d=history=0
    tile = set()
    for t in range(e+104):
        if t==e:
            a,b,dir0=x,y,d
            old=black.copy()
        if t>=e:
            tile.add((x,y))
        h=-x-y
        if M and t>=e-1:
            require((h<lo if low else h>=hi), "terminal entry")
        bit=int((x,y) in black)
        inside=lo<=h<hi
        if inside:
            i=(h-lo)//u
            copies[i].append((t,(x+2*k*i,y+2*k*i,d,history,bit)))
        word.append(48+bit)
        history = ((history<<1)+bit)&511
        if bit:
            black.remove((x,y))
        else:
            black.add((x,y))
        d=(d+1-2*bit)%4
        dx,dy=MOTION[d]
        x+=dx
        y+=dy
        if M==1 and max(h,-x-y) in levels:
            level=max(h,-x-y)
            logs=levels[level]
            label=len(logs)+1
            require(t>=8 and t+1<e, "straddled crossing")
            logs.append((x-y,d,history))
            if not inside:
                require(entering is None and label%2==int(level==lo), "entry")
                entering=(label,len(copies[0]))
            else:
                require(entering is not None and label%2==int(level==hi), "exit")
                src,start=entering
                req=range(start,len(copies[0]))
                require(req and src not in arcs,"duplicate/empty excursion")
                arcs[src]=(label,1 if level==hi else -1,req)
                entering=None
    word=word.decode("ascii")
    dx,dy=x-a,y-b
    require(abs(dx)==abs(dy)==2 and d==dir0, "block drift")
    require(word[e-1]!=word[e+103], "earlier onset")
    if mask:
        require(word[e:] in W+W, "reference phase")
    else:
        require((dx,dy)==(-2,-2), "blank drift")
    # Hash the 104-step tile by the line and parity of each read. Along
    # each such class the start of the union is its least dot product.
    rays={}
    for a,b in tile:
        key=(a*dy-b*dx,a%2)
        h=a*dx+b*dy
        rays[key]=min(rays.get(key,h),h)
    for a,b in old ^ {(i-dx,j-dy) for i,j in black}:
        key=(a*dy-b*dx,a%2)
        require(key not in rays or a*dx+b*dy<rays[key], "failed tail agreement")
    if M:
        require((dx+dy>=0 if low else dx+dy<=0), "tail direction")
        require(all(len(c)==mass for c in copies), "strip mass")
    if M==1:
        require(levels[lo]==levels[hi] and len(levels[lo])==cross,
                "crossing histories")
        labels=set(range(1,len(levels[lo])+1))
        require(set(arcs)==labels=={z[0] for z in arcs.values()}, "permutation")
    return Record(word,copies,arcs)


def reference():
    global W,phase20,lookup19
    W=run(0,0,0,9977).word[-104:]
    phase20={(W+W)[i:i+20]:i for i in range(104)}
    require(len(phase20)==104, "distinct phases")
    lookup19=bytearray(1<<19)
    for r in range(5,20):
        width=1<<(19-r)
        for i in range(104):
            a=int((W+W)[i:i+r],2)*width
            lookup19[a:a+width]=bytes([r])*width


def measure(word):
    """Compute every defect count through length 104 and all matches >=104."""
    e=len(word)-104
    hist=[0]*20
    code=int(word[:18],2)
    prev=start=None
    matches=[]
    for i in range(e+1):
        if i<e:
            code=(code*2+int(word[i+18]=='1'))&((1<<19)-1)
            hist[lookup19[code]]+=1
        phase=phase20.get(word[i:i+20])
        if start is not None and phase!=(prev+1)%104:
            matches.append((start,i+19))
            start=None
        if phase is not None and start is None:
            start=i
        prev=phase
    require(start==e,"phase at onset")
    counts={r:sum(hist[:r]) for r in range(5,20)}
    lengths=Counter(b-a for a,b in matches)
    for r in range(20,105):
        counts[r]=e-sum(k*max(0,L-r+1) for L,k in lengths.items())
    return counts,[(a,b) for a,b in matches if b-a>=104]


@dataclass
class Cycle:
    first: int
    shift: int
    emin: int
    emax: int
    events: list
    word: str
    def span(self):
        return self.emax-self.emin
    def standard(self):
        return len(self.word) in (104,1040)


def cycles(rec,k,ordinary=False):
    unused=dict(rec.arcs)
    rings=[]
    while unused:
        first=idx=min(unused)
        shift=0
        visits=[]
        while True:
            idx,inc,block=unused.pop(idx)
            visits.extend((shift,j) for j in block)
            shift+=inc
            if idx==first:
                break
        offsets=[x for x,_ in visits]
        bits=''.join(rec.word[rec.copies[0][j][0]] for _,j in visits)
        ring=Cycle(first,shift,min(offsets),max(offsets),visits,bits)
        require(abs(ring.shift)==1, "winding")
        if not ordinary:
            require(ring.span()==(2 if k==1 else 1), "span")
        if ring.standard():
            require(bits in W*(k+1), "standard word")
        rings.append(ring)
    if ordinary:
        require(all(len(a.word)==104 for a in rings), "standard only")
        return rings
    if k==1:
        require([(a.first,len(a.word),a.shift) for a in rings]==[(1,104,1),(32,116,-1)],
                "short cycles")
    else:
        require([a.first for a in rings]==[1,20,51,84,115], "long labels")
        require(Counter((len(a.word),a.shift) for a in rings)
                =={(1040,1):2,(1040,-1):2,(2752,1):1}, "long cycles")
    return rings


def locate(rec,root,rings,matches):
    """Check the lifted core labels, invariant gaps and distinct long matches."""
    M=len(rec.copies)
    for c in rec.copies:
        require([t[1] for t in c]==[t[1] for t in root.copies[0]],"copies disagree")
    cores=[]
    owners=set()
    for a in rings:
        turns=M-a.span()
        require(turns>=1, "full period")
        lam=0 if a.shift>0 else turns-1
        i,j=a.events[0]
        start=rec.copies[lam+i-a.emin][j][0]
        t=start
        for z in range(turns):
            for i,j in a.events:
                p=lam+z*a.shift+i-a.emin
                require(0<=p<M and rec.copies[p][j][0]==t,"lifted path")
                t+=1
        require(rec.word[start:t]==a.word*turns, "cyclic word mismatch")
        cores.append((start,t,a.first))
        if a.standard():
            hit=[(x,y) for x,y in matches if x<=start and t<=y]
            require(len(hit)==1 and hit[0] not in owners, "same maximal match")
            owners.add(hit[0])
    record=[]
    t=0
    for u,v,first in sorted(cores):
        require(u>=t,"overlapping cores")
        record.append((rec.word[t:u],first))
        t=v
    return record,rec.word[t:]  # includes the first permanent block


def growth(bits):
    return {r:sum((bits+bits)[i:i+r] not in good for i in range(len(bits)))
            for r in range(5,105)
            for good in [{(W+W)[j:j+r] for j in range(104)}]}


@dataclass
class Branch:
    ident:int
    e:int
    L:int
    base:dict

def verify_family(short=True):
    word=inc=None
    out=[]
    for label in range(len(SHORT) if short else 10):
        if short:
            m,x,y,e=SHORT[label]
            k,lo,delay,r0=1,22,220,0
        else:
            m,x,y,e=0x4238,-146-2*label,-117-2*label,LONG_E[label]
            k,lo,delay,r0=10,65,6912,int(label==7)
        samples=[]
        signature=None
        for n in range(7):
            M=n+1-r0
            rec=run(m,x-2*k*n,y-2*k*n,e+delay*n,lo,k,M)
            N,mat=measure(rec.word)
            if not n:
                L=mat[0][1]-mat[0][0] if short else 0
                base=N
            samples.append(N)
            if short:
                require(L>=104 and mat==[(9977,9977+L+104*n)],"short match")
            else:
                expected=[a+104*(10*n+label) for a in LONG_L]
                if label==2:
                    expected.insert(0,241)
                require(sorted(b-a for a,b in mat)==expected,"long matches")
            if M==1:
                root=rec
                rings=cycles(root,k)
                candidate=next(a.word for a in rings if not a.standard())
                if word is None:
                    word=candidate
                    inc=growth(word)
                require(candidate in word+word,"exceptional word rotation")
            if M>=1 and M>max(a.span() for a in rings):
                sig=locate(rec,root,rings,mat)
                if signature is not None:
                    require(signature==sig,"gaps or core order changed")
                signature=sig
                if n==5:
                    require(min(M-a.span() for a in rings)>=4,"room for insertion")
        for n,N in enumerate(samples):
            require(all(N[r]==base[r]+n*inc[r] for r in inc),"affine counts")
        if m==WIN:
            for n in range(-60,0):
                rec=run(m,x-2*n,y-2*n,e+delay*n)
                N,mat=measure(rec.word)
                require(mat==[(9977,9977+L+104*n)],"early match")
                require(all(N[r]==base[r]+n*inc[r] for r in inc),"early counts")
            # The very next step backwards is outside the claimed affine run.
            outside=run(m,x+122,y+122,19081)
            outside_counts,_=measure(outside.word)
            require((x+122,y+122,outside_counts[5])==(-23,6,451),"lower endpoint")
        out.append(Branch(m if short else label,e,L,base))
        print(f'PASS: {hex(m)} at ({x},{y}) E={e} N5={base[5]}')
    return out,inc


def compare(short,v,long,g):
    """Positive-ray comparison, with constants for lengths 6..104 and beyond."""
    table=[]
    summary=[]
    for a in short:
        f=a.base[5]
        u=a.e-220*f
        c=u-a.L+104*f-1
        require(a.base[104]-116*f==c+104,"join at 104")
        summary.append([f'{a.ident:04X}',a.e,f,a.L,u,c])
    win=next(a for a in short if a.ident==WIN)
    require([b for b in summary if b[0]=="453A"]==[["453A",25047,285,6475,-37653,-14489]],
            "winning parameters")
    require(all(b[2]>285 and b[4]<-37653 and b[5]<-14489
                for b in summary if b[0]!="453A"),"saturated/unsaturated intercepts")
    require(min(a.base[5] for a in long)==2532,"minimum long cost")
    K=max(63*a.e-6912*a.base[5] for a in long)
    require(K==-9606024 and K<(-37653)*63 and 6912<63*116,("long onset",K))
    require(v[5]==1 and g[5]==63 and v[25]==116 and g[45]==2752,"saturation")
    for r in range(6,105):
        A=sorted([(a.base[r]-v[r]*a.base[5],a.ident) for a in short],reverse=True)
        T=max((a.base[r]-v[r]*a.base[5],a.ident) for a in long)
        c=A[0][0]
        require(A[0][1]==WIN and A[1][1]==0x1437 and c>max(A[1][0],T[0]),"intercepts")
        require(63*v[r]>g[r]>10*v[r],"long slope")
        table.append([r,v[r],g[r],win.base[r],c,A[1][0],T[0],T[1]])
    require(min(a[4]-a[5] for a in table)==3,"short margin")
    require(min(a[4]-a[6] for a in table)==6946,"long margin")
    require(min(3100*a[1]+a[4]-320197-6*(1456+a[0])
                for a in table if a[0]>=22)==26,"ordinary rough cut")
    return summary,table


def persist(name,header,rows,write):
    buf=io.StringIO()
    writer=csv.writer(buf,lineterminator='\n')
    writer.writerow(header.split())
    writer.writerows(rows)
    path=HERE/name
    if write:
        path.write_bytes(buf.getvalue().encode('ascii'))
    else:
        require(path.read_text(encoding='ascii')==buf.getvalue(), "table mismatch: "+name)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='regenerate local CSVs')
    args=parser.parse_args()
    reference()
    short,v=verify_family(True)
    long,g=verify_family(False)
    summary,table=compare(short,v,long,g)
    persist('short-roots.csv','mask E N5 L saturated unsaturated',summary,args.write)
    persist('budget-coefficients.csv','r dV dG N453A intercept runner_up long_upper j',table,args.write)
    print('PASS. All 27 branches, the isolated j=7 placement, 60 earlier anchors and the lower endpoint.')
    print('This verifies the growing branches, not the global census.')

if __name__=='__main__':
    main()

