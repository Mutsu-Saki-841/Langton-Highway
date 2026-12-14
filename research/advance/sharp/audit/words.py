"""Independent physical, local and extremal word checks for the N14 audit.

A periodic tail is certified site by site on its translation quotient.
The two-parameter forbidden family is checked by preserving the order of
all interval endpoints under a bounded reduction, not by sampling.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from functools import cache
from itertools import product
from reverse_dual import (A, B, C, D, FORBIDDEN, SOURCE, W, U, check, phase, blank, factors)


def walk(w, pos=0j, head=1j):
    cells = []
    for b in w:
        cells.append((pos, int(b)))
        head *= 1j if b == '1' else -1j
        pos += head
    return cells, pos, head


def collision(w):
    last = {}
    for j, (p, b) in enumerate(walk(w)[0]):
        if p in last and last[p][0] == b:
            return last[p][1], j, p
        last[p] = b, j
    return None


def first(w):
    need = {}
    visits = walk(w)[0]
    for p, b in reversed(visits):
        need[p] = b
    return {p for p in need if need[p]}


def support(log):
    return {p for p, b in log}


def translate(points, d):
    return {x+d for x in points}


def certify(prefix, y, ink=None):
    """Every site of every future copy, by sorting visits modulo its drift."""
    log, p0, h = walk(prefix)
    repeat, p1, h1 = walk(y, p0, h)
    v = p1 - p0
    check(h == h1 and abs(v.real) == abs(v.imag) == 2, "standard translation")
    if ink is None:
        ink = first(prefix + y)
    board = ink.copy()
    for j, (pos, b) in enumerate(log):
        check((pos in board) == bool(b), ("prefix", j))
        board.symmetric_difference_update((pos,))

    def lane(pos):
        # Canonical representative of the coset, then integral offset along v.
        offset = int(pos.real) // int(v.real)
        return pos-offset*v, offset

    classes = defaultdict(list)
    for t, (pos, b) in enumerate(repeat):
        a, k = lane(pos)
        classes[a].append((-k, t, b))
    for a, steps in classes.items():
        steps.sort()
        high = -steps[0][0]
        low = -steps[-1][0]
        check(steps[0][2] == 0, ("black input far ahead", a))
        for x, z in zip(steps, steps[1:]):
            check(x[2] != z[2], ("periodic collision", a, x, z))
        # Sites at offset j see precisely the events of offset <= j.
        for j in range(low, high+1):
            bit = next(b for neg, t, b in steps if -neg <= j)
            check((a + j*v in board) == bool(bit), ("near input", a, j))
    for pos in board:
        a, j = lane(pos)
        check(a not in classes or j <= -classes[a][0][0], ("far input", pos))
    e = len(prefix)
    while e and prefix[e-1] == y[(e-1-len(prefix)) % len(y)]:
        e -= 1
    return e, ink


@cache
def good(r):
    return factors(W, r)


def defect(prefix, y, r):
    w = prefix + y * ((r+103)//104)
    return sum(w[i:i+r] not in good(r) for i in range(len(prefix)))


def cyclic(w, r):
    s = w * (1+(r+len(w)-1)//len(w))
    return sum(s[i:i+r] not in good(r) for i in range(len(w)))


def forbidden():
    check(len(set(FORBIDDEN)) == len(FORBIDDEN) == 28, "literal list")
    for i,w in enumerate(FORBIDDEN,1):
        check(set(w) <= {'0','1'} and collision(w) is not None, ("literal", i))
    print("All 28 forbidden literals have a consecutive same-color revisit.")

    lc, pc, hc = walk(C)
    la, pa, ha = walk(A, pc, hc)
    lb, pb, hb = walk(B, pc, hc)
    lr, pr, hr = walk(A, pb, hb)
    check(ha == hc and hr == hb and pa-pc == 4 and pr-pb == -4, "opposite shifts")
    # Each template uses a fixed local row and x mod 4.  Its finite
    # interval endpoints have constants floor(x/4) or floor(x/4)+1.
    lists = [lc,la,lb,lr] + [walk(d,pb,hb)[0] for d in D]
    offsets = [int(x.real)//4 for log in lists for x, _ in log]
    M = max(offsets)+1-min(offsets)
    # Split by the sign of n-p and truncate two nonnegative independent
    # coordinates.  Every relative order of endpoints is preserved.
    points = {(i, i+j) for i,j in product(range(M+2), repeat=2)}
    points |= {(p,n) for n,p in points}
    for n,p in sorted(points):
        for d in D:
            check(collision(C+A*n+B+A*p+d) is not None, ("fold witness",n,p,d))
    print("Two-parameter fold endpoint constants", min(offsets), max(offsets)+1,
          "spread", M, "representative pairs",len(points), "verified words",2*len(points))


def locality():
    original = blank(9977)
    check(certify(original, W, set())[0] == 9977, "white-board onset")
    check(len(good(4)) == 16 and len(good(20)) == 104, "short factors")
    exceptions = None
    for r in range(15,22):
        new = {v+a for v in good(r-1) for a in '01' if v[1:]+a in good(r-1)} - good(r)
        if r < 21:
            check(not new, ("short overlap", r))
        else:
            exceptions = new
    check(exceptions == {'000100001111010000100','100100001111010000101'}, "exception list")

    # Independent physical prefix enumeration.  Start from the empty word.
    # Every 14-legal continuation has its initial shorter words in F_r.
    past = {}
    counts = Counter()
    maxright = [-1]*89
    clusters = Counter()

    def grow(w, p, h, absent):
        n = len(w)
        counts[n] += 1
        if n >= 21 and w[-21:] in exceptions:
            absent = absent + (n-21,)
        if absent:
            check(len(absent) <= 3, "too many exceptions")
            for i in absent:
                if i < len(maxright):
                    maxright[i] = max(maxright[i], n-i-21)
            if absent[0] == 0:
                check(n <= 92, "93-bit failure")
                for size in range(1,4):
                    for tail in product('01',repeat=size+1):
                        t = w + ''.join(tail)
                        if t[-14:] not in good(14):
                            continue
                        if any(t[i:i+14] in good(14) for i in range(n-13,n-13+size)):
                            continue
                        if collision(t):
                            continue
                        clusters[size] += 1
                        check(len(absent) == 1 and (size != 1 or n-13 == 9),
                              ("bad cluster",size,n-13,absent))
        if n >= 181:
            return
        old = past.get(p)
        for b in '01':
            if old == b or w[-13:]+b not in good(min(n+1,14)):
                continue
            past[p] = b
            v = h*(1j if b == '1' else -1j)
            grow(w+b,p+v,v,absent)
        if old is None:
            del past[p]
        else:
            past[p] = old
    grow('',0j,1j,())
    border = tuple((i,k+1) for i,k in enumerate(maxright) if not i or k != maxright[i-1])
    check(border == ((0,72),(20,56),(50,42),(51,41),(52,40),(53,39),
                     (55,29),(73,11),(85,10),(87,9),(88,3)), "context frontier")
    check(counts[93] == 202, "93 count")
    check(min(i+j for i,j in border) == 72 and min(max(i,j) for i,j in border) == 50,
          "margin optima")
    # A suffix of any number of these copies supplies the unbounded left side.
    v, b = phase(41), '10010000111101000010110'
    log, step, h = walk(v)
    check(step == 2+2j and h == 1j, "V displacement")
    xs = [p.real for p, _ in log+walk(b)[0]]
    check(max(xs)-min(xs) < 20 and b[:21] in exceptions and len(b)==23, "V overlap")
    ext = v*10 + b
    check(collision(ext) is None and all(ext[i:i+14] in good(14) for i in range(len(ext)-13)),
          "left extension")
    print("Physical 14-legal words at 93 and 181",counts[93], counts[181])
    print("Minimal context pairs",border)
    print("First-exception extensions ending in a short cluster", dict(sorted(clusters.items())))


def axial():
    z = phase(23)
    ul, du, h = walk(U)
    zl, dz, k = walk(z)
    check((du,h,dz,k) == (-4j,1j,-2-2j,1j), "axial translations")
    check(U in factors(A,28), "axial period")
    check(collision(U*2) is None and collision(U+z) is None, "axial overlap")
    up, zp = support(ul), support(zl)
    ys = {int(v.imag) for v in up}
    check((min(ys),max(ys)) == (-5,0) and max(p.imag for p in zp)==0, "axial spans")
    check(translate(up,-du) & up == {1+0j,1-1j}, "consecutive U copies")
    check(translate(up,-du) & zp == {1-1j,-1j}, "first Z")
    pu, pz = first(U), first(z)
    check(len(pu)==6 and len(pz)==16 and (1-1j) in pu and
          {1-1j,-1j} <= pz, "seed deletions")
    check(certify('',z,pz)[0] == 0, "Z alone")
    for n in (1,2,7,21):
        ink = pu.copy()
        for i in range(1,n):
            ink |= translate(pu-{1-1j}, i*du)
        ink |= translate(pz-{1-1j,-1j}, n*du)
        check(ink == first(U*n+z) and len(ink) == 5*n+15 and
              certify(U*n,z,ink)[0] == 28*n-2, ("axial seed",n))
        check(defect(U*n,z,14) == n+10 and defect(U*n,z,21) == 9*n+9, "axial constants")
    check([defect(U,z,r) for r in range(5,14)] == [0,2,4,5,6,7,8,9,10], "short axial")
    d = {r:cyclic(U,r) for r in range(5,175)}
    for r in range(5,175):
        wanted = (0 if r<=13 else r-13 if r<=20 else 9 if r==21 else min(28,r-11))
        check(d[r] == wanted, ("axial conversion",r))
    check(all(d[r+1]-d[r] == (2 if r in (20,21) else 1) for r in range(14,39)),
          "axial increments")
    print("U^n W_23^infinity. Seed and seam checked, all cyclic slopes through 174.")


def endpoints():
    rows = []
    for i, s, mass, k, r, value in SOURCE['ENDS']:
        y = phase(i)
        e, ink = certify(s,y)
        check(e == len(s) and len(ink) == mass and defect(s,y,14)==k, "endpoint data")
        check(defect(s,y,r+1)-defect(s,y,r)==value, "endpoint increment")
        if r == 4:
            check(e==1 and (s+y)[:5] == '01010' and '01010' not in good(5), "first defect")
        rows.append((i,e,mass,k,r,value))
    check(rows==[(102,1,14,1,4,1),(16,47,26,2,58,1),(0,70,24,4,73,1),(16,170,43,11,78,2)],
          "lower witness list")
    print("Tail phase, E, mass, K, increment length and increment",rows)
    y = phase(95)
    q = y[:70] + SOURCE['middle'] + y[-79:]
    s = y*2+q
    e,ink = certify(s,y)
    bad = [i-208 for i in range(len(s)) if (s+y)[i:i+14] not in good(14)]
    check((len(q),e,len(ink)) == (256,385,56), "turn data")
    check(bad==[59,87,138,139,140,141,142,143,175,176], "turn bad markers")
    check(all(defect(s,y,r)==r+106 for r in range(174,180)), "transition values")
    print("Q witness E=385, mass=56, K=10. Counts 174..179",
          [defect(s,y,r) for r in range(174,180)])


def bridges():
    x, h = phase(5), SOURCE['H']
    check(h == '00011011010110' and x[:9] == h[:9] and
          x[-12:] == h[-12:] and h[1:10] not in good(9), "marker")
    for v,delta,low,high in ((x,2+2j,-3,7),(h,3+1j,-2,4)):
        log,d,heading = walk(v)
        vals = [int(p.real+p.imag) for p, _ in log]
        check((d,heading,min(vals),max(vals)) == (delta,1j,low,high), "bridge span")
    triples = list(product((x,h), repeat=3))
    check(all(collision(''.join(t)) is None for t in triples), "triple compatibility")
    masses = [(len(first(u+x))-len(first(u)), len(first(u+h))-len(first(u)))
              for u in ('',x,h,x+x,x+h,h+x,h+h)]
    check(masses == [(12,7),(0,3),(10,5),(0,3),(8,5),(0,3),(10,5)], "mass table")
    for d,n in product((1,2,4,7),(1,2,5)):
        s = (x*d+h)*n
        _, ink = certify(s,x)
        check(len(ink) == 12+11*n and defect(s,x,14)==6*n, "bridge mass")
        for r in (9,14,79,103,104,174,178,179,180,104*d-1,104*d):
            if r<=104*d:
                check(defect(s,x,r) == n*(r-8), ("bridge conversion",d,n,r))
    print("All eight X,H triples and all mass increments verified",masses)
    print("Tested both sides of the first 104-bit gap and the tilted transition.")


if __name__ == '__main__':
    forbidden()
    locality()
    axial()
    endpoints()
    bridges()
    print("PASS physical, local and lower-bound checks")
