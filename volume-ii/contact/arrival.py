"""Distribution of the distinct-site index of the j-th initial black, j<=5.
The calculation is entirely rational, including knots, moments, and end caps.
Optional arguments are rational abscissae t in units of R (not physical time).
"""
import sys
from math import factorial,comb
from fractions import Fraction as F
from collections import Counter
import law
from law import need

def transforms():
    z=law.load(law.ROOT/'volumes.txt')
    q=Counter({(F(0),0):F(1)})
    for j,p in enumerate(z,1):
        q=law.subtract(q,law.series(p))
        f=Counter()
        for (x,r),w in q.items():
            need(0<=r<j)
            f[x,j-r]=w/factorial(j-r)
        yield j,q,f

def tail(f):
    values=Counter()
    for (x,r),w in f.items():
        for k in range(r+1):
            values[k]+=w*comb(r,k)*(-x)**(r-k)
    need(all(not k or not v for k,v in values.items()))
    return values[0]

def cdf(f,t):
    return sum(w*(t-x)**r for (x,r),w in f.items() if t>x) or F()

def quantile(f,level):
    lo,hi=F(0),max(x for x,k in f)
    for _ in range(74):
        mid=(lo+hi)/2
        if cdf(f,mid)<level:lo=mid
        else:hi=mid
    need(cdf(f,lo)<=level<=cdf(f,hi))
    return float(hi)

if __name__=='__main__':
    for j,q,f in transforms():
        mass=tail(f)
        nodes=sorted(set(x for x,r in f))
        need(mass==law.coef(q,j))
        need(mass==[11,66,F(4411,12),F(2804307,1280),F(2597085287,192000)][j-1])
        need(nodes[1]==11 and nodes[-1]==11*(2*j-1))
        need(cdf(f,F(11))==F(11**j,factorial(j)) and cdf(f,nodes[-1])==mass)
        need(all(cdf(f,a)<cdf(f,b) for a,b in zip(nodes,nodes[1:])))
        mean=-law.coef(q,j+1)/mass
        var=2*law.coef(q,j+2)/mass-mean*mean
        need(mean>0 and var>0)
        print('j',j,'mass',mass,'support',0,nodes[-1],'mean',mean,'variance',var)
        print('knots',*nodes)
        print('share by index 11R',cdf(f,F(11))/mass,'approx',float(cdf(f,F(11))/mass))
        print('quantiles 10% 50% 90%',*(quantile(f,mass*p/10) for p in [1,5,9]))
        for t in map(F,sys.argv[1:]):
            need(t>=0)
            v=cdf(f,t)
            print('t',t,'unnormalized',v,'CDF',v/mass,'approx',float(v/mass))
    print('OK')
