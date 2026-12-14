"""Two translated finite patches producing an unbounded N6 - 7*N5.

Positions before normalization are F=x+y, D=x-y. The first lane goes
northeast. All inputs are integers k>=0, n>=0. Parameter k controls the
number of transverse pieces and n the number of complete return periods.
"""
from __future__ import annotations
from collections import Counter
from pathlib import Path
from functools import lru_cache
import argparse
from construction import W,route,move,Record,connector,lane_pose,replay,cartesian,need
from law import compact_turn,windows
import seven,ten


def mult(q):return 3 if q==seven else 1


def plan(k,q=ten):
    need(k>=0)
    data=q.lanes(k)
    N=len(data)
    need(N==16+mult(q)*k)
    back=[N-2,N-1]
    for i in range(N-3,-1,-1):
        s=data[i][1]
        if s==data[back[-1]][1]:
            j=len(data)
            # Extra straight lane beyond the entire target interval.
            data.append((220+12*mult(q)*k+12*(j-N),-s,'32102111223' if s<0 else '32211120123'))
            back.append(j)
        back.append(i)
    order=back[::-1]
    need(len(data)==22+(1+mult(q))*k and sorted(order)==list(range(len(data))))
    need([data[i][1] for i in order]==[1,-1]*(len(data)//2))
    need(order[-3:]==[N-3,N-1,N-2])
    return data,order


def design(k,n,q=ten):
    need(n>=0)
    low=-128-4*mult(q)*k
    high=128+24*n
    lane,o=plan(k,q)
    bottom=[lane_pose(u,low)for u in lane]
    top=[lane_pose(u,high)for u in lane]
    el=q.entry_pose(k)
    need((el[0]-bottom[o[-1]][0])%4==0 and el[1:]==bottom[o[-1]][1:])
    bottom[o[-1]]=el
    return low,high,o,bottom,top


def steps(k,n,q=ten):
    low,high,o,bottom,top=design(k,n,q)
    for r,i in enumerate(o):
        s=(-1 if r%2 else 1)
        a,b=(bottom[i],top[i]) if s==1 else (top[i],bottom[i])
        need(a[2]==2-s and a[1:]==b[1:] and (b[0]-a[0])%4==0)
        yield ('W',i),a,b,26*abs(a[0]-b[0])
        if i==o[-1]:return
        j=o[r+1]
        z=top[j]if s==1 else bottom[j]
        H=(high if s==1 else low)+s*(36+4*abs(i-j))
        yield ('turn',i,j),b,z,H


def build(k,n,q=ten):
    low,high,o,bottom,top=design(k,n,q)
    poses=[];pieces=[];t=0
    for tag,p,b,h in steps(k,n,q):
        if tag[0]=='W':w=W*(h//104)
        else:w=connector(p,b,h)
        poses.append((tag,t,p));pieces.append((tag,w))
        t+=len(w)
    pre=q.entry_word(k)
    poses.append((('entry',),t,q.entry_pose(k)));pieces.append((('entry',),pre))
    t+=len(pre)
    f,d,h=q.origin(k);B=t
    poses.append((('cycles',),t,(f,d,h)));pieces.append((('cycles',),q.cycle(k)*n))
    t+=n*(2512+(388 if q==seven else 100)*k)
    poses.append((('exit',),t,(f+24*n,d,h)));pieces.append((('exit',),q.exit_word(k)))
    t+=len(q.exit_word(k));E=t-2
    poses.append((('tail',),t,(38+24*n,-2,0)));pieces.append((('tail',),W*6))
    return Record(k,n,bottom[0],low,high,pieces,poses,B,E)


def local_values(k,n,q=ten):
    """Direct symbolic addition of all lane and connector lengths.
    The number of operations does not depend on the separation n."""
    turns=black=N5=N6=t=0
    for tag,p,b,h in steps(k,n,q):
        if tag[0]=='W':
            t+=h;black+=13
        else:
            sigma=(1 if p[2]==1 else -1)*(1 if tag[2]>tag[1] else -1)
            length=10+abs(h-p[0])+abs(b[1]-p[1])+abs(h-b[0])
            need(length%2==0)
            t+=length;turns+=length
            black+=length//2-7-sigma
            N5+=length//2-11+sigma
            N6+=length-21+3*sigma
    # Extra bits to start the return and depart on the last lap.
    black+=15
    p=2512+(388 if q==seven else 100)*k
    t+=len(q.entry_word(k))+p*n+len(q.exit_word(k))-2
    text=W+q.entry_word(k)+q.exit_word(k)+W
    N5+=windows(text,5)+n*(55+(7 if q==seven else 1)*k)
    N6+=windows(text,6)+n*(264+(50 if q==seven else 10)*k)
    return black,t,N5,N6,turns

@lru_cache(None)
def first(h):
    firsts={}
    for f,d,_,b in route((0,0,h),W*4):
        firsts.setdefault((f,d),b)
    return tuple(x for x in firsts if firsts[x])


def seed(k,n,q=ten):
    """Initial black cells only, no construction of the long runs."""
    black=set()
    def add(p):
        need(p not in black and (p[0]-p[1])%2==0)
        black.add(p)
    root=None
    for tag,p,b,h in steps(k,n,q):
        if root is None:root=p
        if tag[0]=='W':
            for df,dd in first(p[2]):add((p[0]+df,p[1]+dd))
        else:
            u=connector(p,b,h)
            s=2-p[2]
            seen=set((f,d) for f,d,_,_ in route((p[0]-16*s,p[1],p[2]),W*4))
            for f,d,_,bit in route(p,u):
                if (f,d)not in seen and bit:add((f,d))
                seen.add((f,d))
    for point in q.extra_black(k,n):add(point)
    return {cartesian(u,root)for u in black}



def closed(k,n,q=ten):
    """Exact M, E, N5, N6 and total connector length J in constant time."""
    need(isinstance(k,int) and isinstance(n,int) and k>=0 and n>=0)
    a=k%2
    if q==seven:
        return (40*k*k+712*k+2636-a,
                1328*k*k+34962*k+149353+50*a+(16240+2884*k)*n,
                40*k*k+652*k+2276-a+(55+7*k)*n,
                80*k*k+1320*k+4618-2*a+(264+50*k)*n,
                80*k*k+1380*k+4962-2*a)
    return (20*k*k+458*k+2636-a,
            248*k*k+16490*k+149353+50*a+(16240+1348*k)*n,
            20*k*k+429*k+2276-a+(55+k)*n,
            40*k*k+865*k+4618-2*a+(264+10*k)*n,
            40*k*k+896*k+4962-2*a)


def radius(k,n,q=ten):
    return 319+(38 if q==seven else 18)*k+12*n


@lru_cache(None)
def endscore(k,n,r,q=ten):
    need(k in (0,1) and n in (0,1) and 5<=r<=45)
    return windows(W+q.entry_word(k)+q.cycle(k)*n+q.exit_word(k)+W,r)


def short(k,n,r,q=ten):
    """All non-main-lane windows. No iteration over k or n."""
    if r<5:return 0
    links=21+(mult(q)+1)*k
    diff=2*k-1
    z=closed(k,n,q)[4]
    total=0
    for sign in (1,-1):
        c=(links+sign*diff)//2
        w=compact_turn(sign)
        total+=c*windows(W[1-r:]+w+W[:r-1],r)
        z-=c*len(w)
    need(z>=0 and z%2==0)
    total+=z//2*(1 if r==5 else 2)
    # The variable internal blocks all have length >=46. In the exit the
    # backward part occurs one more time. One suffix of L is interrupted.
    a,b,c,d=(endscore(i,j,r,q) for i,j in [(0,0),(1,0),(0,1),(1,1)])
    return total+a+k*(b-a)+n*(c-a)+k*n*(a-b-c+d)


def exact(k,n,r,q=ten):
    """N_r, even if k,n,r are too large to construct any trajectory."""
    need(k>=0 and n>=0 and r>=1)
    if r<45:return short(k,n,r,q)
    count=22+(1+mult(q))*k
    t=26*(256+4*mult(q)*k+24*n)
    last=26*(148+(10 if q==seven else 2)*k+24*n+2*(k%2))
    E=closed(k,n,q)[1]
    return (E-max(0,t+15-r)-(count-2)*max(0,t+17-r)-max(0,last+18-r))


def increment(k,r,q=ten):
    """Eventual increment per 24-level shift (one additional cycle)."""
    need(r>=1)
    return exact(k,1,min(r,45),q)-exact(k,0,min(r,45),q)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('k',type=int)
    parser.add_argument('n',type=int)
    parser.add_argument('r',type=int,nargs='*',default=[10])
    parser.add_argument('--seven',action='store_true',help='alternative 36-row cell')
    parser.add_argument('--save',type=Path,help='write sorted initial cells x y, north-facing start at the origin')
    args=parser.parse_args()
    k,n=args.k,args.n
    q=seven if args.seven else ten
    M,E,A,B,J=closed(k,n,q)
    print('mode',q.__name__,'k',k,'n',n,'initial black cells',M,'radius',radius(k,n,q))
    print('E',E,'N5',A,'N6',B,'N6-7*N5',B-7*A,'total link length',J)
    for r in args.r:
        print('N_'+str(r),exact(k,n,r,q),'eventual increment',increment(k,r,q))
    if args.save:
        board=seed(k,n,q)
        need(len(board)==M and max(max(abs(x),abs(y)) for x,y in board)==radius(k,n,q))
        args.save.write_text(''.join(f'{x} {y}\n' for x,y in sorted(board)),encoding='ascii',newline='\n')
        print('wrote',args.save)


if __name__=='__main__':
    main()
