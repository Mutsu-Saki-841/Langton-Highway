"""Certified bounds for genuine records in finite expanded traces.

The coarse version uses only duration and total band exposure. The fine
version additionally knows the permutation cycle lengths and layer spans.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import accumulate

# Admission thresholds, including both independently checked upper bounds.
HEIGHTS=(0,1,2,4,7,7,17,17,26,28,37,60,60,76,87)
RATES=tuple((4*j+2,4*m+4*j+1) for j,m in enumerate(accumulate(HEIGHTS,initial=0)))


def count_span(length):
    if length<=0:return 0
    return min((length+r)//v for v,r in RATES)


@lru_cache(None)
def surcharge(v,r,H,D):
    # h>=D multiples of two, b<=h/(2D)+3/2. For h=D select
    # the first event just after the only positive (or negative) jump.
    if not H:return F()
    if H<D:raise ValueError((H,D))
    # Include the stop at D, for which b=0. Otherwise the ratio
    # h/(2D) + const + (v+r)/h is convex on [D+2,H].
    def ratio(h):
        if h==D:return F(v+r,h) # all moves on either coordinate have one sign
        return F(h,2*D)+F(3,2)+F(v,2)+F(v+r,h)
    return ratio(D) if H<D+2 else max(ratio(h) for h in (D,D+2,H))


@lru_cache(None)
def balanced(v,r,H,lower=4):
    # Within one band, the excess of either sign is at most one.
    # h=4 implies D=4. All other lengths are multiples of four >=8.
    def a(h):
        if h==4:return F(v,4)+F(r,8)
        if h==8:return F(9,2)+F(v,4)+F(r,8)
        return (F(h,8)+F(7,2)+F(v,2)+F(v,h)
                +F(3*r,2*h)-F(4*r,h*h))
    return max(F(1),*(a(h) for h in [4,8,max(lower,12),H] if lower<=h<=H))


def fast(e,H,bands):
    if not H:return count_span(e)
    if H<104:raise ValueError(('nonempty clean band below 104',H))
    charge=min(int((e-H+r+(H-104)*balanced(v,r,H)+104*balanced(v,r,H,104)+F(bands*r,2))//v)
               for v,r in RATES)
    return min(coarse(e,H),charge)


def coarse(e,H):
    if not 0<=H<=e:raise ValueError((e,H))
    if not H:return count_span(e)
    # A shard gives upper bounds e,H, not necessarily attained together.
    # Clamp surcharge to at least one before using a shard maximum.
    # The same bound applies to all larger widths by using D=4 in b.
    return min(int((e-H+r+H*max(F(1),surcharge(v,r,H,4)))//v) for v,r in RATES)


def widths(e,z):
    """Pair the exact width and exposure in each gap of a deferred leaf."""
    return min(int((e+r+sum(H*(surcharge(v,r,H,D)-1) for H,D in z))//v) for v,r in RATES)


def fine(e,cycles):
    """Triple (h,b,range) for every cycle; 0 <= b and range >= 0."""
    loss=e
    n=0
    cost=0
    for h,b,x in cycles:
        if h<=0 or h%4 or b<0 or x<0:raise ValueError((h,b,x))
        loss+=h*(b-1)
        cost+=min(h//2+1,3*x+2)
        n+=1
    if loss<0:raise ValueError('excess cycle length')
    return cost+min((loss+(n+1)*r)//v for v,r in RATES)


def extra(past):
    return 53+count_span(past)+count_span(197)


if __name__=='__main__':
    print('past',[(n,count_span(n)) for n in (39,160,197)])
    print('base',coarse(371438,520),'high exposures',widths(102953,[(15192,72)]))
