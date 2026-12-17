"""Finite check for FLOW-WORDS.md. Python 3.9+, standard library only."""

from cross_flow import phi, correction

PX = {"": 0, "W": 0, "E": 4, "WW": 5, "WE": 1, "EW": 1, "EE": 12,
      "EWE": 5, "WEE": 5, "WWE": 1, "WEW": 1, "EWW": 13,
      "WEWE": 3, "WEEW": 3, "EWEW": 2, "EWEWE": 6, "WEWEW": 14}
PY = {"": 0, "E": 4, "W": 3, "WE": 5, "EW": 6, "WW": 4, "EE": 7,
      "WWW": 2, "EEE": 13, "EWE": 12, "WEE": 0, "EEW": 12,
      "WWE": 3, "WEW": 3, "EWW": 15}


def core(A):
    """One synchronous deletion round for either counts or edge histories."""
    sides = [set(col) for col in zip(*A)]
    return {z for z in A if all(z[j] in sides[j ^ 1] for j in range(4))}


def zero_counts():
    data = set()
    for a in range(12):
        for e in range(12):
            h = a + e
            for c in range(min(a, e)+1):
                for r in range(2):
                    if 3*c > h+r:
                        continue
                    k = 2*(h-2*c) + r
                    for u in range(12):
                        s = k-e-2*u
                        if not 0 <= s <= 11:
                            continue
                        for v in range(12):
                            t = k-a-2*v
                            if not 0 <= t <= 11:
                                continue
                            w = h+2*h+correction(a, e)-2*(u+v)-correction(u, v)
                            if w + phi(u, s) + phi(v, t) == 8*c:
                                data.add(((a, e), (u, v), (u, s), (t, v), k))
    return data


def visit_words(item):
    (a0, e0), (u0, v0), (_, s0), (t0, _), k = item
    result = set()

    def walk(j, a, e, u, v, s, t, low, high, left, right, down, up):
        if min(a, e, u, v, s, t) < 0:
            return
        if j == k:
            if not (low or high or a or e or u or v or s or t):
                result.add((left, right, down, up))
            return
        # A = incoming W, B = incoming E, T = incoming D.
        for incoming in "ABT":
            A, B, T = (incoming == x for x in "ABT")
            if B and high:
                continue
            next_high = high if A else B
            upper = ("E" if high else "W") if T else ""
            east = A ^ bool(j % 2)
            new_left = left + ("W" if A else "") + ("E" if east else "")
            for outgoing in ("E" if east else "WD"):
                W, D = outgoing == "W", outgoing == "D"
                if W and (B or low):
                    continue
                next_low = low if east else W
                lower = ("W" if low else "E") if D else ""
                new_right = right + ("E" if B else "") + ("W" if W else "")
                walk(j+1, a-A, e-east, u-W, v-B, s-(D and not low),
                     t-(T and not high), next_low, next_high,
                     new_left, new_right, down+lower, up+upper)

    walk(0, a0, e0, u0, v0, s0, t0, False, False, "", "", "", "")
    return result


def verify():
    A = zero_counts()
    summary = [len(A)]
    for _ in range(3):
        A = core(A)
        summary.append(len(A))
    print("zero counts and three rounds", summary, "max k", max(x[-1] for x in A))
    words = set()
    for item in A:
        words.update(visit_words(item))
    summary = [len(words)]
    for _ in range(6):
        words = core(words)
        summary.append(len(words))
    print("distinct word tuples and six rounds", summary)
    if PX[""] or PY[""] or not all(0 <= x <= 14 for x in PX.values()) or not all(
            0 <= x <= 15 for x in PY.values()):
        raise ValueError("bad price bounds")
    scores = []
    for z in words:
        left, right, down, up = z
        score = PX[left]-PX[right]+PY[down]-PY[up]
        if score < int(any(z)):
            raise ValueError((z, score))
        if any(z):
            scores.append(score)
    print("nonempty", len(scores), "min score", min(scores), "max score", max(scores))
    R = 2+3+6
    balls = 1+2*R*(R+1)
    surface = (2*R+1)*(14+15)
    print("radius", R, "volume", balls, "one-sided boundary price", surface)
    print("4X <=", balls+surface, "times the original slack")


if __name__ == "__main__":
    verify()
