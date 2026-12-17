"""Second check of bands.cpp. Python 3, no external packages or -O."""
from collections import Counter
from pathlib import Path
import re
from cycle_remainders import sample

W = sample()[1]
DATA = (Path(__file__).parent / 'bands.txt').read_text(encoding='utf-8-sig').splitlines()
E, N = (1, 0), (0, 1)


def advance(direction, black):
    x, y = direction
    return (-y, x) if black else (y, -x)


def period(phase):
    # s=0 and d=4 means x=2, y=-2.
    x, y = 2, -2
    direction = N
    for bit in (W*2)[phase:phase+104]:
        yield x, y, int(bit)
        direction = advance(direction, int(bit))
        x += direction[0]
        y += direction[1]
    assert (x, y, direction) == (4, 0, N)


def tail(mask, phase):
    current = set(mask)
    for x, y, bit in period(phase):
        assert -8 <= x+y <= 3 and 0 <= x-y <= 10
        if ((x, y) in current) != bit:
            return False
        current.symmetric_difference_update({(x,y)})
    for x, y, _ in period(phase):
        for k in range(4):  # all k>=3 already give s>=4
            a = x+2*k, y+2*k
            b = a[0]+2, a[1]+2
            if (a in mask) != (b in current):
                return False
    return True


def run(height, low, high, q, phase=0, reverse=0, axis=False):
    tape = set()
    if phase:
        for x, y, _ in period(phase):
            s, d = x+y, x-y
            if reverse:
                d, s = 10-d, -s
            tape.symmetric_difference_update({(s % 4,d)})
        assert all((i,d) in tape for i in [0,2] for d in [0,10])
    def chart(x,y):
        return (x, y) if axis else (x+y-q, x-y)
    def inside(x,y):
        r,d = chart(x,y)
        return 0 <= r < height and low <= d <= high
    R = abs(q)+height+max(abs(low),abs(high))+1
    pts = [(x,y) for x in range(-R,R+1) for y in range(-R,R+1)
           if inside(x,y)]
    # Indexed in lexicographic Cartesian order; no diagonal packing.
    coords = {}
    source = []
    for x,y in pts:
        direction = E if (x+y-(q if axis else 1))%2 == 0 else N
        for h in (direction,(-direction[0],-direction[1])):
            coords[x,y,h] = len(coords)
            u,v = chart(x-h[0],y-h[1])
            if u == -1 and low <= v <= high:
                source.append(coords[x,y,h])
    table = []
    start = 0
    exits = {None:-1, 'return':-2, 'tail':-3}
    for (x,y,h), i in coords.items():
        bit = 1 << (i//2)
        if ((x+y)%4,x-y) in tape:
            start |= bit
        moves = []
        for b in (0,1):
            g = advance(h,b)
            a,c = x+g[0], y+g[1]
            if (a,c,g) in coords:
                moves.append(coords[a,c,g])
                continue
            r,d = chart(a,c)
            if d<low or d>high:
                moves.append(exits[None])
            elif r<0:
                moves.append(exits['return'])
            else:
                lock = not axis and high-low==10 and r==16 and d==4 and g==N
                moves.append(exits['tail'] if lock else -4)
        table.append((bit,*moves,chart(x,y)[0]))
    found = {start}
    stack = [start]
    ret = peak = steps = 0
    locks = Counter()
    while stack:
        old = stack.pop()
        for i in source:
            mask = old
            while i >= 0:
                bit,w,b,r = table[i]
                i = b if mask&bit else w
                mask ^= bit
                if r>peak:
                    peak=r
                steps += 1
            assert i != -4
            if i == -2:
                ret += 1
                if mask not in found:
                    stack.append(mask)
                    found.add(mask)
            if i == -3:
                upper = frozenset((x-8,y-8) for n,(x,y) in enumerate(pts)
                                  if x+y>=8 and mask>>n&1)
                locks[upper] += 1
    if locks:
        phases = Counter()
        for z,n in locks.items():
            valid = [p for p in (45,55) if tail(z,p)]
            assert len(valid)==1
            phases[valid[0]] += n
        assert len(locks)==3 and phases=={45:37252,55:3536}
    return len(found),ret,peak,steps


def check():
    if not __debug__:
        raise RuntimeError('run without -O')
    from time import monotonic
    start=monotonic()
    for row in DATA[:-1]:
        if row.startswith('axis '):
            a,parity,X,T,count,ret,quitnum = map(int,re.findall(r'=(\d+)',row))
            ans=run(11,0,a-1,parity,axis=True)
            assert ans[:3]==(count,ret,X)
        else:
            lo,hi,q,phase,rev,count,ret,X,steps,n45,n55=map(int,re.findall(
                r'\d+',row.replace('45=','').replace('55=','')))
            ans=run(16 if hi-lo==10 else (14 if phase else 12),lo,hi,q,phase,rev)
            assert ans==(count,ret,X,steps)
    assert DATA[-1]=='PASS' and len(DATA)==40
    print('all 39 cases passed in %.1f seconds' % (monotonic()-start))


if __name__=='__main__':
    check()
