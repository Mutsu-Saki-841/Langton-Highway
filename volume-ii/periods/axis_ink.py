"""A record penalty in the axis ink estimate, pure Python.

Choose a horizontal-first pair, with weight 3*gain_H + gain_V - 2.
No files and no third-party packages are loaded. Coordinates: right, up.
"""
from collections import defaultdict, deque
from itertools import product
from fractions import Fraction as F

STEP = ((1,0), (0,-1), (-1,0), (0,1))


def walk(head, word, fresh=None):
    x = y = 0
    color = {(-1,0):1} if fresh == 1 else {}
    after_two = None
    for i, b in enumerate(word):
        pos = x, y
        if pos in color:
            if color[pos] != b:
                return None
        elif fresh is not None and pos[fresh] >= 0 and b:
            return None
        color[pos] = 1-b
        head = (head+1-2*b) % 4
        u,v = STEP[head]
        x += u
        y += v
        if i == 1:
            after_two = head, x, y
    return after_two


def build():
    nodes = set()
    edges = []
    for head in (0,2):
        for w in product((0,1), repeat=14):
            result = walk(head,w)
            if result is None:
                continue
            h2, dx, dy = result
            u = head,w[:12]
            v = h2,w[2:]
            nodes.update((u,v))
            edges.append((u,v,3*(1-2*w[0])+(1-2*w[1])-2))
    phi = dict.fromkeys(nodes, 0)
    for round_id in range(1, len(nodes)+1):
        new = phi.copy()
        for i, j, weight in edges:
            new[j] = max(new[j], phi[i]+weight)
        if new == phi:
            break
        phi = new
    tight = defaultdict(list)
    for i, j, weight in edges:
        extra = phi[j]-phi[i]-weight
        assert extra >= 0 and extra % 2 == 0
        if extra == 0:
            tight[i].append(j)
    print("states",len(nodes),"edges",len(edges),"rounds",round_id,
          "potential",max(phi.values()),"tight",sum(map(len,tight.values())))
    return nodes,tight


def shift_mask(seen, move):
    # Offset -2 means any position <= -2. Offset +2 means any >= 2.
    new = set()
    for z in seen:
        if abs(z)==2:
            new.add(z)
        if -2 <= z-move <= 2:
            new.add(z-move)
    return frozenset(new)


def update(axis, state, depth, seen):
    head, bits = state
    a = (head+1-2*bits[0]) % 4
    b = (a+1-2*bits[1]) % 4
    dy = STEP[a][1]
    dx = STEP[b][0]
    assert abs(dx)==abs(dy)==1
    advance = (dx,dy)[axis]
    transverse = (dy,dx)[axis]
    # Record distance 4 means at least 4. No read one step away can then
    # lie on the record line.
    if depth == 0:
        if bits[0] and 0 not in seen:
            return
        seen = seen | {0}
    if axis==0 and depth==0:
        if bits[1] and dy not in seen:
            return
        seen = seen | {dy}
    if axis==1 and depth==dy:
        if bits[1] and 0 not in seen:
            return
        seen = seen | {0}
    if depth==0 and advance==1:
        if axis==1 and bits[1]:
            return
        yield -1, None       # strictly new line
        return
    new = shift_mask(seen,transverse)
    yield min(4,depth-advance),new
    if depth==4 and advance==1:
        yield 4,new


def one_more(axis, eligible, starts, tight):
    initial = frozenset({-1} if axis==1 else ())
    stack = deque((u,0,initial) for u in starts)
    reached = set(stack)
    ends = set()
    while stack:
        u,depth,seen = stack.popleft()
        for value,mask in update(axis,u,depth,seen):
            for v in tight[u]:
                if value < 0:
                    if v in eligible:
                        ends.add(v)
                elif (v,value,mask) not in reached:
                    reached.add((v,value,mask))
                    stack.append((v,value,mask))
    print("axis",axis,"start",len(starts),"reachable",len(reached),"next",len(ends))
    return ends


def direct(axis,nodes,eligible,reward=4):
    """Regenerate the complete transitions by a shift by two bits.
    For arbitrary 14-bit concatenations, both the prefix and suffix check
    are necessary; the middle may still harbor an inconsistent revisit.
    """
    edges = defaultdict(list)
    for u in nodes:
        head,w = u
        h,_,_ = walk(head,w)
        for x,y in product((0,1),repeat=2):
            if walk(head,w+(x,y)) is None:
                continue
            v = h,w[2:]+(x,y)
            assert v in nodes
            edges[u].append(v)
    assert sum(map(len,edges.values()))==7360
    initial = frozenset({-1} if axis else ())
    queue = deque((u,0,initial) for u in eligible)
    known = set(queue)
    graph = defaultdict(list)
    while queue:
        state = queue.popleft()
        u,d,seen = state
        _,w = u
        score = 3*(1-2*w[0])+(1-2*w[1])-2
        for distance,mask in update(axis,u,d,seen):
            for v in edges[u]:
                if distance < 0:
                    if v not in eligible:
                        continue
                    dest = v,0,initial
                else:
                    dest = v,distance,mask
                graph[state].append((dest,score+reward*int(distance<0)))
                if dest not in known:
                    known.add(dest)
                    queue.append(dest)
    phi = dict.fromkeys(known,0)
    for turn in range(1,100):
        fresh = phi.copy()
        for u,candidates in graph.items():
            for v,score in candidates:
                fresh[v] = max(fresh[v],phi[u]+score)
        if phi==fresh:
            break
        phi=fresh
    assert all(phi[u]+score<=phi[v] for u in graph for v,score in graph[u])
    print("axis",axis,"reward",reward,"states",len(known),
          "edges",sum(map(len,graph.values())),"rounds",turn,"potential",max(phi.values()))


def coefficients():
    gain = F(159,136)
    for k in (100,101):
        for penalty in (0,4):
            x = F(12*k-14-8*penalty,13)
            y = (7*x-4*k+2)/8
            assert y == (9*x-4*k-2*penalty)/14 < x/3
            assert x > 62
            assert 398-4*k < 0 < 524-4*k-2*penalty
            r = (x-52)/(y+4)
            print("budget",k,"penalty",penalty,"x",x,"y",y,
                  "ratio",r,"conclusion",1/(54+min(gain,r)))
    assert r == F(490,419) and r-gain == F(19,56984)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Assertions must be enabled.")
    nodes, tight = build()
    for axis in (0,1):
        good = {state for state in nodes if state[0]==0 and walk(*state, axis) is not None}
        ends = one_more(axis, good, good, tight)
        assert not one_more(axis, good, ends, tight)
        direct(axis, nodes, good)
    coefficients()
