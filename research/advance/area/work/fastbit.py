from cxplus import *
def bitfold(rules):
    # Positioned reverse NFA. Each item lives at the last unread bit.
    # A literal is assigned a contiguous strip of bits in reverse order.
    allow=[0,0];ends=[0,0];reject=[0,0];jump={}
    offset=0;ids={}
    def item(w,tag,params):
        nonlocal offset
        key=(w,tag,params)
        if key in ids:return ids[key]
        base=offset;offset+=len(w);ids[key]=1<<base
        for i,b in enumerate(reversed(w[:-1])):pass
        for j,b in enumerate(reversed(w[1:])):allow[int(b)]|=1<<(base+j)
        bit=1<<(base+len(w)-1)
        if tag==2:
            reject[int(w[0])]|=bit
            return ids[key]
        ends[int(w[0])]|=bit
        if tag==-1:
            m=item(C,-1,params)|item(T22,-1,params)|item(D+B,0,params)
        elif tag==0:
            x,p,q=params
            m=item(C,0,params)|item(T22,0,params)
            if q:m|=item(B,0,(x,p,q-1 if q>0 else min(q+1,-1)))
            if q in (0,-1):
                l,center=x.split(':')if ':'in x else(x,D)
                m|=item(center,1,(l,p))
        elif tag==1:
            x,p=params
            m=item(C,1,params)
            if p:m|=item(B,1,(x,p-1 if p>0 else min(p+1,-1)))
            if p in (0,-1):m|=item(x,2,None)
        jump[bit]=m
        return ids[key]
    initial=0
    for x,p,q,z in sorted(rules):
        if z.startswith('^'):
            initial|=item(z[1:],-1,(x,p,q))
        else:initial|=item(z,0,(x,p,q))
    @lru_cache(None)
    def feed(b,h):
        k=int(b)
        if h&reject[k]:return None
        out=(h&allow[k])<<1|initial
        m=h&ends[k]
        while m:
            bit=m&-m;out|=jump[bit];m-=bit
        if out not in active:active[out]=len(states);states.append(out)
        return active[out]
    active={initial:0};states=[initial]
    def step(b,i):return feed(b,states[i])
    return 0,step
@lru_cache(1)
def bcached(rules):return bitfold(rules)
regshort.makefold=lambda rules:bcached(frozenset(rules))
if __name__=='__main__':
 from time import perf_counter as clk
 for key in ('min11','drplus','ad10'):
    z,pat=get(key)
    t=clk();G=reggraph(z,pat);print(key,len(G[0]),round(clk()-t,2),flush=True)
    t=clk();bad,sol=proof(G,10,16,5,20);print(len(bad),round(clk()-t,2),flush=True)
    if bad:print(parse(bad[0][0]))
    if key=='min11':print('check',len(proof(G,11,9,5)[0]))
