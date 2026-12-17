"""Bracket the tilted first-return integral with rational endpoints.
The factor g is sqrt(b*b-2*b*ell). No floating-point function is used.
"""
from fractions import Fraction as F
from math import isqrt
from law import need
b=F(13,2);w=F(35,4)
scale=10**48

def branch(d,sign,K=30):
    ell=w/(b-sign*d)
    g2=b*b-2*b*ell
    need(g2>0)
    g0=isqrt(g2.numerator*scale**2//g2.denominator)
    lo=F(g0,scale);hi=lo+F(1,scale)
    need(0<lo and lo**2<=g2<hi**2<b*b)
    r=(b-hi)/(b+hi);s=(b-lo)/(b+lo)
    # g in [lo,hi], rho=(b-g)/(b+g) in [r,s].
    alpha=b-d
    def split(z,y,minus):
        a=z*z;p=F(1);t=F()
        for i in range(1,K+1):
            t+=p/(alpha+2*y*i)
            p*=a
        if minus:t+=p/((1-a)*(alpha+2*y*(K+1)))
        return t
    sublo=r*(1-s)*split(r,hi,False)
    subhi=s*(1-r)*split(s,lo,True)
    c=ell*2*b
    low=c/(b+hi)*(1/alpha-subhi)
    high=c/(b+lo)*(1/alpha-sublo)
    need(0<low<=high)
    return low,high

def integral(d):return tuple(map(sum,zip(branch(d,1),branch(d,-1))))
def bracket(d):
    l,h=integral(d)
    need(h-l<F(1,10**28))
    return int(l*10**24),-int(-(h*10**24)//1)
if __name__=='__main__':
    for d in map(F,('0','2.71','2.72','2.8')):
        print('d',d,'K times 10^24 in',*bracket(d))
    L,H=0,28*10**15
    while H-L>1:
        mid=(L+H)//2
        l,h=integral(F(mid,10**16))
        if h<1:L=mid
        elif l>1:H=mid
        else:raise ValueError('precision')
    print('critical d times 10^16 strictly between',L,H)
    for d in (L,H):print(d,'K times 10^24 in',*bracket(F(d,10**16)))
    need(L>271*10**14 and H<272*10**14)
    print('OK')
