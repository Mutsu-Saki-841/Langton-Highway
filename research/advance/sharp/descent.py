"""A three-arm obstruction used in THIRD.md.

Start with a full T_0. Grow left and right using the frontier of gate.py.
The preceding full turn T_i and its leg have 2*i + #G >= 6. The center
has 7..11 copies of G to its right before another T_k or an infinite leg.
All neighbor indices are <= 6. Exclude an infinite leg and, after T_k, a
further leg with at least 6-2*k copies of G. In this latter case we only
need the suffix beginning with the part of the left leg already grown.
"""
from collections import Counter, defaultdict, deque
from gate import R,G,initial,extend,trace,placement,turn

def check():
    # Heights are relative to the left tip. In the first pass prev[j]
    # stores the grid rows that a predecessor dropped on entering j.
    origin=initial(0)
    queue=deque([origin])
    ids={origin:0}
    prev=defaultdict(list)
    low={}
    ready=[]
    stats=Counter()

    def layer(rows,ymax):
        return tuple(sorted((x,y,c&1) for x,y,c in rows if y<=ymax))

    def finish(t,d):
        # A left stop first. An infinite right leg would reach every d.
        stats[d]+=1
        assert d<=2
        if t[2]>=7:
            assert not any(extend(t,True,turn(k),0,True) for k in range(7))
        for w in (R,G):
            if t[2]==11 and w==G:continue
            q=extend(t,True,w)
            if q:finish(q,d+1)

    for k in range(7):
        (u,v,f),log=trace(turn(k))
        assert (u,v,f)==(20+4*k,2,2)
        for right in (False,True):
            assert min(y for x,y,c in placement(right,turn(k))[1])>=-4
    for w in (R,G):
        (du,dv,f),cc=trace(w)
        assert f==0 and (du,dv)==((0,-2) if w==R else (-2,-7))
        assert all(-3<=x<=9 and -8<=y<=3 for x,y,c in cc)
        for right in (False,True):
            assert min(y for x,y,c in placement(right,w)[1])>=-4

    while queue:
        t=queue.popleft()
        u,v,h,rows=t
        i=ids[t]
        low[i]=min(0,v)-4
        right=v<0
        if not right:
            # The horizontal coordinate is 20 + 2*h - 2*g.
            assert u%2==0
            g=10+h-u//2
            assert g>=0
            for k in range(7):
                if g+2*k<6:continue
                q=extend(t,False,turn(k),0,True)
                if q:finish(q,0)
        elif h>=7:
            # A right stop first. The earlier, unfinished left prefix
            # cannot repair a contradiction in the suffix already present.
            for k in range(7):
                z=extend(t,True,turn(k),0,True)
                if z is not None:
                    assert k<=2
                    ready.append((i,u-20-4*k,v-2,6-2*k,layer(z[3],v+2),h,k))
        for w in (R,G):
            if right and h==11 and w==G:continue
            q=extend(t,right,w)
            if q is None:continue
            if q not in ids:
                ids[q]=len(ids)
                queue.append(q)
            dx,dy=(0,0) if right else placement(False,w)[0]
            base=dy+min(0,q[1])-4
            # Compute the actual dropped rows AFTER applying this word.
            below=layer(extend(t,right,w,0,True)[3],base-1)
            assert base>=low[i] and all(y>=low[i] for x,y,c in below)
            prev[ids[q]].append((i,dx,dy,below))
    prev[0].append((-1,0,0,layer(trace(turn(0))[1],-5)))
    low[-1]=-10**9
    print('frontier, left closures, right stops',len(ids),dict(stats),len(ready))
    assert len(ids)==4649 and stats=={0:3400,1:1983,2:128}
    print('right stops by (h,k)',dict(sorted(Counter((h,k) for *_,h,k in ready).items())))

    seen=set()
    def descend(i,u,v,d,rows):
        # The next d copies of G, with arbitrary R's, cannot go outside
        # this horizontal interval. Only last-read colors matter now.
        rows=tuple((x,y,c) for x,y,c in rows if u-2*d-1<=x<=u+9 and y<=v+3)
        key=(i,u,v,d,bytes(j for x,y,c in rows
                            for j in (x-u+16,2*(y-v+100)+c)))
        if key in seen:return
        seen.add(key)
        assert v>=-15
        if v-8<low[i]:
            # Restore a band before considering a word that might use it.
            for j,dx,dy,below in prev[i]:
                q=layer([(x+dx,y+dy,c) for x,y,c in rows]+list(below),v+dy+4)
                descend(j,u+dx,v+dy,d,q)
        else:
            for w in (R,G):
                (du,dv,f),cc=trace(w)
                tab={(x,y):c for x,y,c in rows}
                for x,y,c in cc:
                    p=(u+x,v+y)
                    if tab.get(p)==c>>1:break
                    tab[p]=c&1
                else:
                    assert w!=G or d>1
                    q=layer(((x,y,c) for (x,y),c in tab.items()),v+dv+4)
                    descend(i,u+du,v+dv,d-(w==G),q)

    ready.sort(key=lambda t:t[-2:])
    for *args,h,k in ready:descend(*args)
    print('descending states',len(seen))
    assert len(seen)==156678

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use Python without -O')
    check()
    print('PASS')

