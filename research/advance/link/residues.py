"""Adjust a single exterior turn of COMPACT to prescribe N5 exactly."""
from pathlib import Path
from tempfile import TemporaryDirectory
from construction import route,move,connector,cartesian,need
from law import compact_turn
from compact_counts import c,exact
import subprocess,argparse

def make(h,n,j):
    need(h>=1 and n>=0 and j>=0)
    board=c.seed(h,n)
    lanes,turns=c.design(h,n)
    p=lanes[2][1];q=lanes[3][0]
    need(lanes[2][3]==0 and lanes[3][3]==3 and lanes[2][2]==-1)
    t0=turns[2][1]
    need(t0==-24-2*h-2*(h%2)-14)
    def arm(z):
        t=t0-2*z
        w=connector(p,q,t)
        need(w==compact_turn(-1,abs(t-p[0])-1,abs(q[1]-p[1]),abs(t-q[0])))
        return {cartesian((f,d),lanes[0][0]) for k,(f,d,head,b) in enumerate(route(p,w))if k>=13 and b}
    old=arm(0)
    need(old<=board)
    field=board-old
    extra=arm(j)
    need(not field&extra and len(extra)-len(old)==2*j)
    return field|extra

def pick(h,b):
    m,e,a,g=c.closed(h,0)
    s=18+h;need(s%2==1)
    j=(b-a)*pow(2,-1,s)%s
    n=(b-a-2*j)//s
    need(n>=0 and a+2*j+n*s==b)
    return n,j

def price(h,b):
    n,j=pick(h,b)
    m,e,a,g=c.closed(h,n)
    return n,j,m+2*j,e+4*j,g+4*j,exact(h,n,10)+4*j

def record(h,r):
    coef,offset=(7,33) if r==6 else (47,258)
    top=-1;minprice=0
    m0,e0,b0,v=c.closed(h,0)
    s=18+h
    delta=exact(h,1,r)-exact(h,0,r)-s*coef
    need(delta>0 and s%2==1)
    for j in range(s):
        a=exact(h,0,r)+4*j-coef*(b0+2*j)-offset
        n=(-a)//delta
        need(a+n*delta<=0<a+(n+1)*delta)
        top=max(top,b0+s*n+2*j)
        minprice=max(minprice,b0+2*j-s+1)
        need(pick(h,b0+2*j)==(0,j))
    print('h',h,'r',r,'uniform mass',m0+2*(s-1),'all prices from',minprice,
          'strict from',top+1,'last obstruction',price(h,top))

def check(h,b,exe,path):
    n,j,m,e,f,g=price(h,b)
    pts=make(h,n,j);need(len(pts)==m)
    path.write_text(''.join('%d %d\n'%x for x in sorted(pts)),encoding='ascii',newline='\n')
    data=subprocess.check_output([exe,str(path),str(e),str(b),str(f)],text=True).splitlines()
    need(data[-1]=='PASS')
    vals=list(map(int,data[2].split()[2:]))
    need(vals[9]==g)
    need(vals==[exact(h,n,r)+(0 if r<5 else (2 if r==5 else 4)*j) for r in range(1,46)])
    print('board',h,'N5',b,'n j',n,j,'mass',m,'E',e,'N6 N10',f,g,'PASS',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--replay',type=Path)
    p.add_argument('--h',type=int,choices=(13,23),default=23)
    p.add_argument('--cost',type=int)
    p.add_argument('--save',type=Path)
    a=p.parse_args()
    if a.cost is not None:
        n,j,m,e,f,g=price(a.h,a.cost)
        print('h n j',a.h,n,j,'mass',m,'E',e,'N5 N6 N10',a.cost,f,g)
        if a.save:a.save.write_text(''.join('%d %d\n'%x for x in sorted(make(a.h,n,j))),encoding='ascii',newline='\n')
    else:
        for h,r in ((13,6),(23,10)):record(h,r)
        if a.replay:
            with TemporaryDirectory() as d:
                for h,b in ((13,2890),(13,92975),(13,92976),(23,8270),(23,1027242),(23,1027243)):
                    check(h,b,str(a.replay.resolve()),Path(d)/'board.txt')
        print('PASS')
