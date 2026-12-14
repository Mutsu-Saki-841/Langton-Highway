"""Finite checks for the wake linker. Standard library, Python 3.10+."""
from collections import Counter,defaultdict
from pathlib import Path
from functools import lru_cache
import argparse
import hashlib
import subprocess
import tempfile
import construction as c
import law as g
import sevenfold as z
from construction import W,need,move,route,swap,lane_pose
from sevenfold import ten,seven


def highway():
    for s in (-1,1):
        for flip in (False,True):
            m='32102111223' if s==1 else '32211120123'
            if flip:m=swap(m)
            p=lane_pose((0,s,m),0)
            f0,d0,h0=p
            v=list(route(p,W))
            need(move(p,W)==(f0+4*s,d0,h0))
            need({d for f,d,h,b in v}==set(range(11)))
            need({s*(f-f0) for f,d,h,b in v}==set(range(11)))
            a=defaultdict(list)
            for i,(f,d,h,b)in enumerate(v):a[d,((f-d)//2)%2].append((-s*f,i,b))
            # At a fixed site the later copies have smaller s*F offsets.
            parity=[0]*11
            for (d,t),v in a.items():
                need(all(j%2==b for j,(f,i,b)in enumerate(sorted(v))))
                parity[d]+=(len(v)%2)<<t
            need(''.join(map(str,parity))==m)
            state={};initial=set()
            for i,(f,d,h,b) in enumerate(route(p,W*5)):
                if (f,d) in state:need(b==state[f,d])
                elif b:
                    initial.add((f,d))
                    need(i<3*104)
                state[f,d]=1-b
            need(len(initial)==13)
            need(initial=={(f0+f,d0+d) for f,d in z.first(h0)})
            # The initial eleven letters of every link meet exactly the
            # previous W copies. Only the first two steps of the first
            # zigzag overlap earlier cells.
            history=defaultdict(str)
            for f,d,h,b in route((f0-16*s,d0,h0),W*4+W[:11]):
                history[f,d]+=str(b)
            need(move(p,W[:11])==(f0+s,d0+s,1+s))
            need([history[f0+s*i,d0+s*(2-i%2)] for i in range(1,12)]==['010','0']+['']*9)
            for j in (-1,1):
                for flip2 in (False,True):
                    mask='32102111223' if s<0 else '32211120123'
                    q=lane_pose((12*j,-s,swap(mask) if flip2 else mask),0)
                    w=c.connector(p,q,40*s)
                    u=40-s*f0-1;v=abs(q[1]-p[1]);y=40-s*q[0];sign=j*s
                    need(g.compact_turn(sign,u,v,y)==w)
                    path=list(route(p,w))[11:]
                    need(len({x[:2] for x in path})==len(path))
                    need(len(w)==90+12-4*sign-s*(f0+q[0]))
                    need(w[13:].count('1')==len(w)//2-7-sign)
                    need(all(s*(f-q[0])>0 for f,d,h,b in path[-y:]))
    print('both highway wakes, phases and connector joints OK')


def lanes(k,q):
    data,order=z.plan(k,q)
    b=z.mult(q)
    T=16+b*k
    N=22+(1+b)*k
    dup=[1,3,4]+[7+b*i for i in range(k+1)]+[11+b*k,12+b*k]
    check=[]
    for i in list(range(T-2))+[T-1,T-2]:
        check.append(i)
        if i in dup:check.append(N-1-dup.index(i))
    need(check==order)
    need([x[0]for x in data]==[8+12*i+20*(i>=T)for i in range(N)])
    A=B=C=U=0
    sums=[[],[]]
    for i,j in zip(order,order[1:]):
        a,s,_=data[i];aa,t,_=data[j]
        A+=abs(j-i);B+=abs(aa-a)
        C+=s*(1 if j>i else -1)
        U+=s*(lane_pose(data[i],0)[0]+lane_pose(data[j],0)[0])
        sums[int(s==1)].append((min(i,j),max(i,j)))
    need(A==(b+1)*k*k+(27+8*b)*k+150)
    need(B==12*A+40*(k+6))
    need((C,U)==(2*k-1,4+2*(k%2)))
    need(z.closed(k,0,q)[-1]==82*(N-1)+8*A+B-4*C-U)
    for pairs in sums:
        waiting=[]
        for l,r in sorted(pairs):
            while waiting and waiting[-1]<l:waiting.pop()
            if waiting:need(r<waiting[-1])
            waiting.append(r)
    need((2,N-1)in sums[1])
    for n in [0,4,10**30]:
        need(z.local_values(k,n,q)==z.closed(k,n,q))
        need(z.short(k,n,45,q)==z.exact(k,n,45,q))
        need(z.closed(k,n,q)[2:4]==(z.exact(k,n,5,q),z.exact(k,n,6,q)))


def wake(k,q):
    # Split every lap by D, including the two joins of the repeating
    # twelve-row cell. Sort each congruence class by copy number.
    w=q.cycle(k);p=q.origin(k);mask=q.profile(k)
    f0,d0,h0=p
    need(move(p,w)==(f0+24,d0,h0))
    need(move(p,q.exit_word(k))==(38,-2,0))
    need(move(q.entry_pose(k),q.entry_word(k))==p)
    need(q.entry_word(k)==W[:15]+'1' and W[15]=='0')
    need(q.exit_word(k)[-3:]=='010' and W[-3:]=='110')
    rows=defaultdict(list);fs=[]
    for f,d,h,bit in route(p,w):
        need(0<=d<len(mask))
        fs.append(f)
        rows[d].append((f,bit))
    need(set(rows)==set(range(len(mask))))
    need(min(fs)>=f0 and max(fs)==49)
    for d,line in rows.items():
        for a in range(d%2,24,2):
            # A copy translated by (24,0) has the same background mask.
            group=sorted((-v,i,b) for i,(v,b) in enumerate(line) if v%24==a)
            bit=int(mask[d])>>(((a-d)//2)%2)&1
            need(all(b==bit^(j%2) for j,(v,i,b) in enumerate(group)))
            # Any finite prefix of the visit list removed at lap zero
            # must have even parity. Check every distinct cut position.
            need(all(j%2==0 for j,(v,i,b) in enumerate(group) if j and v!=group[j-1][0]))
    # A normalized log is a mask plus all visits in their chronological
    # order, with the offset of this transverse cell removed.
    def log(i,j,f):
        return tuple(((int(mask[d]) if (f//2)%2==0 else int(swap(mask[d]))),
                      tuple((x-f,b) for x,b in rows[d]))for d in range(i,j))
    m=12*z.mult(q);d=(2 if q==ten else 10)
    L=log(0,91,0);R=log(127+m*k,len(mask),-d*k)
    if q==ten:
        A=log(91,103,0)
        B=tuple(log(91+12*i,103+12*i,-2*i)for i in range(1,k+1))
        C=log(103+12*k,127+12*k,-2*k)
    else:
        A=C=()
        B=tuple(log(91+36*i,127+36*i,-10*i)for i in range(k+1))
    need(len(set(B))<=1)
    return L,A,(B[0] if B else ()),C,R


def sections():
    for q in (ten,seven):
        ref=wake(1,q)
        for k in (0,1,2,3,4,7,12,41,68):
            b=wake(k,q)
            need(all(x==y for i,(x,y) in enumerate(zip(ref,b)) if i!=2 or k or q!=ten))
            lanes(k,q)
        for k in (0,1,2,3):
            for n in (0,1,2,3):
                w=W*2+q.entry_word(k)+q.cycle(k)*n+q.exit_word(k)+W*2
                need(g.runs45(w)==[(0,223),(len(w)-210,len(w))])
                for r in range(5,46):
                    h=lambda i,j:z.endscore(i,j,r,q)
                    b=h(0,0)+k*(h(1,0)-h(0,0))
                    need(g.windows(w,r)==b+n*g.cyclic(q.cycle(k),r))
                    need(g.cyclic(q.cycle(k),r)==z.increment(k,r,q))
        print(q.__name__,'wake logs, parity cuts, turns and all splices OK')
    for k in (0,1,2,4):
        for q in (ten,seven):
            for n in (0,1,2):
                board=z.seed(k,n,q)
                need(len(board)==z.closed(k,n,q)[0])
                need(max(max(abs(i),abs(j)) for i,j in board)==z.radius(k,n,q))
                if n==0:
                    # Divide by raw F at 0. All points with F>=0 move.
                    fixed={a for a in board if a[1]-a[0]-125-4*z.mult(q)*k<0}
                    drift=board-fixed
                need(board==fixed|{(x-12*n,y+12*n)for x,y in drift})
    print('two separate patches and radius OK')


def direct(k,n,q):
    rec=z.build(k,n,q)
    observed={c.cartesian(p,rec.base) for p in c.replay(rec)}
    need(observed==z.seed(k,n,q))
    need(rec.E==z.closed(k,n,q)[1])
    for r in (5,6,10,17,44,45,46,101,20000):
        need(rec.count(r)==z.exact(k,n,r,q))
    print('explicit read',q.__name__,k,n,len(observed),rec.E)


def compare():
    print('r V base extra first-strict')
    vs=(7,16,24,36,47,58,68,79,87,93,96,99,102,104,106,109,111,113,115,116)
    first=[]
    for r in range(6,46):
        v=vs[min(r,25)-6]
        a=z.increment(0,r);b=z.increment(1,r)-a
        need(55*v>a)
        t=(55*v-a)//(b-v)+1 if b>v else None
        print(r,v,a,b,t or '-')
        if t:
            first.append(t)
            need(z.increment(t,r)>v*(55+t))
            need(z.increment(t-1,r)<=v*(54+t))
    need(first==[41,29,32,55,68,90,124,185,272,422,762,3155])
    need(z.increment(0,10)==1370 and z.increment(1,10)==1435)
    need(z.increment(0,45)==2512 and z.increment(1,45)==2612)
    for k in (0,1,41,65,107,122,3155,10**400):
        for n in (0,1,10**500):
            for q in (ten,seven):
                t=26*(256+4*z.mult(q)*k+24*n)
                E=z.closed(k,n,q)[1]
                need(z.exact(k,n,t+17,q)==E and z.exact(k,n,t+16,q)<E)
                need(z.exact(k,n,45,q)==z.short(k,n,45,q))


examples={
  7740:'e3154fd0e056dd33fab4d202fe1a5ad1950f3dfc4975f4806a55bbf6f19b5fb1',
  7741:'a4a57236eac3bf121b7c9d800dff6fa4e27366918a9951a4a871be777fb6718a',
  7742:'04da6d8c066b1b20649a93dd79508e2bdf3dcf8481edea97fd377ed742f5cc1c',
  17533:'d79b384358d76b695c9e71d3fe9a796044720343a6c3b57aafda9ff2b90b87ef'}


def example(n,exe,hashes):
    k=107 if n==17533 else 65
    M,E,N5,N6,J=z.closed(k,n)
    s=Path(__file__).with_name('result%d.txt'%n).read_text(encoding='ascii').splitlines()
    need(s[0]==f'cells {M} E {E} N5 {N5} N6 {N6} N6-7*N5 {N6-7*N5}')
    need(s[1].startswith(f'steps {E+104} displacement -2 -2 phase 102 full future checks '))
    need([int(x) for x in s[2].split()[2:]]==[z.exact(k,n,i) for i in range(1,46)])
    t=26*(256+4*k+24*n)
    a=26*(148+2*k+24*n+2*(k%2))
    need(s[3]==f'lengths >=45 {a+17}x1 {t+14}x1 {t+16}x{20+2*k}')
    need(s[4]==f'N10-47*N5 {z.exact(k,n,10)-47*N5}' and s[5]=='PASS')
    if hashes or exe:
        blob=''.join(f'{x} {y}\n'for x,y in sorted(z.seed(k,n))).encode('ascii')
        need(hashlib.sha256(blob).hexdigest()==examples[n])
        if exe:
            with tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp)/'cells.txt'
                p.write_bytes(blob)
                runs=subprocess.check_output([str(exe.resolve()),str(p),str(E),str(N5),str(N6)],text=True)
                need(runs.splitlines()==s)
    print('predictions and transcript',k,n,M,E,s[4],flush=True)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--direct',action='store_true',help='additional uncompressed Python replays')
    ap.add_argument('--hashes',action='store_true',help='regenerate four large boards')
    ap.add_argument('--replay',type=Path,help='compiled replay executable for all four examples')
    a=ap.parse_args()
    highway()
    sections()
    compare()
    for n in examples:example(n,a.replay,a.hashes)
    if a.direct:
        for q in (seven,ten):
            for k,n in ((0,1),(1,0),(2,3),(4,2)):direct(k,n,q)
    print('PASS')
