"""Independent direct short-window counter for the two five-crossing rays."""
from collections import Counter
import sections,slopes
from sections import need
from example import path
CHAMPS=[(-471,-452,-450,-473,15,-24),(-379,-360,-359,-382,15,-24)]
S=range(5,106)
def short_values(z):
    c=CHAMPS[z];t=[439744,297423][z]
    w=path(list(zip(c[::2],c[1::2])),t+106)[0]
    need(w[t:t+104] in slopes.legal(104) and w[t-1:t-1+104] not in slopes.legal(104))
    return short_by_phase(w,t)
def short_by_phase(w,t):
    words={k:slopes.legal(k) for k in range(4,20)}
    index={(slopes.W+slopes.W)[j:j+20]:j for j in range(104)}
    end=0;hist=Counter()
    for i in range(t):
        if end-i<20:
            k=index.get(w[i:i+20])
            if k is None:
                m=19
                while w[i:i+m] not in words[m]:m-=1
                hist[m]+=1;continue
            end=i+20
            while end<t+106 and w[end]==slopes.W[(k+end-i)%104]:end+=1
        hist[min(105,end-i)]+=1
    need(sum(hist.values())==t)
    return [sum(v for n,v in hist.items() if n<r) for r in S]
