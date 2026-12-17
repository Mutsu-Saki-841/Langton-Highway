"""Weights of the 3-D leading term. Exact rational arithmetic only."""
from itertools import product
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent

def need(v,*info):
    if not v:
        raise AssertionError(info)

def region(pattern):
    maximal={i for i in pattern if not any(i!=j and (i|j)==j for j in pattern)}
    vertices=[v for v in product([0,1],repeat=3) if
              all(sum(v[j] for j in range(3) if x>>j&1)<=1 for x in maximal)]
    if 7 in maximal:
        return 'simplex',F(1,6),[F(1,4)]*3,vertices
    pairs=[i for i in maximal if i.bit_count()==2]
    if len(pairs)==2:
        k=pairs[0]&pairs[1]
        need(len(maximal)==2 and k.bit_count()==1)
        return 'two_pairs',F(1,3),[F(1,4) if k>>j&1 else F(3,8) for j in range(3)],vertices
    if pairs:
        need(len(pairs)==1 and len(maximal)==2)
        return 'one_pair',F(1,2),[F(1,3) if pairs[0]>>j&1 else F(1,2) for j in range(3)],vertices
    need(maximal=={1,2,4})
    return 'cube',F(1),[F(1,2)]*3,vertices

def dot(a,b):return sum(i*j for i,j in zip(a,b))

def calculate(path):
    lines=path.read_text(encoding='ascii').splitlines()
    count=Counter()
    src=Counter()
    rows=[]
    maxD=maxE=0
    h=0
    for line in lines:
        if not line.startswith('C '): continue
        r=list(map(int,line[2:].split()))
        g,child,site,rc=r[:4]
        seed=list(zip(r[4:10:2],r[5:10:2]))
        cols=list(zip(r[10:19:3],r[11:19:3],r[12:19:3]))
        E=r[22]; N=r[31]
        for a,m,l in cols:
            need(a in (-2,-1,1,2) and 0<m<=7)
            for j,(x,y) in enumerate(seed):
                z=(x+(y if abs(a)==1 else -y))*(1 if a>0 else -1)
                need(z>=l+4 if m>>j&1 else z<l)
        pat=tuple(sum(((m>>j)&1)<<i for i,(a,m,l) in enumerate(cols)) for j in range(3))
        name,vol,avg,vtx=region(pat)
        count[name]+=1
        src[site]+=1
        if rc:
            need((g,child,site)==(107,53,0) and pat==(3,7,1))
            need(seed==[(-591,-564),(-1124,-1103),(-280,-297)])
            entry=[F(1728,5),F(104),F(104)]
            loss=[F(274,5),0,0]
            h+=1
        else:
            entry=[52*k for k in r[26:31:2]]
            need(len(entry)==3 and min(entry)>0)
            loss=[0,0,0]
            maxD=max(maxD,N);maxE=max(maxE,E)
        rows.append((g,child,vol/8,dot(entry,avg),dot(loss,avg),
                     max(dot(entry,v) for v in vtx),max(dot(loss,v) for v in vtx)))
    need(h==1 and sum(count.values())==13750)
    C=sum(r[2] for r in rows)
    out=["sha256 LF "+hashlib.sha256(('\n'.join(lines)+'\n').encode('ascii')).hexdigest(),
         "source "+str(dict(sorted(src.items()))),
         "regions "+str(dict(sorted(count.items()))),
         f"regular base maxima E {maxE} N9 {maxD}",
         f"essential {C} wave {1/(48*C)}",
         f"conditional E/R mean {sum(r[2]*r[3] for r in rows)/C}",
         f"conditional N9/R mean {sum(r[2]*r[4] for r in rows)/C}"]
    for j,s in [(5,'E'),(6,'N9')]:
        for nonstd in [False,True]:
            a=[(r[j],r[0],r[1]) for r in rows if bool(r[6])==nonstd]
            v,g,i=max(a)
            out.append(f"{'wave' if nonstd else 'regular'} {s}/R sup {v} at {g} {i}")
    return '\n'.join(out)+'\n'

if __name__=='__main__':
    s=calculate(here/'table.txt')
    print(s,end='')
    path=here/'count.txt'
    if path.exists():
        need(path.read_text(encoding='ascii')==s)
    else:
        path.write_text(s,encoding='ascii',newline='\n')
