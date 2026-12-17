"""Small integer checks for the transport and common-height estimates.

These check arithmetic, finite local cases, and sampled signs. They do not
replay the externally cited half-plane searches or the asymptotic arguments.
"""
from fractions import Fraction as F
from itertools import product
from ribbon import require


def positive(a):
    return max(a, 0)


def edge_checks():
    count = 0
    for s, u, v, c in product(range(-8,9),range(-8,9),range(-8,9),range(-8,9)):
        x, y = max(u,c),max(v,c+s)
        saving = positive(v-u) - positive(y-x)
        require(saving >= -positive(s))
        require(saving >= (x-u)-(y-v)-positive(-s))
        count += 1
    print("Positive-part regression:", count, "integer samples")


def transfers():
    charges = []
    for h,e,t in product((0,1),repeat=3):
        good = (h==e==0)
        plus, mixed, dark = h==e==1, h!=e, e!=t
        ends = int(not good and not t) + int(good and t) + int(not good and not h)
        price = 5*plus+2*mixed+3*dark+ends
        bound = 3*h+7*e+4*t
        require(price<=bound)
        charges.append(price)
    require(charges == [0,4,7,3,3,5,9,5])
    print("Transfer prices:", *charges)
    for num,den,budget in [(7,8,F(402,8)),(3,4,F(87,2)),(2,3,F(39))]:
        a=F(num,den)
        z=(budget-F(2,3))/(a-F(7,24))
        D=a*z-budget
        r=(z-52)/(4+D)
        require(a*r>1>r*(a-(24*a-7)/350))
        require(D.denominator != 1)
        require(62<z<150 and D<(3*z-8)/10)
        require(r*25<54 and r*F(5,2)<4)
        print("Old slope charge: z,D,r,upper =",z,D,r,1/(54+r))
    require((31*F(3*150-8,10)-7*150+16)/7 == F(1681,35))
    for a,b,c in [(F(3,4),F(87,2),27),(F(2,3),F(39),30)]:
        z=(b-F(4,5))/(a-F(3,10))
        D=a*z-b
        require(c<D<c+1)
        r=((b+c)/a-52)/(4+c)
        h=(z-52)/(3+(1+F(1,c+1))*D)
        require(h>r)
        print("Conditional integer charge:",z,D,h,">",r)


def universal():
    reports = [
        (F(7,8),F(402,8),F(3,10),F(4,5),F(1,25),F(34,25),6,25),
        (F(7,8),F(402,8),F(1,2),24,F(1,11),F(18,11),3,11),
        (F(3,4),F(85,2),F(1,2),26,F(5,204),F(398,209),4,17),
    ]
    for a,b,g,d,t,r,cut,n0 in reports:
        z=(b-d)/(a-g)
        D=a*z-b
        A=1-t
        require(r*(25+t)<=54*A and r*(2+2*t)<=4*A)
        require(r*(2+t*101)<52*A)
        L=A/r/a
        require(L<=1-F(1,cut) and A/r/g>1)
        require(max(1,A*(cut-1)) < 10*A/r)
        require(A*D<=A*(z-52)/r)
        require(min(a*250-b,g*250-d)<=101)
        # Multiply the inequality at the vertex by n. Its gap is quadratic
        # with roots n0 and D/(theta*n0), containing no integer strictly between.
        root=D/(t*n0)
        require(1+D-A*(z-52)/r==t*(n0+root))
        require(abs(n0-root)<=1)
        print("Common height: z,D,theta,r,upper =",z,D,t,r,1/(54+r),
              "slope",L,"roots",n0,root)
    require(2*(F(250,3)+2) < F(10,11)*(250-52))
    require(2*(F(62,2)-28+1) <= 62-52)
    t,r = F(1,28),F(27,14)
    require(r*(25+t) < 54*(1-t) and 2*r == 4*(1-t))
    require(r*(2+101*t)<52*(1-t))
    z,D = F(66),F(7)
    require(3*z/4-F(85,2)==z/2-26==D)
    require((1-t)/r==F(1,2))
    require((1-t)/r/F(3,4)==F(2,3) and (1-t)/r/F(1,2)==1)
    require(1+D-(1-t)*(z-52)/r==28*t and D==196*t)
    require((D/14)==F(1,2) and 1/(54+r)==F(14,783))
    print("Positive displacement retained:",z,D,t,r,1/(54+r),"double root 14")
    print("Final unit transfer threshold: 14 ->",F(1,56))


if __name__ == "__main__":
    edge_checks()
    transfers()
    universal()
