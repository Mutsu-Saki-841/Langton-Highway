"""Independent polynomial and finite geometry checks for LINES and PLAQUETTE.

Uses no project files and no third-party package. Run with assertions enabled.
The polynomial calculations use exact, unreduced rational functions over Z[U,V].
"""
from math import prod

if not __debug__:
    raise SystemExit("Run Python without -O or -OO.")


def multiply(f, g):
    out = {}
    for (a, b), x in f.items():
        for (u, v), y in g.items():
            k = (a + u, b + v)
            out[k] = out.get(k, 0) + x*y
    return {k: n for k, n in out.items() if n}


def add(f, g):
    out = f.copy()
    for k, val in g.items():
        out[k] = out.get(k, 0) + val
    return {k: n for k, n in out.items() if n}


def lift(x):
    return x if isinstance(x, Rat) else Rat({(0, 0): x} if x else {})


class Rat:
    def __init__(self, n, d=None):
        self.n = n
        self.d = d if d is not None else {(0, 0): 1}
        assert self.d

    def __neg__(self):
        return Rat({k: -v for k, v in self.n.items()}, self.d)

    def __mul__(self, rhs):
        rhs = lift(rhs)
        return Rat(multiply(self.n, rhs.n), multiply(self.d, rhs.d))
    __rmul__ = __mul__

    def __add__(self, rhs):
        rhs = lift(rhs)
        if self.d == rhs.d:
            return Rat(add(self.n, rhs.n), self.d)
        return Rat(add(multiply(self.n, rhs.d), multiply(rhs.n, self.d)),
                   multiply(self.d, rhs.d))
    __radd__ = __add__

    def __sub__(self, rhs):
        return self + (-rhs)

    def __rsub__(self, lhs):
        return lhs + (-self)

    def __truediv__(self, rhs):
        rhs = lift(rhs)
        return self * Rat(rhs.d, rhs.n)

    def __rtruediv__(self, lhs):
        return lift(lhs) / self

    def __pow__(self, exponent):
        if exponent < 0:
            return Rat(self.d, self.n)**(-exponent)
        out = lift(1)
        for _ in range(exponent):
            out = out * self
        return out

    def __eq__(self, rhs):
        rhs = lift(rhs)
        return multiply(self.n, rhs.d) == multiply(rhs.n, self.d)


U, V = Rat({(1, 0): 1}), Rat({(0, 1): 1})


def symbols(x, y, d):
    S, q = x+y, x*y
    lam, mu = 1-d/x, 1-d/y
    L, R = lam*x*x/(1-q), mu*y*y/(1-q)
    A = q*(3-S)+d*(S*S-2*S-q)
    B = q*(mu-lam)+(mu*y*q+lam*q*q-lam*q*q*y)/(1-q)-R
    C = q*(lam-mu)+(lam*x*q+mu*q*q-mu*q*q*x)/(1-q)-L
    D = -d-q*(lam+mu)
    f = (S+3*q-1-(3+S-q)*d)/(1-q)
    t = y/x
    # Direct geometric sums. The exceptional k=1 term is included by the
    # negative continuation 1 - mu*(1+1/t+1/t^2) = -mu/t^2 in that case.
    arm = ((x+q)*lam+(y+q)*mu)/(1-q)
    assert f == arm-1-y*(1-mu)
    assert A == q*(lam+mu) - y*y*(1-mu*(1+1/t)) + y**3*(1-mu*(1+1/t+1/t**2))
    return A, B, C, D+A, L+R, f


def polynomial_check():
    a, b = 1+U, 1+V
    x, y = 1/a, 1/b
    q, S = x*y, x+y
    d = (S+3*q-1)/(3+S-q)
    A, B, C, v, _, f = symbols(x, y, d)
    assert f == 0
    H = ((1+U)*(1+V))**2*(4+4*U+4*V+3*U*V)

    def P(s, t):
        return (s*s*(t**3+2*t*t+2*t)+s*(4*t**3+11*t*t+19*t+8)
                +4*t**3+8*t*t+12*t+4)

    terms = [
        (A, 2*U**2*V**2*(U+V)+U*V*(U**2+V**2)+16*U**2*V**2
         +13*U*V*(U+V)+4*(U**2+U*V+V**2)),
        (1+v+B+C, 4*U*V*(U+2)*(V+2)*(1+U)*(1+V)),
        (1+v-B-C, 2*(U+2)*(V+2)*(2*U*U*V*V+3*U*V*(U+V)+2*(U*U+V*V))),
        (1-v+B-C, 2*(1+U)*P(U, V)),
        (1-v-B+C, 2*(1+V)*P(V, U)),
    ]
    for target, explicit in terms:
        assert H*target == explicit
        assert explicit.d == {(0, 0): 1} and explicit.n
        assert all(c > 0 for c in explicit.n.values())

    A, _, _, _, side, f = symbols(x, y, q/S)
    assert A == q-q*q/S
    assert side == (x**3+y**3)/(S*(1-q))
    assert f*(1+y/x) == (4-(a-1)*(b-1)*(a+b+3))/(b*(a*b-1))
    A, _, _, _, side, f = symbols(x, y, x)
    assert A == x*(y-x)-x*x*(1-x)
    assert side == y*(y-x)/(1-q)
    assert f == -(1+x)**2*(1-y)/(1-q)

    A, B, C, v, _, _ = symbols(x, lift(1), x/(1+x))
    assert A == x/(1+x) and v == -x
    assert B == (-x**2+x-1)/(1+x) and C == x*(2*x-1)/(1+x)
    assert B+C == x-1
    assert (1+x)*(1+x+B-C) == 2*x*(2-x)
    assert (1+x)*(1+x-B+C) == 2*(1+2*x*x)
    print("Z[U,V] cross-products passed for the five positivity identities, both endpoints and the axis.")


def periodic():
    # Reconstruct the east tile from the incoming and outgoing headings.
    x, y = 0, 2
    p, q = 1, 0
    path = {}

    def turn(u, v):
        nonlocal x, y, p, q
        assert p*v or q*u
        assert (x, y) not in path
        path[x, y] = (p+q)*(u+v)
        x, y, p, q = x+u, y+v, u, v

    for bit in "111100011":
        g = 1 if bit == "1" else -1
        turn(q*g, p*g)
    assert (x, y) == (2, 1)
    while x < 23:
        turn(1, 0)
        if x < 23:
            turn(0, 1-2*y)
    assert y == 1
    turn(0, 1)
    turn(1, 0)
    assert (x, y) == (24, 2)
    path.update({(23-u, v+9): -sign for (u, v), sign in path.items()})
    assert sum(path.values()) == 0
    base = [0]*4
    links = {}
    for i in range(24):
        for j in range(18):
            square = [(i, j), ((i+1)%24, j), (i, (j+1)%18), ((i+1)%24, (j+1)%18)]
            for omit in range(4):
                tri = [p for k, p in enumerate(square) if k != omit]
                free = frozenset(p for p in tri if p not in path)
                signs = prod(path[p] for p in tri if p in path)
                if not free:
                    base[omit] += signs
                if len(free) == 2:
                    links.setdefault(free, []).append(((i, j), omit, signs))
    assert base == [-5, 5, 5, -5]
    used = set()
    for i in range(6, 16, 2):
        for y, sign in [(2, -1), (17, 1)]:
            pair = frozenset([(i, y), (i+1, y)])
            assert not pair.intersection(used)
            used.update(pair)
            for _, k, g in links[pair]:
                base[k] += sign*g
    assert not any(base)
    for k, pair in enumerate([[(0, 5), (1, 5)], [(2, 5), (3, 5)],
                              [(0, 4), (1, 5)], [(2, 5), (3, 4)]]):
        assert not used.intersection(pair)
        assert links[frozenset(pair)] == [((2*(k%2), 4), k, 1-2*(k%2))]
    print("24 x 18 torus passed for the ten simultaneous pairs and four individual perturbations.")


def axial():
    # Crossing-block moments by direct spin enumeration. Each row and
    # column marginal is tested for both k=1 and k=2 at every pure product.
    tested = 0
    for k in range(1, 17):
        for K in (2, 3, 8, 32):
            path = {(j, -j): -1 for j in range(k+1)}
            path.update({(j, -j-1): -1 for j in range(k)})
            for i in range(K):
                for z in [(-i-1, -i), (-i-1, -i-1), (k-i, -k-i-1), (k-i-1, -k-i-1)]:
                    assert z not in path
                    path[z] = 1
            h = ((1, 0), (2, 0))
            v = ((k, 1-k), (k, 2-k))
            free = sorted(set(h+v))
            assert not set(path).intersection(free)
            for ph, pv in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
                laws = []
                for i in range(1<<len(free)):
                    law = {z: (-1)**((i>>j)&1) for j, z in enumerate(free)}
                    if prod(law[z] for z in h) == ph and prod(law[z] for z in v) == pv:
                        laws.append({**path, **law})
                actual = {}
                for (x, y) in laws[0]:
                    for a, b in [(1, 0), (0, 1)]:
                        total = [1]*len(laws)
                        j = 0
                        while (s := (x+a*j, y+b*j)) in laws[0]:
                            total = [t*law[s] for t, law in zip(total, laws)]
                            j += 1
                            if j >= 3 and j%2 and sum(total):
                                assert abs(sum(total)) == len(laws)
                                actual[x, y, b, j] = sum(total)//len(laws)
                assert actual == {
                    (-2, -1, 0, 3): -1, (-1, -1, 0, 3): 1,
                    (k-1, -k-2, 1, 3): -1, (k-1, -k-1, 1, 3): 1,
                    (0, 0, 0, 3): -ph, (k, -k, 1, 3): -pv}
                tested += 1
    print(tested, "axial cases passed, including the two crossing locations.")


if __name__ == "__main__":
    polynomial_check()
    periodic()
    axial()
