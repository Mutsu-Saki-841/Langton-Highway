"""Short, self-contained seam check for the 8760 progression.
This proof does not read the large catalogues. All times are pre-read.
"""
from example import path

def need(x):
    if not x:raise ValueError('check failed')
W=path([],9977+104)[0][9977:]
def table(k):
    return {(W*((k+207)//104))[a:a+k] for a in range(104)}
def sites(n):
    return ((-4,20),(-205-36*(n-1),220+36*(n-1)),(-193-36*(n-1),230+36*(n-1)))
def run(n,t):
    w,hi,(x,y,u,v),(x1,y1,u1,v1)=path(sites(n),t+104*12,t)
    a=(W+W).index(w[t:t+104])
    need(w[t:]==(W[a:]+W[:a])*12 and (u,v)==(u1,v1))
    du,dv=(x1-x)//24,(y1-y)//24
    need((x1-x,y1-y)==(du*24,dv*24) and abs(du)==abs(dv)==1)
    i=[(1,1),(-1,1),(-1,-1),(1,-1)].index((du,dv))
    pts=[]
    X=Y=0;U,V=0,1
    for b in w:
        pts.append((X,Y))
        U,V=(-V,U) if b==49 else (V,-U)
        X+=U;Y+=V
    lo=min(du*x+dv*y for x,y in pts[t:t+104])
    up=max(du*x+dv*y for x,y in pts[t:t+104])
    need(up-lo<48 and lo+44>hi[i])
    return w,pts,a,dv-du
def main():
    need(len(table(20))==104)
    good=table(66)
    T=140054
    w,z,phase,net=run(1,T)
    low,high=205,277
    h=[y-x for x,y in z]
    need(all(y-x<low for x,y in sites(1)[:1]) and all(y-x>=high for x,y in sites(1)[1:]))
    need((net>=0 and min(h[T:T+104])>=high) or (net<=0 and max(h[T:T+104])<low))
    def border(c):
        return [i for i in range(1,T+1) if (h[i]<c)!=(h[i-1]<c)]
    l,r=border(low),border(high)
    def edge(i):
        return tuple((z[s][0]+z[s][1],h[s]-h[i-1]) for s in (i-1,i))
    need([edge(i) for i in l]==[edge(i) for i in r])
    pair=dict(zip(l,r));pair.update(zip(r,l))
    inside={i for i in range(T) if low<=h[i]<high}
    need(len(inside)==14376)
    todo=set(inside)
    print('directed crossings',len(l),len(r),'terminal phase',phase)
    cycles=[]
    while todo:
        a=i=min(todo)
        off=[];bits=bytearray();m=0
        while True:
            todo.remove(i);off.append(m);bits.append(w[i])
            i+=1
            if i not in inside:
                m+=1 if h[i]>=high else -1
                i=pair[i]
            if i==a:break
        span=max(off)-min(off)
        n=len(bits);need(abs(m)==1 and n>=20 and span+3<=4)
        long=bytes(bits*((66+n*2-2)//n))
        bad=sum(long[j:j+66] not in good for j in range(n))
        primitive=(bits+bits).index(bits,1)
        cycles.append((a,m,n,span,bad,primitive))
    for c in cycles:print('first, winding, length, range, N66, primitive',*c)
    need(sum(row[4] for row in cycles)==8760)
    t4=T+3*len(inside)
    w4,_,phase4,_=run(4,t4)
    need(phase4==phase)
    end=t4
    while end>0 and w4[end-1]==w4[end+103]:end-=1
    bad=sum(w4[j:j+66] not in good for j in range(t4))
    print('four copies, terminal time, E, N66',t4,end,bad)
    need((end,bad)==(182761,137125))
    # Locate each block of whole rounds in the actual expanded walk.
    # The lifted event is (original time, copy number, original word).
    order=[]
    i=0;level=-1
    visits=set()
    while i<T:
        need((i,level) not in visits and (i in inside)==(level>=0))
        visits.add((i,level))
        order.append((i,level))
        if i in inside:
            if i+1 not in inside:
                level+=1 if h[i+1]>=high else -1
                if level in range(4):
                    i=pair[i+1];continue
                level=-1
        elif i+1 in inside:level=0 if h[i]<low else 3
        i+=1
    need(len(order)==t4 and bytes(w[i] for i,l in order)==w4[:t4])
    for a,d,n,b,c,primitive in cycles:
        times=[j for j,(i,l) in enumerate(order) if i==a]
        runstart=next(t for t in times if t+n in times and t+2*n in times and t+3*n<=t4)
        test=w4[runstart:runstart+3*n]
        need(test==test[:n]*3)
        # Insertions follow the second entire round. They must precede
        # the end of the transient in order to increase E as stated.
        need(runstart+2*n+20<end)
        if c==0:need(n>=104)
        print('insertion at',runstart+2*n)
    print('all checks passed')
if __name__=='__main__':
    main()
