"""Four families of translated patches. Verify prices and all window lengths.

The physical replay and the long-window comparison use only Python 3.10+.
The optional --write flag regenerates the human-readable table. See README.md
for the period-insertion argument and the scope of the lower obstructions.
"""
from collections import Counter
from pathlib import Path
import argparse,csv,io

W="10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110"
V="01010110000110100101100001101011110000100001000011110111101000011110100111100100001111010000101100001100001101000010"
DIR=(1j,1,-1j,-1)
BASE=231
# Cartesian cells at price 231, before the translation by (-2,-2)*(b-231).
SEEDS={
    'A':((-40,-12),(-38,-10),(-35,-2)),
    'B':((-54,-24),(-54,-21),(-53,-25),(-51,-25),(-50,-21)),
    'C':((-53,-24),(-53,-23),(-52,-25),(-52,-22),(-51,-23),(-50,-26),(-50,-23)),
    'X':tuple((-37+i%4,-8+i//4)for i in range(16)if (0x453a>>i)&1),
}
# First price, E intercept, end of W interval, start and end of V interval at BASE.
DATA={'A':(225,-37205,11032,12125,12901),
      'B':(218,-36209,11758,12110,13897),
      'C':(218,-36141,11655,12191,13965),
      'X':(225,-37653,10836,11598,12453)}
ROOT=Path(__file__).resolve().parent
RANGE=range(5,105)

def check(p,txt="failed check"):
    if not p:raise ArithmeticError(txt)

def seed(name,b):
    n=b-BASE
    return tuple((x-2*n,y-2*n)for x,y in SEEDS[name])

def onset(name,b):
    return 220*b+DATA[name][1]

def height(z):
    return int(-z.real-z.imag)

def replay(cells,E):
    """Prove the entire infinite tail by comparing at all forward translates."""
    z=0j;d=1j
    pos=[];direction=[];bits=[];first={}
    ink={complex(x,y)for x,y in cells}
    check(len(ink)==len(cells),"duplicate cell")
    for i in range(E+104):
        if i==E:before=ink.copy()
        pos.append(z);direction.append(d)
        first.setdefault(z,i)
        r=z in ink
        ink.symmetric_difference_update({z})
        bits.append('1' if r else '0')
        d*=1j if r else -1j
        z+=d
    w=''.join(bits)
    k=next((j for j in range(104)if (W+W)[j:j+104]==w[E:]),-1)
    check(k>=0 and (not E or w[E-1]!=W[k-1]),"word/entry")
    drift=z-pos[E]
    check(abs(drift.real)==abs(drift.imag)==2 and d==direction[E],"pose")
    # Group sites along the drift. A translate belongs to the same group
    # iff the determinant and parity agree. Intersect the symmetric
    # difference with the union of the forward read rays.
    def label(y):
        return int(y.real*drift.imag-y.imag*drift.real),int(y.real)%2
    def dot(y):
        return int(y.real*drift.real+y.imag*drift.imag)
    frontier={}
    for p in pos[E:]:
        a=label(p)
        frontier[a]=min(frontier.get(a,dot(p)),dot(p))
    for p in before^{q-drift for q in ink}:
        check(label(p)not in frontier or dot(p)<frontier[label(p)],"infinite tail")
    return w,pos,direction,k,drift,first

def phase(w):
    return next((i for i in range(104)if (W+W)[i:i+len(w)]==w),-1)
PH={ (W+W)[i:i+20]:i for i in range(104)}
check(len(PH)==104)
LEGAL={j:{(W+W)[i:i+j]for i in range(104)}for j in range(5,20)}

def profile(w):
    """List the maximal phase-consistent finite matches, then count starts."""
    e=len(w)-104
    a=None;last=0;intervals=[]
    for i in range(e+1):
        v=PH.get(w[i:i+20])
        if a is not None and v!=(last+1)%104:
            intervals.append((a,i+19));a=None
        if v is not None and a is None:a=i
        last=v
    check(a==e)
    lengths=Counter(j-i for i,j in intervals)
    score={r:sum(w[i:i+r]not in factors for i in range(e))for r,factors in LEGAL.items()}
    for r in range(20,105):
        score[r]=e-sum(n*max(0,l+1-r)for l,n in lengths.items())
    return score,[(i,j)for i,j in intervals if j-i>=104]

def increments():
    check(len(V)==116 and len(W)==104)
    out={}
    for r in RANGE:
        ok={(W+W)[i:i+r]for i in range(104)}
        out[r]=sum((V+V)[i:i+r]not in ok for i in range(116))
    check([out[r]for r in (5,6,10,25)]==[1,7,47,116])
    return out

def span(s):
    return min(map(height,s)),max(map(height,s))

def block(p,d,w,a,z,C,s):
    """Directed height increases by four times s per period."""
    m=len(C)
    k=(C+C).find(w[a:a+m])
    check(k>=0 and z-a>=2*m and w[a:z]==(C*((z-a)//m+2))[k:k+z-a],"period")
    for j in range(a,z-m):
        check(p[j+m]-p[j]==s*(-2-2j) and d[j]==d[j+m],"displacement")
    front=span(p[a:a+m]);back=span(p[z-m:z])
    # Cut [22,26). For a positive crossing the preceding extrapolated
    # period is strictly below 22 and the next one at or above 26.
    if s==1: check(front[1]-4<22 and back[0]+4>=26)
    else:check(front[0]+4>=26 and back[1]-4<22)
    return front,back

def root(name):
    b=BASE;E=onset(name,b)
    lo,_,stop,q,u=DATA[name]
    sites=seed(name,b)
    w,p,d,k,drift,first=replay(sites,E)
    check((p[E],d[E],k,drift)==(-10+23j,1,99,-2+2j))
    a=9977
    coords=[complex(*z)for z in sites]
    check(all(z in first for z in coords))
    check(span(coords)[0]>=26 and span(p[:a])[1]<22 and span(p[stop:q])[0]>=26)
    check(span(p[u:])[1]<22 and height(drift)<=0)
    m=block(p,d,w,a,stop,W,1)
    t=block(p,d,w,q,u,V,-1)
    check(w[a:a+104]==W)
    counts,large=profile(w)
    check(large==[(a,stop)])
    check(counts[5]==b)
    print(name,'root E',E,'H seeds',span(coords),'W',m,'middle',span(p[stop:q]),'V',t,'end',span(p[u:]))
    print('  first reads',*[first[z]for z in coords])
    return counts

def measure(name,b,base,rates):
    E=onset(name,b)
    w,p,d,k,drift,first=replay(seed(name,b),E)
    check((p[E],d[E],k,drift)==(-10+23j,1,99,-2+2j))
    check(all(complex(*z)in first for z in seed(name,b)))
    values,large=profile(w)
    check(large==[(9977,DATA[name][2]+104*(b-BASE))],(name,b,large))
    check(all(values[r]==base[r]+rates[r]*(b-BASE) for r in RANGE),(name,b))
    return values

def long(name,b,r):
    l=DATA[name][2]-9977+104*(b-BASE)
    return onset(name,b)-max(0,l+1-r)

def prove():
    rates=increments()
    data={}
    for name in SEEDS:
        scores=root(name)
        data[name]=scores
        lo=DATA[name][0]
        for b in (*range(lo,BASE),BASE+1,BASE+2,283,285):
            measure(name,b,scores,rates)
        check(scores[104]==long(name,BASE,104))
        print('  b >=',lo,'N6-7b, N10-47b, E-220b, L-104b',
              scores[6]-7*BASE,scores[10]-47*BASE,onset(name,0),DATA[name][2]-9977-104*BASE)
    for left,right in [('A','X'),('B','X'),('C','X'),('C','B'),('B','A'),('C','A')]:
        D=[data[left][r]-data[right][r]for r in range(6,105)]
        delta=onset(left,0)-onset(right,0)
        q=DATA[left][2]-DATA[right][2]
        check(D[-1]==delta-q)
        print('  difference',left,right,'min-short',min(D),'long endpoints',D[-1],delta)
        if right=='X':check(min(D+[delta])>0)
    return data,rates

def table(data,rates):
    stream=io.StringIO()
    out=csv.writer(stream,lineterminator='\n')
    out.writerow(['r','slope']+[f'intercept_{j}'for j in SEEDS])
    for r in RANGE:out.writerow([r,rates[r]]+[data[j][r]-BASE*rates[r]for j in SEEDS])
    return stream.getvalue()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action="store_true")
    args=parser.parse_args()
    s=table(*prove())
    f=ROOT/'coefficients.csv'
    if args.write:f.write_text(s,encoding='ascii',newline='\n')
    check(f.read_text(encoding='ascii')==s)
    print("PASS")

if __name__=='__main__':main()
