"""The remaining short lengths. Run with Python 3.10 or later."""
from ratio import W, U, B18, example12, multiplier
from verify import check, walk, physical, tail

M = "01000010"
A = "000111101000010"
B = "010000111101000010"
C = "1111000010010000111101000010"
D = "1100111100110000110010110110101100001101000010"
GOOD = {j: {(W * 2)[i:i+j] for i in range(104)} for j in range(1, 15)}


def defects(w, starts, j):
    check(len(w) >= starts + j - 1)
    return sum(w[i:i+j] not in GOOD[j] for i in range(starts))


def finite(prefix, phase):
    z = W[phase:] + W[:phase]
    marks = tail(prefix, phase)
    return marks, tuple(defects(prefix + z, len(prefix), j) for j in range(5, 15))


def infinite(prefix, phase):
    z = U[phase:] + U[:phase]
    reads, (x, y, heading) = walk(prefix)
    cycle, (u, v, h) = walk(z, heading)
    check(h == heading and u*u + v*v == 16)
    span = [a*u + b*v for a, b in cycle]
    check(max(span) - min(span) < 6*16)
    check(max((a-x)*u + (b-y)*v for a, b in reads) < min(span) + 6*16)
    check(physical(prefix + z*7) is not None)
    check(defects(z*2, len(z), 13) == 0)
    return tuple(defects(prefix + z, len(prefix), j) for j in (10, 11, 12))


def examples():
    check(B18 == B)
    for k in range(1, 14):
        for r in range(k, 16):
            for finite_seed in (False, True):
                v = multiplier(k, r, finite_seed)
                if r <= 4:
                    check(v == 0)
                elif k == r:
                    check(v == 1)
                elif (k, r) == (10, 11):
                    check(v == 2)
                elif finite_seed and r == 12 and k in (10, 11):
                    check(v * 5 == (16 if k == 10 else 9))
                else:
                    check(v is None)
    check(all(len(GOOD[j]) == 2**j for j in range(1, 5)))
    for k, bit, phase in ((4, "0", 24), (5, "0", 83), (6, "0", 93),
                          (7, "0", 99), (8, "0", 25), (12, "1", 0)):
        marks, values = finite(bit, phase)
        check(values == tuple(int(j > k) for j in range(5, 15)))
        print("first bad length", k+1, "prefix", bit, "phase", phase, "mass", marks)
    check(finite("1", 21)[1][4:8] == (1, 1, 1, 1))
    a, h = walk(B)
    z = W[17:] + W[:17]
    b, t = walk(z)
    check(h == (1, 3, 0) and all(0 <= y <= 2 for x, y in a))
    check(t == (2, 2, 0) and min(y for x, y in b) == -1)
    check(finite(B, 17)[1][4:8] == (1, 2, 3, 4))
    check(tuple(defects(B*2, len(B), j) for j in range(9, 13)) == (0, 1, 2, 3))
    print("B^n W_17^omega, counts 9..12 at n=3", finite(B*3, 17)[1][4:8])
    check(all(w + b in GOOD[11] for w in GOOD[10] for b in "01"
              if (w + b)[-10:] in GOOD[10] and physical(w + b) is not None))
    for w, p, goal in (("10", 7, (1, 2, 2)), ("01101000010000111101", 26, (0, 0, 1))):
        vals = infinite(w, p)
        check(vals == goal)
        print("U tail", w, p, "counts 10..12", vals)
    for word, goal in (("ACD", (1, 3, 5, 9)), ("ACDBCCCCCDB", (1, 5, 9, 16))):
        prefix = "011" + M + "".join({"A": A, "B": B, "C": C, "D": D}[t] for t in word) + B[:-1]
        check((prefix, 16) == example12(10 if goal[-1] == 16 else 11))
        marks, values = finite(prefix, 16)
        check(values[4:8] == goal)
        print(word, "prefix length", len(prefix), "mass", marks, "counts 9..12", goal)


if __name__ == "__main__":
    examples()
