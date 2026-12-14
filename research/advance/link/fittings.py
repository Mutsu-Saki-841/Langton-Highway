"""Highway turns with optional one-cell changes on two separating patches.

The coordinate system before normalization is F=x+y, D=x-y. All indices
are zero based. Each of the 3*h+2 independent changes removes one initially
black site. No target trajectory is simulated to place the long W runs.
"""
from pathlib import Path
from dataclasses import dataclass
from functools import cache
from collections import Counter
from construction import W,cartesian,route,move,lane_pose,swap,need
from law import cyclic,windows
import compact as c

ROOT=Path(__file__).resolve().parent
L,X,A,Z,P,Q,R=[ln.split()[1]for ln in (ROOT/'fittings.txt').read_text(encoding='ascii').splitlines()]
U=(P,Q,R)

def switch_word(h,number):
    if type(number) is int:
        need(0<=number<=3*h+2,'bad switch count')
        return '1'*number+'0'*(3*h+2-number)
    need(len(number)==3*h+2 and set(number)<={'0','1'},'bad switch vector')
    return number

def schedule(h):
    need(h>=1)
    out=[x for j in range(h+1) for x in (1-j,j+2)]
    out.extend((h+3,h+5,h+4))
    return out

def design(h):
    mask=c.profile(h)
    data={}
    for i in schedule(h):
        if i>=0:
            a=6+12*i
            s=-1 if i in (0,1,h+3,h+4) else 1
            w=mask[a:a+11]
        else:
            a=12*i-2
            s=-1
            w=swap(c.NEG) if (-i-1)%2 else c.NEG
        data[i]=(a,s,w)
    return data

@dataclass(frozen=True)
class Turn:
    src:tuple
    dst:tuple
    i:int
    j:int
    kind:str
    copies:int
    bits:str

    def parts(self):
        if self.kind in ('A','Z'):
            return (A if self.kind=='A' else Z,)
        v=[R if b=='1' else Q for b in self.bits]
        return (P if self.kind=='PY' else v[0],W*self.copies,v[-1])

    def word(self):
        return ''.join(self.parts())

    def length(self):
        if self.kind in ('A','Z'):return 220 if self.kind=='A' else 124
        return (356 if self.kind=='PY' else 350)+104*self.copies


def layout(h,n,bits=0):
    need(h>=1 and n>=0)
    m=h-1;lo=-24-2*h-2*(h%2);hi=40+16*n+8*m
    data=design(h)
    bits=iter(switch_word(h,bits))
    order=schedule(h)
    turns=[]
    for i,j in zip(order,order[1:]):
        s=data[i][1]
        need(s==-data[j][1])
        plane=(hi if s>0 else lo)+s*32*abs(i-j)
        f,d,a=lane_pose(data[i],plane)
        g,e,b=lane_pose(data[j],plane)
        delta=s*(e-d)
        if delta==-16:
            kind,copies,value,D='A',0,'',4
        elif delta==8:
            kind,copies,value,D='Z',0,'',0
        elif (g-f)%4==2:
            kind,copies,value,D='YY',(-16-delta)//4,next(bits)+next(bits),6
            need(-delta==16+4*copies and copies>=3)
        else:
            kind,copies,value,D='PY',(-20-delta)//4,next(bits),4
            need(-delta==20+4*copies and copies>=5)
        need((f+s*D-g)%4==0)
        turns.append(Turn((f,d,a),(f+s*D,e,b),i,j,kind,copies,value))
    need(not any(bits))
    start=(hi+1,21,3)
    end=(3-2*h,57+12*h,3)
    lanes=list(zip([start]+[a.dst for a in turns],[a.src for a in turns]+[end]))
    for (p,q),i in zip(lanes,order):
        s=data[i][1]
        need(p[1:]==q[1:] and s*(q[0]-p[0])>=40 and (q[0]-p[0])%4==0)
    return lanes,turns


def fresh(p,w,skip=0):
    state={};out=set()
    for j,(f,d,h,b)in enumerate(route(p,w)):
        if (f,d) in state:need(b!=state[f,d],('alternation',p,j,(f,d)))
        elif b and j>=skip:out.add((f,d))
        state[f,d]=b
    return out


@cache
def around(w):
    # Initial black sites needed by a single elbow at (0,0,1), with
    # four complete copies on both sides, relative to that pose.
    return frozenset(fresh((-16,0,1),W*4+w+W*4,416))


def local_sites(turn):
    s=1 if turn.src[2]==1 else -1
    f,d,_=turn.src
    def at(x,y):return f+s*x,d+s*y
    if turn.copies<=5:
        return {at(x,y)for x,y in around(turn.word())}
    # Horizontal copies advance four rows each. Rotate the second
    # elbow a quarter-turn, mapping (F,D) to (D,-F).
    y=R if turn.bits[-1]=='1'else Q
    w=P if turn.kind=='PY'else (R if turn.bits[0]=='1'else Q)
    u,v,_=move((0,0,1),w)
    v-=4*turn.copies
    return ({at(x,t)for x,t in around(w)}|
            {at(u+t,v-x)for x,t in around(y)})


def raw(h,n,bits=0):
    lanes,turns=layout(h,n,bits)
    m=h-1
    f,d,_=lanes[0][0];root=(f,d+2,1)
    out=fresh(root,L+W*4)
    for t in turns:
        z=local_sites(t)
        need(out.isdisjoint(z))
        out.update(z)
    out.add((-2*h,54+12*h))
    out.update({(16+16*n,0),(16+16*n,-2)})
    out.update((f+6+16*n+6*m,d-2-12*m)for f,d in c.TAIL)
    need(len(out)==costs(h,n,bits)[0],('mass',len(out),costs(h,n,bits)))
    return out,root


def seed(h,n,bits=0):
    field,root=raw(h,n,bits)
    return {cartesian(x,root)for x in field}


def costs(h,n,bits=0):
    need(h>=1 and n>=0)
    t=switch_word(h,bits).count('1')
    return (36*h+77-t,
            3*h+17+t+(18+h)*n,
            17*h+57+3*t+(92+10*h)*n,
            115*h+261+6*t+(447+65*h)*n)


def post(h,n):
    return c.ENTRY+c.cycle(h)*n+c.last(h)+'10'+X*(h-1)


def duration(h,n):
    lanes,turns=layout(h,n)
    return (142+sum(26*abs(p[0]-q[0])for p,q in lanes)+sum(t.length()for t in turns)
            +291+46*h+54*(h-1)+(920+100*h)*n)


def trace(h,n,bits=0):
    lanes,turns=layout(h,n,bits)
    w=[L]
    for k,(p,q) in enumerate(lanes):
        w.append(W*(abs(q[0]-p[0])//4))
        if k<len(turns):w.append(turns[k].word())
    w.append(post(h,n))
    return ''.join(w)


def Etime(h,n):
    return 4472*h*h+(10894+104*(h%2))*h+16581+(932*h+3000)*n

def radius(h,n):
    return 43*h+55+3*(h==1)+8*n

def price(h,b):
    """At price b choose as many deletions as possible."""
    need(h>=8)
    s=h+18;d=3*h+2
    n=(b-3*h-17-d+s-1)//s
    t=b-3*h-17-s*n
    need(n>=0 and 2*h-15<=t<=d,'b below 5h+2')
    return n,t

def extremes(h,r):
    """First uniform strict inequality, with the default switch choice."""
    p,k=(7,33)if r==6 else(47,258)
    a=2 if r==6 else 3
    slope=costs(h,1)[a]-costs(h,0)[a]-p*(h+18)
    need(h>=8 and r in (6,10) and slope>0)
    bad=[]
    for t in range(2*h-15,3*h+3):
        c=costs(h,0,t)
        n=(p*c[1]+k-c[a])//slope
        b=c[1]+n*(18+h)
        need(price(h,b)==(n,t))
        bad.append(b)
    return max(bad)+1

def display(h,n,bits,path=None):
    M,b,g,v=costs(h,n,bits)
    print('h n t',h,n,switch_word(h,bits).count('1'),'M R E',M,radius(h,n),Etime(h,n))
    print('N5 N6 N10',b,g,v,'over 7b+33, 47b+258',g-7*b-33,v-47*b-258)
    if path is not None:
        field=seed(h,n,bits)
        need(len(field)==M and max(max(abs(x),abs(y))for x,y in field)==radius(h,n))
        path.write_text(''.join('%d %d\n'%v for v in sorted(field)),encoding='ascii',newline='\n')
        print('wrote',path)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('h',type=int)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--n',type=int,help='separation parameter')
    g.add_argument('--price',type=int,help='exact five-window target b')
    p.add_argument('--bits',help='a binary string of length 3h+2')
    p.add_argument('--t',type=int,help='use the first t switches')
    p.add_argument('--save',type=Path,help='write Cartesian sites')
    a=p.parse_args()
    if a.price is not None:
        need(a.bits is None and a.t is None)
        n,t=price(a.h,a.price)
    else:
        need(a.t is None or a.bits is None)
        n,t=a.n,a.bits if a.bits is not None else a.t or 0
    display(a.h,n,t,a.save)
