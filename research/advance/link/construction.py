"""An explicit family on finite black sets, starting north after normalization.

Internal coordinates are (F,D)=(x+y,x-y) with h=0,1,2,3 for N,E,S,W.
All times and slices are zero-based. The old-lane templates come from
the separate four-piece period certificate. No orbit data are read.
"""
from __future__ import annotations
import sys
from pathlib import Path
from collections import Counter
from dataclasses import dataclass
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'five-other'/'narrow'/'cycles'))
from growing import lanes,cycle,L
from core import W, need, DELTA, swap


def order(m):
    """Indices of the lanes in chronological order, from 1 or 4 to 0."""
    if not m:return [1,2,3,4,0]
    a=[4]
    for i in range(1,m):a.extend([4*i+3,4*i+4])
    a.append(3)
    for i in range(1,m):a.extend([4*i+1,4*i+2])
    return a+[4*m+1,2,1,4*m+2,4*m+3,4*m+4,0]


def route(p,w):
    f,d,h=p
    for b in w:
        yield f,d,h,int(b)
        h=(h+1-2*int(b))%4
        dx,dy=DELTA[h]
        f+=dx+dy;d+=dx-dy


def move(p,w):
    f,d,h=p
    for b in w:
        h=(h+1-2*int(b))%4
        dx,dy=DELTA[h]
        f+=dx+dy;d+=dx-dy
    return f,d,h


def leg(p,t,axis):
    """Advance monotonically in F (0) or D (1), in the permitted parity."""
    f,d,h=p;w=[]
    u=f if not axis else d
    sign=1 if t>u else -1
    for _ in range(abs(t-u)):
        e=(1 if d%2==0 else -1)
        df=sign if axis==0 else sign*e
        dd=df*e
        g=(0 if d%2 else 1)+(2 if df<0 else 0)
        need((g-h)%2==1)
        w.append(str(int((g-h)%4==3)))
        h=g;f+=df;d+=dd
    return (f,d,h),''.join(w)


def connector(p,q,H):
    # Higher than both lanes at the upper end, lower at the lower end.
    s=1 if p[2]==1 else -1
    need(p[2] in (1,3) and q[2]==2+s and H%2==0)
    x=move(p,W[:11])
    need(x==(p[0]+s,p[1]+s,1+s))
    a,w=leg(x,H,0)
    b,v=leg(a,q[1]+s,1)
    y,z=leg(b,q[0],0)
    need(y==q)
    return W[:11]+w+v+z


def lane_pose(lane,t):
    a,s,mask=lane
    base='32102111223' if s==1 else '32211120123'
    need(mask==base or mask==swap(base))
    d=a+5+2*s
    f=t+(d+2*(mask!=base)-t)%4
    return f,d,2-s


def enter(k):
    need(k<=0 and not k%4)
    return W[:71]+'1011'+'01'*((12-k)//2)+'01111'+L[393:]


def leave(m):
    w=cycle(m)
    need(w.endswith(L) and L[181:183]=='00' and W[101:]=='110')
    return w[:-257]+'10'


@dataclass
class Record:
    m:int
    n:int
    base:tuple
    k:int
    high:int
    pieces:list
    poses:list
    B:int
    E:int
    @property
    def word(self):return ''.join(t for _,t in self.pieces)
    def count(self,r):
        return count(self.word,self.E,r)


def make(m,n):
    need(isinstance(m,int) and isinstance(n,int) and m>=0 and n>=1)
    s=10+2*m
    k=-128-16*m
    high=2*s*n+128
    strip=lanes(m);o=order(m)
    need(sorted(o)==list(range(5+4*m)))
    need([strip[i][1]for i in o]==[-1,1]*(2+2*m)+[-1])
    low=[lane_pose(v,k+8) for v in strip]
    top=[lane_pose(v,high) for v in strip]
    need(low[0]==(k+9,9,3))
    base=top[o[0]]
    pos=base;t=0;pieces=[];poses=[]
    def put(name,w,q):
        nonlocal t,pos
        poses.append((name,t,pos))
        pieces.append((name,w))
        t+=len(w)
        pos=q
    for j,i in enumerate(o):
        sig=strip[i][1]
        a,b=(low[i],top[i]) if sig==1 else (top[i],low[i])
        need(pos==a and a[1:]==b[1:] and (b[0]-a[0])%4==0)
        put(('W',i),W*(abs(a[0]-b[0])//4),b)
        if not i:break
        q=o[j+1];target=top[q] if sig==1 else low[q]
        H=(high if sig==1 else k+8)+sig*(36+4*abs(i-q))
        put(('turn',i,q),connector(b,target,H),target)
    a=enter(k)
    need(move(pos,a)==(13,31,1))
    put(('entry',),a,(13,31,1))
    B=t;v=cycle(m)
    need(len(v)==872+428*m)
    put(('cycles',),v*(n-1),(13+2*(n-1)*s,31,1))
    a=leave(m)
    end=(10+2*n*s,-2,0)
    need(move(pos,a)==end)
    put(('exit',),a,end)
    E=t-2
    need(E==B+n*len(v)-257)
    put(('tail',),W*6,move(end,W*6))
    return Record(m,n,base,k,high,pieces,poses,B,E)

def replay(record,stats=False):
    state={};initial=set();src={};hist=Counter()
    for (name,w),(tag,t0,pos) in zip(record.pieces,record.poses):
        need(name==tag)
        for t,(f,d,h,b) in enumerate(route(pos,w),t0):
            x=f,d
            if x in state:
                if b!=state[x]:
                    raise ValueError((record.m,record.n,'nonalternating',t,name,x,h,b,src[x]))
            elif b:
                initial.add(x);hist[name[0]]+=1
            state[x]=1-b
            src[x]=(t,name,b)
        exp=move(pos,w)
        if name!=('tail',):
            j=record.poses.index((tag,t0,pos))
            need(record.poses[j+1][2]==exp)
    need(len(record.word)==record.E+2+624)
    need(record.word[record.E-1]!=W[-3] and record.word[record.E:]==W[-2:]+W*6)
    if stats:print('black by first read',dict(hist))
    return initial


def cartesian(q,base):
    """Shift to the first ant position and rotate to face north."""
    f,d=q
    f-=base[0];d-=base[1]
    need((f-d)%2==0)
    x,y=(f+d)//2,(f-d)//2
    for i in range(base[2]):x,y=-y,x
    return x,y


def count(word,E,r):
    """N_r for a finite prefix and the perpetual W phase at time E."""
    need(r>=1)
    if r>=E+21:return E
    if r<=20:
        s=word[:E+r-1];ok={(W*2)[i:i+r]for i in range(104)}
        return sum(s[i:i+r] not in ok for i in range(E))
    # From 20 letters the starting phase is unique.
    phase={(W*2)[i:i+20]:i for i in range(104)}
    need(len(phase)==104)
    last=(len(W)-2,10**100)
    total=0
    for i in range(E-1,-1,-1):
        j=phase.get(word[i:i+20])
        if j is None:last=(None,0)
        elif last[0]==(j+1)%104:last=j,last[1]+1
        else:last=j,20
        total+=int(last[1]<r)
    return total

