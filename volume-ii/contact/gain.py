"""Rational checks of the constants in GAIN.md. No walk samples.
The finite sum in blocking() uses only turn signs and the two numbers
of positive runs. The remaining geometric tail is bounded explicitly.
"""
from fractions import Fraction as F
from math import factorial,comb
from collections import Counter

def need(b):
    if not b:raise ValueError('inequality')
def exp_upper(x):
    need(0<=x<=7)
    return sum(x**j/factorial(j) for j in range(61))+x**61/factorial(61)/(1-x/62)
def exp_lower(x):
    return sum(x**j/factorial(j) for j in range(14))

b=F(13,2); c=F(1,100)
def blocking(init,N=40):
    # Codes 0,1,2,3 are u,v,-u,-v. The extension points toward u.
    # A turn costs 7/13 or 5/13 including survival; death has mass 1/13.
    mass=Counter({(init,0,0):1});prob=F(0)
    n=m=0;end=2*N if init%2 else 2*N-1
    for j in range(1,end+1):
        w=Counter()
        for (h,x,y),a in mass.items():
            x+=int(h==0);y+=int(h==1)
            w[((h+1)%4,x,y)]+=a*7
            w[((h-1)%4,x,y)]+=a*5
        if (init+j-1)%2:m+=1
        else:n+=1
        mass=w;need(sum(w.values())==12**j)
        if not m or n==0 or not (init+j)%2:continue
        subtotal=F(0)
        for (h,x,y),a in mass.items():
            need(h in (1,3) and 0<=x<=n and 0<=y<=m)
            # Same sign as the new vertical run among the m earlier ones.
            Y=comb(m-1,y if h==1 else m-y)
            if x==0:continue
            if x==n:H=b*(b*c)**(n-1)/factorial(n-1)
            else:H=b*F(comb(n-2,x-1),2**(n-1))/(1-b*c)
            subtotal+=a*Y*H
        prob+=subtotal/(13**j*2**m)
    need(n==N)
    tail=b*F(12,13)**(end+2)/(1-F(12,13)**2)
    print('start',init,'leading, tail, bound',float(prob),float(tail),float(prob+tail))
    need(prob+tail<(F('1.70') if init!=2 else F('.96')))

def moment(t,z):
    # Enclose w = sqrt(35)/2 from both sides, use the upper one in
    # the subtracted terms. c0 and c0^2 are already rational.
    w=F('2.958039892');need((w-F(1,10**9))**2<F(35,4)<w*w)
    M=2*b*w/(b*b-t*t)
    lowM=M*(1-F(1,10**9)/w)
    c0=F(35,4)/(b*b-t*t)
    p=sum(w**3/(2*b*j*(2*b+j)) for j in (b-t,b+t))
    q=sum(2*w**3/(2*b*j*(4*b-j)) for j in (b-t,b+t))
    val=1-M*z+c0*c0*z**4-p*p*z**6-c0*c0*q*z**7
    print('tilt',t,'mark',z,'lower bound on polynomial',float(val))
    need(val>F(1,1000) and lowM>4*c0*c0*z**3)

def main():
    r=F(7,2);l=F(5,2)
    q=F(2,3);k=F(4,3)
    need(-(k+F(1,2))*q+r*(1-q)==-F(1,18))
    need(k-F(1,2)-l*(1-q)==0)
    A=F(7,5);L=A*F(9,5)
    need(F(12,5)+2*(F(4,5)+F(6,5))*A==8)
    for d in (1,3,2):blocking(d)
    K=F(18)*L*F('2.66');need(K==F('120.6576'))
    moment(F(7,2),F('.805'));moment(F(2),F('1.05'))
    need(exp_lower(F('.9')/F('4.14'))>1/F('.805'))
    need((1+F(37,35)*c)**60<F('1.05')**13)
    need(exp_upper(b*c)<F('1.068'))
    need((18+2592*c*exp_upper(2*b*c))*L<120)
    raw=(F('4.14')*(A+1/A)*c*(1-11*c)/2
         -A*K*c*c/2*(1-F(31,3)*c+F(961,16)*c*c))/(1+A*c/2)
    pair=(A*c/2)**2
    diff=raw-120*pair/(1-pair)
    print('log gain before, after conflicts',float(raw),float(diff))
    need(raw>F('0.0311') and F('0.0311')-120*pair/(1-pair)>F('0.0251') and diff>F('0.0251'))
    mass=6*c;M=15
    need(b/(F(1,2)-mass)<M)
    beta=2*M*M*c*mass
    need(beta*exp_upper(b*c)<F('0.29'))
    need(M*exp_upper(b)<10000)
    print('comparison factor',15000)
    print('OK')
if __name__=='__main__':main()
