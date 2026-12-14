"""Hammersley--Welsh decomposition for physical ant readings.

All poses are (x,y,h), h=0,1,2,3 for north,east,south,west.
The last pose in a path is the next site, not yet read.
"""
from random import Random
from pathlib import Path
import argparse

W=('1011000011011000011000011010000101111000010010000111'
   '1010000100001111010000101100111100110000110010110110')
DELTA=((0,1),(1,0),(0,-1),(-1,0))
def need(t,msg=None):
    if not t:raise ValueError(msg)
def F(p):return p[0]+p[1]
def D(p):return p[0]-p[1]
def flip(w):return w.translate(str.maketrans('01','10'))
def rc(w):return flip(w[::-1])
def step(p,b):
    x,y,h=p;h=(h+1-2*int(b))%4
    a,d=DELTA[h]
    return x+a,y+d,h
def path(w,h=0):
    p=(0,0,h);v=[p]
    for b in w:
        p=step(p,b)
        v.append(p)
    return v

def simulate(w,h=0):
    v=path(w,h);state={};first=set()
    for p,b in zip(v,w):
        q=p[:2]
        if q in state:need(state[q]!=b,(w,h,p))
        elif b=='1':first.add(q)
        state[q]=b
    return v,first,state
def strong(w):
    s=list(map(F,simulate(w)[0]))
    return min(s)==0 and max(s[:-1])<s[-1]

def concatenate(a,b):
    # Heights are relative to the initial ant. Reflected input has
    # complementary read bits, on the same sequence of F-levels.
    return a+(flip(b)if len(a)%2 else b)


def normalize(w,ih):
    """Supply a bridge and three bits of inverse information."""
    hi=len(w)-1
    v=path(w,ih)
    sign=1 if F(v[hi])>0 else -1
    heading=(ih+(2 if sign==-1 else 0))%4
    target=(v[1][2]+(2 if sign==-1 else 0))%4
    need(target<2)
    left=str(int(target==0))
    # Incoming positive and perpendicular to target.
    incoming=1-target
    need(incoming==heading or incoming==(heading+2)%4)
    last_in=(v[hi][2]+(2 if sign==-1 else 0))%4
    need(last_in in (0,1))
    right=str(last_in)
    x=left+w[1:-1]+right
    if incoming:x=flip(x)
    need(strong(x))
    need(list(map(F,path(x)[:-1]))==[sign*F(p)for p in v[:-1]])
    return x,(w[0],w[-1],incoming)


def side(w,h):
    if len(w)==1:return w,[],[]
    v=path(w,h)
    heights=[F(p)for p in v[:-1]]
    need(min(heights)==0)
    k=0;peak=1
    spans=[];codes=[];out=''
    while k<len(w)-1:
        j=max(range(k,len(w)),key=lambda i:(peak*heights[i],i))
        need(j>k)
        span=abs(heights[j]-heights[k])
        if spans:need(span<=spans[-1])
        if len(spans)>1:need(span<spans[-1])
        a,c=normalize(w[k:j+1],v[k][2])
        spans.append(span);codes.append(c)
        out=concatenate(out,a)
        k=j;peak*=-1
    need(strong(out)and sum(spans)<len(w))
    return out,spans,codes


def pack(w):
    need(w)
    v=simulate(w)[0]
    j=min(range(len(w)),key=lambda i:F(v[i]))
    a=side(rc(w[:j+1]),(v[j+1][2]+2)%4)
    b=side(w[j:],v[j][2])
    bridge='';info=[]
    for s,d,c in (a,b):
        if d:
            bridge=concatenate(bridge,s)
            info.append((d,c,''))
        else:info.append(([],[],s))
    need(not bridge or strong(bridge))
    return bridge,info


def unpack(bridge,info):
    heights=list(map(F,path(bridge)))
    i=0;pieces=[]
    for ds,cs,s in info:
        if not ds:pieces.append(s);continue
        out=''
        for d,(a,b,c)in zip(ds,cs):
            j=heights.index(heights[i]+d+1,i+1)
            raw=bridge[i:j]
            if c^(i%2):raw=flip(raw)
            u=a+raw[1:-1]+b
            need(not out or out[-1]==u[0])
            out+=u[1:]if out else u
            i=j
        pieces.append(out)
    need(i==len(bridge))
    l,r=pieces
    need(rc(l)[-1]==r[0])
    return rc(l)+r[1:]


def certify(u,a,h=0):
    """Verify physicality and minimum mass for u W_a^infinity, E=len(u).

    Check a period's local read histories on every forward translate.
    Only past events and first black reads up to the first eight periods
    can require nonwhite initial data. The final check proves this claim
    afresh for the given input. ValueError means failure of a test.
    """
    e=len(u)
    t=(W*2)[a:a+104]
    need(not e or u[-1]!=t[-1])
    z=u+t*8;v,I,state=simulate(z,h)
    x,y,g=v[-1]
    tour=[(x+s,y+d,j)for s,d,j in path(t,g)]
    dx,dy=F(tour[-1])-F(tour[0]),D(tour[-1])-D(tour[0])
    need(tour[-1][2]==g and sorted([abs(dx),abs(dy)])==[0,4])
    tape={(p,q) for (p,q),b in state.items()if b=='0'}
    start=tape.copy()
    low={}
    for (p,q,_),b in zip(tour,t):
        need(((p,q)in tape)==(b=='1'))
        tape.symmetric_difference_update({(p,q)})
        i,j=p+q,p-q
        key=(j,i%4)if dx else (i,j%4)
        low[key]=min(low.get(key,10**20),dx*i+dy*j)
    delta=(dx+dy)//2,(dx-dy)//2
    for p,q in start^{(p-delta[0],q-delta[1])for p,q in tape}:
        i,j=p+q,p-q
        key=(j,i%4)if dx else (i,j%4)
        need(key not in low or dx*i+dy*j<low[key])
    for _ in range(h):I={(-y,x)for x,y in I}
    return I


def finish(w):
    need(not w or strong(w))
    u=w+str(len(w)%2)
    phase=21 if len(u)%2==0 else 102
    seed=certify(u,phase)
    return u,phase,seed


def words(n):
    board={}
    def visit(w,p):
        if len(w)==n:yield w;return
        k=p[:2];old=board.get(k)
        for b in '01':
            if b==old:continue
            board[k]=b
            yield from visit(w+b,step(p,b))
        if old is None:del board[k]
        else:board[k]=old
    yield from visit('',(0,0,0))


def audit(limit):
    need(len({(W+W)[i:i+20]for i in range(104)})==104)
    for a,h in ((21,0),(102,1)):
        t=(W+W)[a:a+104]
        v,I,S=simulate(t*8,h)
        need(min(F(p)for p in v)==0)
        need((F(v[-1]),D(v[-1]),v[-1][2])==(32,0,h))
        need(len(I)==14)
    finish('')
    tally=[]
    for n in range(1,limit+1):
        A=B=I=0
        for w in words(n):
            A+=1
            need(unpack(*pack(w))==w)
            if not strong(w):continue
            B+=1
            h=list(map(F,path(w)))
            if not any(max(h[:j])<h[j]==min(h[j:]) for j in range(1,n)):I+=1
            if n<=8:finish(w)
        tally.append((n,A,B,I))
        print(n,A,B,I,flush=True)
    rng=Random(127)
    for m in (60,250,610,1234):
        for _ in range(50):
            p=(0,0,0);last={};w=''
            for j in range(m):
                x=p[:2];b=flip(last[x]) if x in last else rng.choice('01')
                w+=b;last[x]=b;p=step(p,b)
            sb=pack(w)
            need(unpack(*sb)==w)
            finish(sb[0])
    return tally


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--limit',type=int,default=14)
    a.add_argument('--word',help='unfold this physical word into a bridge and certify a finite seed')
    a.add_argument('--save',type=Path)
    args=a.parse_args()
    if args.word is None:
        print('n A B I')
        audit(args.limit)
    else:
        need(set(args.word)<=set('01'))
        b,z=pack(args.word)
        need(unpack(b,z)==args.word)
        u,phase,seed=finish(b)
        print('bridge',b,'decoding data',z)
        print('read',u,'phase',phase,'mass',len(seed))
        if args.save:args.save.write_text(''.join('%d %d\n'%t for t in sorted(seed)),encoding='ascii',newline='\n')
    print('PASS')

