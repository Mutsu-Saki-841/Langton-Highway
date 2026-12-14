"""Independent finite checks for CLOCK.md. Standard library only."""
from collections import Counter
from functools import lru_cache

DIR=((0,1),(1,0),(0,-1),(-1,0))


def check(ok):
    if not ok:
        raise ArithmeticError("clock check failed")


@lru_cache(None)
def u(r):
    if r<=2:
        return 0
    return 2*u(r-1)+u(r-3)+(1 if r==3 else 2)


def board(r):
    return u(r+3)+2*u(r+2)-u(r)


def end(r):
    return u(r+2)+u(r+1)+u(r)


def exc(r):
    return u(r+1)+u(r)


def square_bound(n):
    return n+sum((n-r)*board(r) for r in range(1,n))+2*end(n)+8*exc(n-1)


def verify(path,head,turn,center):
    """path includes final position, head includes final incoming heading."""
    T=len(turn)
    check(len(path)==T+1==len(head))
    delta=Counter()
    for z,b in zip(path,turn):
        delta[z]+=1-2*b
        check(abs(delta[z])<=1)
    s=[x+y-center for x,y in path]
    S=[x+y-center for (x,y),v in delta.items() if v]
    rhs=sum(board(r)+board(-r) for r in S)
    rhs+=2*end(abs(s[0])+1)+2*end(abs(s[-1]))
    rhs+=8*exc(abs(s[0])+1)+8*exc(abs(s[-1])+2)
    check(2*T<=rhs)
    par=(sum(path[0])+head[0])%2
    total=0
    for sign in (1,-1):
        levels=[sign*k for k in s]
        d=[sign*(1 if h<2 else -1) for h in head]
        z=Counter()
        g=Counter()
        area=Counter(levels[:-1])
        L=Counter()
        E=Counter()
        V=Counter()
        for (x,y),b in delta.items():
            L[sign*(x+y-center)]+=(-1 if (x+y+par)%2 else 1)*b
        for j in (0,-1):
            E[levels[j]+int(d[j]<0)]+=(-2 if j==0 else 2)*d[j]
        for t,(r,a,b) in enumerate(zip(levels,d,d[1:])):
            check(levels[t+1]==r+b)
            if a<0 and b>0:
                V[r]+=1
                g[r+1]+=1
                g[r+2]+=1
            if a>0 and b<0:
                if t<2 or t>=T-2:
                    z[r]+=1
                else:
                    g[r]-=1
        # Equivalent to G being a sum of monomials and positive first differences.
        tail=0
        for k in sorted(g,reverse=True):
            tail+=g[k]
            check(tail>=0)
        low=min(levels)-1
        high=max(levels)+4
        for k in range(low,high+1):
            check(E[k]==L[k]+L[k-1]+area[k-1]-3*area[k]+4*(V[k]+V[k-1]))
            left=area[k-3]-2*area[k-2]-area[k]
            right=L[k]-2*L[k-2]-L[k-3]+E[k]+E[k-1]+E[k-2]
            right+=4*(z[k]-g[k]+z[k-1]-g[k-1])
            check(left==right)
            total+=u(k)*left
    check(total==2*T)


def paths(depth):
    points=[(0,0)]
    heading=[0]
    bits=[]
    paint={}
    count=0

    def rec():
        nonlocal count
        if len(bits)==depth:
            verify(points,heading,bits,0)
            count+=1
            return
        x,y=points[-1]
        prev=paint.get((x,y))
        for b in (0,1) if prev is None else (prev,):
            paint[x,y]=1-b
            h=(heading[-1]+1-2*b)%4
            dx,dy=DIR[h]
            points.append((x+dx,y+dy))
            heading.append(h)
            bits.append(b)
            rec()
            points.pop()
            heading.pop()
            bits.pop()
        if prev is None:
            del paint[x,y]
        else:
            paint[x,y]=prev
    rec()
    return count


def square(n):
    count=longest=0
    bound=square_bound(n)
    for start in range(n*n):
        for direction in range(4):
            for mask in range(1<<(n*n)):
                x,y=start%n,start//n
                h=direction
                points=[(x,y)]
                heads=[h]
                turns=[]
                while 0<=x<n and 0<=y<n:
                    check(len(turns)<bound)
                    bit=1<<(y*n+x)
                    b=int(bool(mask & bit))
                    mask^=bit
                    h=(h+1-2*b)%4
                    dx,dy=DIR[h]
                    x,y=x+dx,y+dy
                    points.append((x,y))
                    heads.append(h)
                    turns.append(b)
                verify(points,heads,turns,n-1)
                count+=1
                longest=max(longest,len(turns))
    print("side",n,"states",count,"maximum",longest,"bound",bound)


if __name__=="__main__":
    for k in range(-8,48):
        check(0<=u(k)<=u(k+1))
        check(u(k+3)-2*u(k+2)-u(k)==(2 if k>0 else int(k==0)))
    print("Physical words of length 14",paths(14))
    for n in range(1,4):
        square(n)
    print("Bounds through side 12",[square_bound(n) for n in range(1,13)])

