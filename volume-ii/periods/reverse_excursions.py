"""Finite test of complete loops in REVERSE-DESCENT.md."""
from collections import Counter


def allowed(length):
    result = {"W"*(length-1)+"D", "E"*(length-1)+"D"}
    if length >= 4:
        result.add("E"*(length-3)+"UDD")
        for k in range(1, length-2):
            result.add("U"+"W"*k+"D"+"W"*(length-3-k)+"D")
    return result


def enumerate_words(cap):
    # Just took D from upper V(1,0); its read may have been black or
    # white. H(1,0) is now white. The first move begins at V(0,0).
    found = set()
    for prior in (0, 1):
        plane = {(1, 0, "V"): prior, (1, 0, "H"): 0}

        def rec(d, i, up, w, ink):
            if d == -1:
                if ink != -4*w.count("U"):
                    raise RuntimeError(("ink", w, ink))
                found.add(w)
                return
            if len(w) == cap:
                return
            for action in "WEDU":
                east = action in "EU"
                if east and up:
                    continue
                v = (d, i, "V")
                h = (d+1, i-1, "H") if east else (d, i, "H")
                b, c = int(up != east), int(action in "UD")
                if plane.get(v, b) != b or plane.get(h, c) != c:
                    continue
                old_v, old_h = plane.get(v), plane.get(h)
                plane[v], plane[h] = 1-b, 1-c
                rec(d+(action == "U")-(action == "D"),
                    i+(action == "W")-(action == "E"),
                    action in "WU", w+action, ink+2-2*b-2*c)
                for pos, color in [(v, old_v), (h, old_h)]:
                    if color is None:
                        del plane[pos]
                    else:
                        plane[pos] = color

        rec(0, 0, False, "", 0)
    return found


if __name__ == "__main__":
    bound = 24
    produced = enumerate_words(bound)
    target = set().union(*(allowed(n) for n in range(1, bound+1)))
    if produced != target:
        raise RuntimeError((sorted(produced-target)[:4], sorted(target-produced)[:4]))
    print("length 1..", bound, "total", len(produced),
          "by number of U", sorted(Counter(w.count("U") for w in produced).items()))
