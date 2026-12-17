"""Integer oblique cuts with virtual edges. Test every phase cut on P_104."""
from collections import Counter
from cycle_remainders import sample
from queue_check import D as AXES, trace


def build(points, v, h, j):
    slope = [h*x+j*y for x, y in AXES]
    B, D = v[0], h*v[0]+j*v[1]
    assert D > 0
    # Virtual event (s, d, current heading, index 0 = real, bit or -1).
    E = []
    for x, y, f, bit in points:
        out = (f+1-2*bit) % 4
        step = slope[out]
        d = h*x + j*y
        E.append((x, d, f, 0, bit))
        for i in range(1, abs(step)):
            E.append((x+AXES[out][0], d+(i if step>0 else -i), out, i, -1))
    assert 2*len(E) == (abs(h)+abs(j))*len(points)
    return E, B, D


def cut(E, B, D, points, v, h, j, c):
    P = len(E)
    def get(t):
        q, i = divmod(t, P)
        s, d, *suffix = E[i]
        return (s+B*q, d+D*q, *suffix)
    def port(t):
        u, v = get(t-1), get(t)
        assert abs(u[1]-v[1])==1 and abs(u[0]-v[0])<=1
        return (u[:4], v[:4])
    def shift(edge):
        return tuple((s+B, d+D, f, i) for s, d, f, i in edge)
    times = sorted(i - ((e[1]-c)//D)*P for i,e in enumerate(E))
    phases = {}
    runs = []
    for t in times:
        s,d,f,i,b = get(t)
        assert c <= d < c+D
        if i == 0:
            y, rem = divmod(d-h*s,j)
            assert rem==0
            assert phases.get((s,y),0)==b
            phases[s,y]=1-b
        if not runs or t!=runs[-1][-1]+1:
            runs.append([])
        runs[-1].append(t)
    assert sum(phases.values())==sum(1-2*b for *_, b in points)
    ins, outs, nodes = [], [], []
    call = 0
    for a, group in enumerate(runs):
        entry = port(group[0])
        exit = port(group[-1]+1)
        if entry[0][1] < c:
            ins.append(entry)
            nodes.append([])
            assert len(ins)==len(outs)+1
        else:
            assert entry[0][1]==c+D
        nodes[-1].append(group)
        if exit[1][1] < c:
            outs.append(exit)
        else:
            assert exit==shift(ins[call])
            if call==len(ins)-1:
                assert a==len(runs)-1
            else:
                assert port(runs[a+1][0])==shift(outs[call])
                nodes[-1].append(call)
            call+=1
    k=len(ins)
    assert len(runs)==2*k-1 and call==k
    def emit(node,depth):
        for item in nodes[node]:
            if isinstance(item,int):
                yield from emit(item,depth+1)
            else:
                for t in item:
                    yield t+depth*P
    restored = list(emit(k-1,0))
    assert restored==list(range(restored[0],restored[0]+P))
    real = [get(t) for t in restored if get(t)[3]==0]
    sequence = ''.join(str(event[-1]) for event in real)
    positions, delta = trace(sequence, real[0][2])
    assert delta==v
    assert [(real[0][0]+x,real[0][1]+h*x+j*y,f,0,b) for x,y,f,b in positions]==real
    # Compare k with the independent count on unexpanded, translated unit steps.
    ups = downs = 0
    for x,y,f,b in points:
        i,l = AXES[(f+1-2*b)%4]
        diff = ((h*(x+i)+j*(y+l)-c)//D - (h*x+j*y-c)//D)
        ups += max(0, diff)
        downs += max(0,-diff)
    assert ups==k and downs==k-1
    n = ups+downs
    A = 3**((D+1)//2)
    assert P <= (A-1)*sum(phases.values())+(3*A-2)*n
    assert 2*n >= len(points)*(abs(h)//D+abs(j)//D)
    return k


def main():
    if not __debug__:
        raise RuntimeError("Assertions must be enabled.")
    W = sample()[1]
    stats = Counter()
    directions = [(1,2),(3,-2),(5,4),(2,4),(-2,-1),(-1,3)]
    for heading in range(4):
        for repeats in (1,2,3):
            points,v = trace(W*repeats,heading)
            for h,j in directions:
                D = h*v[0]+j*v[1]
                if D<=0:
                    continue
                E, B, D = build(points,v,h,j)
                for c in range(D):
                    k = cut(E,B,D,points,v,h,j,c)
                    stats["all"] += 1
                    stats["long_jump"] += (max(abs(h),abs(j))>D)
                    stats["max_k"] = max(stats["max_k"],k)
    print(dict(stats))


if __name__=="__main__":
    main()
