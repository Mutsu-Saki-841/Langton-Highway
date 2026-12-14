"""Independent exact cross products and sign checks for TRIPLES & MIXED."""
from audit import U, V, lift, symbols


def degree(poly):
    assert poly.d == {(0, 0): 1}
    return tuple(max(k) for k in zip(*poly.n))


def transform(poly, p, q, r, t):
    m, n = degree(poly)
    left = [p**i * q**(m-i) for i in range(m+1)]
    right = [r**j * t**(n-j) for j in range(n+1)]
    out = sum(c * left[i] * right[j] for (i, j), c in poly.n.items())
    assert degree(out)[1] == n
    assert all(c > 0 for c in out.n.values())
    return out.n


def verify():
    X, Y = 1+U, 1+V
    x, y = 1/X, 1/Y
    h = X*Y
    Q, W, J = h-1, 4-U*V, 4+4*U+4*V+3*U*V
    l, r = V*(X+1)**2, U*(Y+1)**2
    ll, rr = l*Y**2, r*X**2
    Z = ll+rr
    d = W/J
    assert 1-d/x == l/J and 1-d/y == r/J
    A, b0, c0, v, side, f = symbols(x, y, d)
    assert f == 0
    L, R = ll/(J*Q*h), rr/(J*Q*h)
    assert L == (1-d/x)*x**2/(1-x*y) and R == (1-d/y)*y**2/(1-x*y)
    assert side == L+R
    Ap = J*(3*h-X-Y) + W*((X+Y)**2-(2*X+2*Y+1)*h)
    vp = -W*h**2-(l+r)*h+Ap
    assert Ap == J*h**2*A and vp == J*h**2*v
    rho = -Ap*Q/(h*Z)
    assert rho == -A/side

    PB = (l/J)*y*y*(1-x) + y*(L-R)*rho
    PC = (r/J)*x*x*(1-y) + x*(R-L)*rho
    Pb = l*U*X*h*Z-X*(ll-rr)*Ap
    Pc = r*V*Y*h*Z+Y*(ll-rr)*Ap
    assert Pb == J*h**3*Z*PB and Pc == J*h**3*Z*PC
    b, c = Pb/(h**3*Z*X*W), Pc/(h**3*Z*Y*W)
    assert b == x*PB/d and c == y*PC/d
    assert (l/J)*x*y*(1-x)+x*(L-R)*rho == (1-r/J)*b
    assert (r/J)*x*y*(1-y)+y*(R-L)*rho == (1-l/J)*c

    b2, c2 = (r-l)*Q*h-r*X*U*h+l*X*V, (l-r)*Q*h-l*Y*V*h+r*Y*U
    assert b2 == J*Q*h*h*b0 and c2 == J*Q*h*h*c0
    B, C = Pb*Q-b2*h*Z, Pc*Q-c2*h*Z
    D, E = J*Q*h**3*Z, J*h**4*Z*W
    KL, KR = (h*Z-Ap*Q)*ll*h, (h*Z-Ap*Q)*rr*h
    assert B == D*(PB-b0) and C == D*(PC-c0)
    assert KL == D*(1+rho)*L and KR == D*(1+rho)*R
    M = (J*h*h+vp)*h*h*Z*W-J*Y*Pb
    assert M == E*(1+v-b) and J*X*Pc == E*c
    last = r*Q*M-J*h*W*(C-KL)
    assert last == J*Q*E*((r/J)*(1+v-b)-(C-KL)/D)
    slack = (J*h**3-J*h*h-vp)*Z-J*h*Ap*Q
    assert slack == J*h**3*Z*(1-x*y*(-rho+1+v))
    print("All rational functions and the nine clearing factors agree in Z[U,V].")

    s, t = U, V
    first = 4*s, 5*(1+s), 4*s*t, 5*(1+s)*(1+t)
    second = 4+5*s, lift(5), 100*t, (4+5*s)*(29+5*s)*(1+t)
    tests = [
        (B, (9, 8), 126, 225),
        (C, (8, 9), 139, 260),
        (2*KR-B, (9, 8), 144, 225),
        (-vp, (3, 3), 28, 36),
        (Pb, (8, 6), 84, 133),
        (M-J*X*Pc, (9, 9), 160, 270),
        (M+J*X*Pc, (9, 9), 159, 270),
        (last, (11, 12), 282, 455),
        (slack, (7, 7), 112, 176),
    ]
    for i, (poly, degrees, a, b) in enumerate(tests):
        assert degree(poly) == degrees
        p, q = transform(poly, *first), transform(poly, *second)
        assert len(p) == a and len(q) == b
        assert {0, degrees[1]} <= {j for _, j in p}
        assert q.get((0, 0), 0) > 0
        print(f"{i+1:2}  degrees {degrees}  positive terms {len(p):3} / {len(q):3}")
    print("All nine polynomial expansions passed, including the two boundary tests.")


if __name__ == "__main__":
    verify()
