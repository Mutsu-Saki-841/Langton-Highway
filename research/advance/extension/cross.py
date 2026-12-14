"""Validate progression boundaries against inversion without the affine sieve."""
from loss import *
from random import Random
def run():
    if not __debug__:raise RuntimeError('enable assertions')
    with (DATA/'failures.csv').open() as h:
        ev=[tuple(map(int,row)) for row in list(csv.reader(h))[1:]]
    extra=defaultdict(list);cases=set()
    for b,l,h,d,t in ev:
        for r in (l,h or l+10**21, l+d*((h-l)//(2*d)) if h else l+1000):
            for a in (r-1,r,r+1):cases.add((b,a))
        extra[b].append((l,h,d))
    rng=Random(181735)
    for b in set(extra)|{5110,5111,8255,8630,8631,10**26}:
        for r in (6,11,19,20,104,104*b-47114,10**40,rng.randrange(20,10000)):
            cases.add((b,r))
    n=0;hit=0
    for b,r in sorted(cases):
        tagged=(r in (11,104*b-47114) or any(l<=r and (not h or r<=h) and (r-l)%d==0
                                                for l,h,d in extra[b]))
        actual=fail_at(b,r)
        if actual!=tagged:
            raise ArithmeticError((b,r,tagged,actual))
        hit+=int(actual);n+=1
    print('PASS',n,'scalar checks,',hit,'ambiguous')
if __name__=='__main__':run()
