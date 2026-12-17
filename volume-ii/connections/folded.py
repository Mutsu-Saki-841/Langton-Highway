"""Finite checks for folded.md and extreme_cuts.md. No period search.

Projection and endpoint tests include synthetic walks, with no assumption
of ant turns. The mod-four check uses only genuine finite ant histories.
"""
from collections import Counter
from random import Random

from replay import W


def require(condition, msg):
    if not condition:
        raise ArithmeticError(msg)


def clip(path, h, j, a, b, sign, bits=None):
    # path[0] and path[-1] are strictly outside the band, on opposite sides.
    # Only their adjacent inner neighbours matter; endpoints of retained
    # pieces are *doubled* midpoints of edges. They are computed before folding.
    H = b-a
    d = abs(h)+abs(j)
    mid = []
    moved = []
    changes = Counter()
    u = [h*x+j*y for x,y in path]
    lower = lambda t: t < a
    upper = lambda t: t > b
    inside = lambda t: a <= t <= b
    require(H > 2*d and sign*(u[-1]-u[0]) > H, "test geometry")
    require(not inside(u[0]) and not inside(u[-1]), "outside ends")
    for i in range(1,len(u)):
        if bits is not None and inside(u[i]):
            changes[path[i]] += 1-2*int(bits[i])
        if inside(u[i-1]) == inside(u[i]):
            continue
        edge = path[i-1],path[i]
        require(sum(abs(x-y) for x,y in zip(*edge)) == 1, "unit steps")
        x,y = map(sum,zip(*edge))
        mid.append((x,y))
        z = u[i-1] if inside(u[i]) else u[i]
        bound = a if lower(z) else b
        require(lower(z) or upper(z), "cut edge")
        X,Y = 2*bound-j*y,j*y
        require(abs(X-h*x) <= d, "boundary adjustment")
        moved.append((X,Y))

    def crossing(z, axis, endpoints):
        return sum((2*(k%2)-1) for k,q in enumerate(endpoints)
                   if q[axis] > z)

    # Use quarter-offset test values in doubled units, observing both sides
    # of every possible discontinuity. Sum at a given residue directly.
    n = len(mid)
    require(n % 2 == 0 and n > 0, "even number of endpoints")
    folded = [0]*(2*H)
    odd = 0
    weighted = 0
    for axis,scale in enumerate((h,j)):
        nums = [q[axis] for q in moved]
        for z in range(min(nums),max(nums)):
            value = crossing(z,axis,moved)
            residue = (z if not axis else 2*a-z-1) % (2*H)
            folded[residue] += value
            odd += value % 2
        coords = [q[axis] for q in mid]
        signed = Counter()
        if bits is not None:
            for z,delta in changes.items():
                signed[z[axis]] += delta*(-1 if z[1-axis]%2 else 1)
        for t in range(min(coords)//2,max(coords)//2+1):
            if 2*t in coords or crossing(2*t,axis,mid) % 2 == 0:
                continue
            weighted += abs(scale)
            if bits is not None:
                require(signed[t]%4 == 2,"signed odd line")
    require(all(v == sign for v in folded),"folding identity")
    require(odd >= 2*H, "projection length")
    require(weighted >= H-2*d*n, "odd line bound")
    return n, int(H > 2*d*n), weighted


def check_walks():
    rng = Random(95122026)
    count = nontrivial = largest = 0
    for h,j in ((1,-1),(-1,3),(1,3),(-3,-1),(2,-5)):
        for _ in range(60):
            x,y = (rng.randrange(-8,9) for _ in range(2))
            points = [(x,y)]
            base = h*x+j*y
            a,b = base+13,base+rng.randrange(64,186)
            def travel(goal,pol):
                nonlocal x,y
                while pol*(goal-h*x-j*y)>0:
                    step = rng.choice((pol,pol,pol,-pol))
                    if rng.randrange(2):
                        x += step*(1 if h>0 else -1)
                    else:
                        y += step*(1 if j>0 else -1)
                    points.append((x,y))
            for _ in range(rng.randrange(4)):
                travel(b+rng.randrange(3,13),1)
                travel(a-rng.randrange(3,13),-1)
            travel(b+13,1)
            for path,sgn in ((points,1),(points[::-1],-1)):
                n,good,_ = clip(path,h,j,a,b,sgn)
                largest=max(largest,n)
                count += 1
                nontrivial += good
    print("Synthetic arcs:",count,"positive RHS in (3):",nontrivial,
          "maximum endpoints:",largest)


def check_ant():
    x = y = 0
    dx,dy = 1,0
    board = set()
    path,bits = [],[]
    for i in range(45000):
        path.append((x,y))
        bit = int((x,y) in board)
        bits.append(bit)
        board.symmetric_difference_update(((x,y),))
        dx,dy = (dy,-dx) if not bit else (-dy,dx)
        x,y = x+dx,y+dy
    count = selected = most = 0
    for h,j in ((1,-1),(-1,3),(1,3),(-3,-1)):
        u = [h*x+j*y for x,y in path]
        i,k = sorted((u.index(max(u)),u.index(min(u))))
        scale = abs(h)+abs(j)
        sgn = 1 if u[i] < u[k] else -1
        for r in range(1,7):
            a = min(u)+scale+r
            b = max(u)-scale-r
            if b-a > 2*scale:
                n,_,weight = clip(path[i:k+1],h,j,a,b,sgn,bits[i:k+1])
                count += 1
                most=max(most,n)
                selected += weight
    print("Finite ant arcs:",count,"weighted selected lines:",selected,
          "maximum endpoints:",most)


def check_standard():
    x=y=0
    dx,dy=1,0
    path = []
    for bit in map(int,W):
        path.append((x,y))
        dx,dy = (dy,-dx) if not bit else (-dy,dx)
        x,y=x+dx,y+dy
    require((x,y,dx,dy)==(2,2,1,0),"standard displacement")
    p=len(W)
    track=path+[(x+2,y+2) for x,y in path]
    costs = {}
    for a in range(2*p):
        first = {}
        for r in range(a,min(a+p,2*p)):
            first.setdefault(track[r],int(W[r%p]))
            costs[a,r+1] = sum(first.values())
    u=[x-y for x,y in track]
    G=W.count('0')-W.count('1')
    H=max(u)-min(u)
    contour=Counter()
    levels=Counter()
    for i in range(p):
        r,s=sorted((u[i],u[i+1]))
        contour[s]+=1
        levels[u[i]]+=1-2*int(W[i])
    require(sum(contour.values()) == p and sum(levels.values())==G,"totals")
    for j in range(min(u),max(u)+1):
        for k,l in ((j,j+1),(j+1,j)):
            require(contour[k]<=3*contour[l]+2*levels[j],"local recurrence")
    require(p <= (3**((H+2)//2)-1)*G, "oblique time bound")
    ext=[]
    for s in range(p):
        for t in range(s+1,s+p):
            U = costs[s,t]+costs[t,s+p]
            if u[s]==min(u) and u[t]==max(u):
                require(H <= 30+12*U,"extreme estimate")
                ext.append(U)
            require(U<=costs[s,s+p]+costs[t%p,t%p+p],"two arc costs")
    print("W ordered splits:",p*(p-1),"extreme pairs:",len(ext),
          "U range:",(min(ext),max(ext)),"H:",H,"G:",G)


if __name__ == "__main__":
    check_walks()
    check_ant()
    check_standard()
    print("OK. These are finite identities, not a nonstandard-period search.")
