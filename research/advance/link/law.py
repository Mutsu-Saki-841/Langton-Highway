"""Exact parameters and defect law for the family in this folder.

The default performs the finite symbolic checks. The query path does
not build the board or read a simulated trajectory: m, n, r may be huge.
"""
from functools import lru_cache
from construction import W,L,cycle,enter,leave,need
from growing import GO,BACK,R
import sys


@lru_cache(None)
def good(k):
    need(1<=k<=104)
    return {(W*2)[i:i+k] for i in range(104)}


def windows(w,k):
    q=good(k)
    return sum(w[i:i+k] not in q for i in range(len(w)-k+1))


def cyclic(w,k):
    return windows(w+w[:k-1],k)


def compact_turn(sign,A=8,V=8,Y=7):
    need(sign in (1,-1) and min(A,V,Y)>=7 and A%2==V%2==0 and Y%2==1)
    b='0' if sign==1 else '1'
    return (W[:11]+'1'+'10'*((A-2)//2)+'1'+b+'01'*((V-2)//2)+'0'+b+'10'*((Y-1)//2))


def time(m,n):
    need(m>=0 and n>=1)
    if not m:return 3472*n+32729
    return (3472+3028*m+416*m*m)*n+1664*m*m+28720*m+32535


def mass(m):
    return 448*m+270 if m else 369


def arm(m,n):
    return 26*(248+16*m+(20+4*m)*n)


def radius(m,n):
    return (10+2*m)*n+([165,181][m] if m<=1 else 134+42*m)


def total_turns(m):
    return 832*m+286 if m else 480


def short(m,n,r):
    # W runs cost nothing away from boundaries.
    if r<=4:return 0
    cap=1 if r==5 else 2
    links=4*m+4
    span=total_turns(m)
    ans=0
    for sign in (1,-1):
        z=compact_turn(sign)
        ans+=(links//2)*windows(W[1-r:]+z+W[:r-1],r)
        span-=(links//2)*len(z)
    need(span%2==0 and span>=0)
    ans+=span//2*cap
    # Last entry. Only the run (01)^a varies with m.
    pre=enter(-128)
    first=(GO if m else R)[:r-1]
    ans+=windows(W[1-r:]+pre+first,r)+8*m*cap
    # A full circuit. All pieces have length greater than r.
    if m:
        u=cyclic(cycle(1),r)
        laps=u+(m-1)*(cyclic(cycle(2),r)-u)
    else:laps=cyclic(cycle(0),r)
    ans+=n*laps
    # The final lap follows only the first 182 letters of L.
    ans-=windows(L+first,r)
    ans+=windows(L[:182]+(W[-2:]+W)[:r-1],r)
    return ans


def exact(m,n,r):
    need(m>=0 and n>=1 and r>=1)
    if r<=44:return short(m,n,r)
    T=arm(m,n)
    return time(m,n)-max(0,T+15-r)-(4*m+3)*max(0,T+17-r)-max(0,T+74-r)


def runs45(w):
    out=[]
    for i in range(len(w)-44):
        if w[i:i+45] in good(45):
            if out and out[-1][1]==i+44:out[-1]=(out[-1][0],i+45)
            else:out.append((i,i+45))
    return out


def coefficients(r):
    """N_r = A + B*m + C*n + D*m*n (m,n >= 1, 1<=r<=45)."""
    need(1<=r<=45)
    u=short(1,1,r);v=short(2,1,r)
    x=short(1,2,r);y=short(2,2,r)
    d=y-x-v+u
    return u-(v-u)-(x-u)+d,v-u-d,x-u-d,d


def check():
    need(len(good(20))==104)
    need('01010' not in good(5) and '10101' in good(5))
    need({'010101','101010'}.isdisjoint(good(6)))
    for sign in (1,-1):
        t=compact_turn(sign)
        need(runs45(W*2+t+W*2)==[(0,222),(208+len(t)-2,416+len(t))])
        for f in ((8,8,7),(36,8,37),(68,56,41)):
            z=compact_turn(sign,*f)
            h=W*2+z+W*2
            need(runs45(h)==[(0,222),(208+len(z)-2,416+len(z))])
            need(windows(h,5)==len(z)//2-11+sign)
            need(windows(h,6)==len(z)-21+3*sign)
    for m in [0,1,2,3]:
        for n in [1,2,3]:
            z=W*2+enter(-128-16*m)+cycle(m)*(n-1)+leave(m)+W*2
            need(runs45(z)==[(0,279),(len(z)-210,len(z))])
            need(short(m,n,45)==exact(m,n,45))
        pre=enter(-128-16*m)
        need(windows(W[-4:]+pre+cycle(m)[:4],5)==72+8*m)
        need(windows(W[-5:]+pre+cycle(m)[:5],6)==150+16*m)
    print('r A B C D')
    for r in range(1,46):
        a,b,c,d=coefficients(r)
        print(r,a,b,c,d)
        need(short(7,9,r)==a+7*b+9*c+63*d)
    need(coefficients(5)==(167,380,22,15))
    need(coefficients(6)==(330,764,95,54))
    for m in (0,1,2,5,10**100):
        for n in (1,9,10**101):
            T=arm(m,n)
            need(exact(m,n,T+73)==time(m,n)-1)
            need(exact(m,n,T+74)==time(m,n))
    print('PASS')


if __name__=='__main__':
    if len(sys.argv)>1:
        m,n,r=map(int,sys.argv[1:])
        print('initial black cells',mass(m),'radius',radius(m,n),'E',time(m,n))
        print('N_5',exact(m,n,5),'N_6',exact(m,n,6),'N_'+str(r),exact(m,n,r))
    else:check()

