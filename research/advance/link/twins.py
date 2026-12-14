"""All-length indistinguishability on true finite seeds.

A code is a nonempty sequence of nonnegative integers h[0] ... h[k].
Its sum is H. All weak compositions of H into k+1 parts give the
same number of black cells, radius, entry time and counts at every r.
The two finite patches are produced by the same ant at every separation.
"""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import argparse
import construction as c
import law as g
import sevenfold as z
from construction import W,swap,need,lane_pose,connector,move,cartesian,route
from sevenfold import ten
from catalog import standard_profiles
from core import certify


def param(code):
    need(code and all(isinstance(t,int)and t>=0 for t in code))
    k,H=len(code)-1,sum(code)
    return k,H,3*k+H,k+H,22+4*k+2*H,sum(i*x for i,x in enumerate(code))


def origin(code):
    k,H,d,q,N,P=param(code)
    return (-23-10*k-2*H,175+12*d,3)


def entry(code):
    k,H,d,q,N,P=param(code)
    return (-19-10*k-2*H,179+12*d,3)


def extra(code,n):
    f,d,_=entry(code)
    return {(f-3,d-3)}|{(28+24*n+t,r)for t,r in ten.TAIL|{(10,0)}}


def profile(code):
    k,H,d,q,N,P=param(code)
    prefix=0;parts=[ten.LEFT]
    for j,h in enumerate(code):
        block=ten.profile(h)[91:-78]
        parts.append(swap(block)if (j+prefix)%2 else block)
        prefix+=h
    parts.append(swap(ten.RIGHT) if q%2 else ten.RIGHT)
    return ''.join(parts)


def cycle(code):
    return (ten.R1+''.join(ten.B0+ten.B1*(1+h) for h in reversed(code))
            +ten.L+''.join(ten.G0+ten.G1*(1+h)+ten.G2 for h in code)+ten.R2)


def leave(code):
    k,H,d,q,N,P=param(code)
    return cycle(code)[:751+146*k+46*H]+'10'


def plan(code):
    k,H,d,q,N,P=param(code)
    T=16+d
    mask=profile(code)
    signs=standard_profiles()
    data=[(a,signs[mask[a:a+11]],mask[a:a+11])for a in range(8,189+12*d,12)]
    need(len(data)==T and len(mask)==205+12*d)
    need(''.join('+'if s==1 else '-'for _,s,_ in data)==
         '+--+++-'+''.join('+'*(2+h)+'-'for h in code)+'+----+')
    o=[]
    for i in list(range(T-2))+[T-1,T-2]:
        o.append(i)
        if i<T-3 and data[i][1]==data[i+1][1]:o.append(N-1-(len(o)-1-i))
    need(sorted(o)==list(range(N)))
    dirs={j:-data[i][1] for i,j in zip(o,o[1:])if j>=T}
    for j in range(T,N):
        data.append((8+12*j+20,dirs[j],'32102111223' if dirs[j]==1 else '32211120123'))
    need([data[j][1]for j in o]==[1,-1]*(N//2))
    return data,o


def padding(o,P):
    # Outer lower arcs first. A two-level lift adds four steps.
    lower=sorted(zip(o[1::2],o[2::2]),key=lambda x:-abs(x[0]-x[1]))
    a,b=divmod(20*P,len(lower))
    return {pair:2*(a+(i<b))for i,pair in enumerate(lower)}


def steps(code,n):
    k,H,d,q,N,P=param(code)
    need(isinstance(n,int) and n>=0)
    lo=-128-4*d-4*min(k,H);hi=128+24*n
    data,o=plan(code)
    pad=padding(o,P)
    low=[lane_pose(v,lo) for v in data]
    top=[lane_pose(v,hi) for v in data]
    low[o[-1]]=entry(code)
    for l,i in enumerate(o):
        s=data[i][1]
        a,b=(low[i],top[i])if s==1 else(top[i],low[i])
        need(a[1:]==b[1:] and a[2]==2-s and (a[0]-b[0])%4==0)
        yield ('W',i),a,b,26*abs(b[0]-a[0])
        if l==N-1:return
        j=o[l+1];r=top[j]if s==1 else low[j]
        roof=(hi if s==1 else lo)+s*(36+4*abs(j-i)+pad.get((i,j),0))
        yield ('turn',i,j),b,r,roof


def build(code,n):
    k,H,d,q,N,P=param(code)
    poses=[];pieces=[];t=0
    for tag,p,b,h in steps(code,n):
        if tag[0]=='W':w=W*(h//104)
        else:w=connector(p,b,h)
        poses.append((tag,t,p));pieces.append((tag,w))
        t+=len(w)
    pre=W[:15]+'1'
    poses.append((('entry',),t,entry(code)));pieces.append((('entry',),pre))
    t+=len(pre)
    f,u,h=origin(code);B=t
    poses.append((('cycles',),t,(f,u,h)));pieces.append((('cycles',),cycle(code)*n))
    t+=n*(2512+388*k+100*H)
    poses.append((('exit',),t,(f+24*n,u,h)));pieces.append((('exit',),leave(code)))
    t+=len(leave(code));E=t-2
    poses.append((('tail',),t,(38+24*n,-2,0)));pieces.append((('tail',),W*6))
    return c.Record(k,n,poses[0][2],-128-4*d-4*min(k,H),128+24*n,pieces,poses,B,E)


def seed(code,n):
    cells=set()
    root=None
    for tag,p,b,h in steps(code,n):
        if root is None:root=p
        if tag[0]=='W':
            cells.update((p[0]+f,p[1]+d)for f,d in z.first(p[2]))
        else:
            w=connector(p,b,h)
            # Bits after the first 13 are read on new cells.
            for j,(f,d,_,bit)in enumerate(route(p,w)):
                if j>=13 and bit:cells.add((f,d))
    cells.update(extra(code,n))
    return {cartesian(v,root)for v in cells}


def constants(k,H,n):
    need(k>=0 and H>=0 and n>=0)
    d,q=3*k+H,k+H
    N=22+d+q
    # Index distance before balancing is A - 4*P.
    A=4*k*k+8*k*H+2*H*H+51*k+35*H+150
    J=82*(N-1)+20*A+40*(q+6)-4*(2*q-1)-4-2*(q%2)
    T=26*(256+4*d+4*min(k,H)+24*n)
    last=26*(148+10*k+2*H+24*n+2*(q%2))
    p=2512+388*k+100*H
    return N,J,T,last,p


def closed(k,H,n):
    N,J,T,last,p=constants(k,H,n)
    diff=2*(k+H)-1
    mass=13*N+J//2-7*(N-1)-diff+15
    radius=319+38*k+18*H+2*min(k,H)+12*n
    E=(N-1)*T+last+J+767+146*k+46*H+p*n
    n5=J//2-11*(N-1)+diff+27+4*k+H+(55+7*k+H)*n
    n6=J-21*(N-1)+3*diff+100+18*k+5*H+(264+50*k+10*H)*n
    return mass,radius,E,n5,n6


def exact(k,H,n,r):
    N,J,T,last,p=constants(k,H,n)
    need(r>=1)
    if r<5:return 0
    if r>=45:
        E=closed(k,H,n)[2]
        return E-max(0,T+15-r)-(N-2)*max(0,T+17-r)-max(0,last+18-r)
    # For both end families the same fixed links are present. Subtract
    # the base once. The mixed term in J is 160*k*H, plus 4 when k,H are both odd.
    return (z.short(k,n,r,z.seven)+z.short(H,n,r,ten)-z.short(0,n,r,ten)
            +(80*k*H+2*(k%2)*(H%2))*(1 if r==5 else 2))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('code',help='comma-separated nonnegative integers, e.g. 1,0,2,0')
    parser.add_argument('n',type=int)
    parser.add_argument('r',type=int,nargs='*',default=[10])
    parser.add_argument('--save',type=Path,help='write the sorted Cartesian seed')
    args=parser.parse_args()
    code=tuple(map(int,args.code.split(',')));n=args.n
    k,H,d,q,N,P=param(code)
    a,b,E,n5,n6=closed(k,H,n)
    print('k',k,'H',H,'P',P,'mass',a,'radius',b,'E',E,'N5',n5,'N6',n6)
    for r in args.r:print('N_'+str(r),exact(k,H,n,r))
    if args.save:
        board=seed(code,n)
        need(len(board)==a and max(max(abs(x),abs(y)) for x,y in board)==b)
        args.save.write_text(''.join(f'{x} {y}\n'for x,y in sorted(board)),encoding='ascii',newline='\n')
        print('wrote',args.save)


if __name__=='__main__':
    main()
