"""Exact integer verification for CROSS-FLOW.md. Python 3.9+, no dependencies.

An entry in row h at column l gives the bounded correction for a+e=h,
min(a,e)=l. Above row 65 take 7. The table can also be found by starting
with zero at h<=65 and repeatedly relaxing inequalities backward.
"""

TRIANGLE = ((), (0,), (1, -1), (1, 1, -2), (0, 2, -1, -2), (2, 1, 0, 0, -1))
CORRECTION = """0
3
52
34
252
453
3534
6664
45454
45554
466656
555654
4546654
4566553
45555634
44446664
355657454
444555754
3445466656
4445655654
34444556654
44345566553
444446565534
443444556664
4444355657454
4444446665554
44443445566656
44444445655654
344434466656354
444444345566553
3444444446565534
4444443466656644
34444444455657454
44344444446665554
444444443656566446
443444444455655654
4444344434466656354
4444444445555566443
44443444444546565534
44444444443466656644
344434444456455655454
444444344444456665554
3444444444453656566446
3344443444456655655553
55555555555555566656555
55555555555555555566555
555555555555566656555555
555555555555555566656655
5555555555555556555655555
5555555555555556656655555
55555555555555555656566556
55555555555555556655655555
555555555555555656566556555
555555555555555555555566555
5555555555555555566656555555
5555555555555555655566556555
55555555555555555556555655555
55555555555555555556656655555
555555555555555556555655565555
555555555555555555556655655555
5555555555555555555656566556555
5555555555555555555555555565555
55555555555555555555566656555555
55555555555555555555655566556555
555555555555555555555556555655555
555555555555555555555556656655555""".splitlines()


def phi(a, b):
    a, b = min(a, 5), min(b, 5)
    if a == b:
        return 0
    return TRIANGLE[a][b] if a > b else -TRIANGLE[b][a]


def correction(a, e):
    if a + e > 65:
        return 7
    return int(CORRECTION[a + e][min(a, e)])


def verify():
    if len(CORRECTION) != 66 or correction(0, 0) != 0:
        raise ValueError("bad table size or empty correction")
    for h, row in enumerate(CORRECTION):
        if len(row) != 1 + h // 2 or any(x not in "01234567" for x in row):
            raise ValueError((h, row))
    for a in range(6):
        for b in range(6):
            f = phi(a, b)
            if abs(f) > 2 or f != -phi(b, a) or b + f < (2 if a == 5 else 0):
                raise ValueError((a, b, f))
    # Large a+e: if s+t<=5 and u,v<=4, then h<=65.
    if 3 * (2 * (4 + 4) + 5) + 2 != 65 or 13 - 4 - 2 - 7 < 0:
        raise ValueError("tail threshold")
    checked = tight = 0
    for h in range(66):
        for a in range(h+1):
            e = h - a
            p = 2*h + correction(a, e)
            for r in (0, 1):
                for c in range(min(a, e)+1):
                    b = h - 2*c
                    if c > b+r:
                        continue
                    k = 2*b + r
                    # Enumerate the two vertical counts, not u or v.
                    for s in range(min(12, k-e)+1):
                        if (k-e-s) % 2:
                            continue
                        u = (k-e-s)//2
                        for t in range(min(12-s, k-a)+1):
                            if (k-a-t) % 2:
                                continue
                            v = (k-a-t)//2
                            q = 2*(u+v) + correction(u, v)
                            slack = h + p - q + phi(u, s) + phi(v, t) - 8*c
                            if slack < 0:
                                raise ValueError((a, e, c, r, u, v, s, t, slack))
                            checked += 1
                            tight += (slack == 0)
    print("h=0..65, s+t<=12, ordered pairs, both parities")
    print("checked", checked, "tight", tight, "negative", 0)


if __name__ == "__main__":
    verify()
