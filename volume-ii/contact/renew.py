"""Pure rational inequalities in RENEWAL.md and RESPONSE.md.
No simulation or floating point is used in a comparison.
"""
from fractions import Fraction as F
from math import factorial

def need(test):
    if not test: raise ArithmeticError('rational inequality')

def el(x,n=18):
    need(0<=x<=4)
    return sum(x**j/factorial(j) for j in range(n+1))

def eu(x,n=18):
    a=el(x,n)
    return a+x**(n+1)/factorial(n+1)/(1-x/(n+2))

def bounds(b,t,w,z):
    # w is a strict upper bound rather than the exact algebraic value.
    lo=w-F(1,10**9)
    need(lo*lo<F(35,4)<w*w)
    den=b*b-t*t
    M=2*b*w/den
    lowM=2*b*lo/den
    d=F(35,4)/den
    p=sum(w**3/(2*b*j*(2*b+j)) for j in (b-t,b+t))
    q=sum(2*w**3/(2*b*j*(4*b-j)) for j in (b-t,b+t))
    return lowM-4*d**2*z**3,1-M*z+d**2*z**4-p**2*z**6-d**2*q*z**7

def main():
    b=F(13,2)
    gamma=F(14,25);eps=F(1,200);t=F(1);delta=F(1,64)
    c=F(1,100);A=F(7,5);z=F(103,100)
    # Exponential moments for mainline time T and N+M labels.
    turn=eu(eps+gamma*delta)
    marked=eu(eps+2*gamma*(delta+c))
    price=turn*(1+A*c*marked)
    need(price<F('1.029')<z)
    print('turn factor including both choices <',float(price))
    w=F('2.958039892')
    deriv,L=bounds(b-gamma-eps,t,w,z)
    need(deriv>F('0.74') and L>F('0.00785'))
    print('minus derivative >=',float(deriv),'L4 >=',float(L))
    C=F(6,5)*eu(2*gamma*delta)/L
    need(F(6,5)**2>F(7,5) and C<160)
    need(t+3*gamma==F('2.68'))
    print('one initial direction, irreducible mass with marks <',
          float(C),'* exp(-2.68 h)')
    # Directional derivatives from the two moments in GAIN.
    # (3.5-2.60)/log(1/.805)>4.14 and .60/log(1.05)<12.30.
    need(el(F('.90')/F('4.14'))>1/F('.805'))
    need(eu(F('.60')/F('12.30'))<F('1.05'))
    need(F(37,35)*F('4.14')>F('4.37'))
    need(F(37,35)*F('12.30')<F('13.01'))
    # A positive density of spurs at c=1/100.
    theta=F(37,35)*c/el(F(3))/F('.04878')
    need(eu(F('.04878'))<F('1.05'))
    rho=(F('.0251')-F('.6')*theta)/3
    need(rho>F('.0062'))
    print('minimum spur density >',float(rho))
    print('all bounds OK')
if __name__=='__main__':main()
