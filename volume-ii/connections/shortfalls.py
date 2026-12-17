"""All high-cost middle reversals left by co-located triple charging."""
from bisect import bisect_left,bisect_right
from functools import lru_cache
from pathlib import Path
from arms import arms


def rows(hist,over,cap,maximum):
    @lru_cache(None)
    def unhit(key,left,right):
        return key[0]-max(bisect_right(v,right)-bisect_left(v,left) for v in hist[key])
    for a,s in sorted(hist):
        low=min(0,s)-5-over[a,s]
        high=max(0,s)+5+over[a,s]
        for d,t in sorted(hist):
            for h in range(-120,121,2):
                if min(abs(h-s),abs(h+t-s),abs(h),abs(h+t))<12:
                    continue
                c=unhit((d,t),low-h,high-h)
                for b in range(cap+1,maximum-a-c+1):
                    if max(a,d)+b<=maximum:
                        yield a+b+c,a,s,b,s-h,d,t,h,c


if __name__=='__main__':
    table,overhang,_=arms(Path('../verify/q22'),22)
    print('sum, qA, sA, qB, sB, qD, sD, h, cD')
    triples=sorted(rows(table,overhang,22,46))
    for row in triples:
        print(*row)
    print('totals',len(triples),sum(row[0]<=45 for row in triples))
