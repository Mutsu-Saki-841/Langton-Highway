"""Local arithmetic in the arbitrary finite seed normal form. No census."""
from gaps import W, actual, starts, phase, highway
from collections import Counter

def geometry():
    drawdown=width=0
    for h in range(4):
        for i in range(104):
            highway(i,h)
    for p in range(104):
        log=list(actual(phase(p,104)))
        for sign in (-1,1):
            for axis in (-1,1):
                u=[sign*(x+axis*y) for (x,y),_,_ in log]
                assert u[-1] in (-4,0,4)
                if u[-1]==4:
                    drawdown=max(drawdown,-min(u),max(u)-4)
                if not u[-1]:
                    width=max(width,max(u)-min(u))
        assert log[-1][1]==0
    assert (drawdown,width)==(9,10)
    print('104 phases x 4 headings, drawdown, perpendicular range',drawdown,width)

def overlaps():
    assert len(starts(20))==104
    for r in range(15,22):
        faults={w+c for w in starts(r-1) for c in '01'
                if w[1:]+c in starts(r-1) and w+c not in starts(r)}
        assert len(faults)==(0 if r<21 else 2)
    print('exceptions',*sorted(faults))
    return faults

def physical(w):
    required={}
    for (p,*_),c in zip(actual(w),w):
        if required.get(p,c)!=c:
            return False
        required[p]=str(1-int(c))
    return True

def leaves(w):
    assert len(w)<=92
    for c in '01':
        x=w+c
        if not physical(x):
            continue
        if x[-14:] in starts(14):
            yield from leaves(x)
        else:
            yield x

def refinement():
    tails=[v for q in sorted(overlaps()) for v in leaves(q)]
    cnt=Counter()
    maxima=Counter()
    for v in tails:
        c=len(v)-14
        assert 8<=c<=79 and v[:21] not in starts(21)
        assert all(v[i:i+14] in starts(14) for i in range(c))
        # Every start c-7,...,c is bad at 21, whatever follows.
        marks=[i+2 for i in range(c+1) if i>=c-7 or v[i:i+21] not in starts(21)]
        path=[p for p,_,_ in actual(v)]
        for axis in (-1,1):
            heights=[path[i][0]+axis*path[i][1] for i in marks]
            span=max(heights)-min(heights)
            assert span<=7
            maxima[axis]=max(maxima[axis],span)
        cnt[c]+=1
    assert len(tails)==52
    print('terminal words, extreme bad-14 offsets, marked height ranges',
          len(tails),min(cnt),max(cnt),dict(maxima))
    print('counts by first bad-14 offset',dict(sorted(cnt.items())))

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    geometry()
    refinement()
    print('PASS')
