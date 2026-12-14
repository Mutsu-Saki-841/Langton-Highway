from pairlearn import *
import sys
sys.path.insert(0,str(Path('advance/area/ratio')))
from functools import lru_cache
def compact(rules):
    initial=frozenset((z,0,(x,p,q))for x,p,q,z in rules)
    states=[initial];ids={initial:0}
    @lru_cache(None)
    def step(bit,i):
        items=states[i]
        result=set(initial)
        for w,tag,param in items:
            if w[-1]!=bit:continue
            if len(w)>1:
                result.add((w[:-1],tag,param));continue
            if tag==0:
                x,p,q=param
                result.add((C,0,param));result.add((T22,0,param))
                if q:result.add((B,0,(x,p,q-1 if q>0 else min(q+1,-1))))
                if q in (0,-1):
                    l,y=x.split(':') if ':'in x else (x,D)
                    result.add((y,1,(l,p)))
            elif tag==1:
                x,p=param
                result.add((C,1,param))
                if p:result.add((B,1,(x,p-1 if p>0 else min(p+1,-1))))
                if p in (0,-1):result.add((x,2,None))
            else:return None
        val=frozenset(result)
        if val not in ids:
            ids[val]=len(states);states.append(val)
        return ids[val]
    return 0,step
@lru_cache(1)
def cachefold(rules):return compact(rules)
regshort.makefold=lambda rules:cachefold(frozenset(rules))
if __name__=='__main__':
 z,pat=get('ad10')
 rawtest(z,pat)
