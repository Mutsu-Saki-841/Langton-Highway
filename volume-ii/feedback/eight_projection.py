"""Nine-step physical-word graph for the two eight-legal projections."""
from fractions import Fraction as F
from hashlib import sha256

# One phase of the standard highway. Check against the initially white board.
W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
DIR = ((0, 1), (1, 0), (0, -1), (-1, 0))


def require(condition):
    if not condition:
        raise AssertionError("certificate failed")


def board_check():
    x = y = h = 0
    black, reads = set(), []
    for _ in range(11500):
        bit = int((x, y) in black)
        reads.append(str(bit))
        black.symmetric_difference_update(((x, y),))
        h = (h + 1 - 2*bit) % 4
        x += DIR[h][0]
        y += DIR[h][1]
    require(len(W) == 104 and W*8 in "".join(reads))


def words():
    legal = {(W+W)[i:i+8] for i in range(104)}
    require(len(legal) == 73)
    for s in sorted(legal):
        for last in "01":
            word = s + last
            if word[1:] not in legal:
                continue
            x = y = h = 0
            old = {}
            for bit in word:
                if old.get((x, y)) == bit:
                    break
                old[x, y] = bit
                h = (h + 1 - 2*int(bit)) % 4
                x += DIR[h][0]
                y += DIR[h][1]
            else:
                yield word


def check_graph(coef):
    edges = []
    for word in words():
        for h in range(4):
            g = (h + 1 - 2*int(word[0])) % 4
            dx, dy = DIR[g]
            edges.append(((word[:8], h), (word[1:], g),
                          coef[0]*dx + coef[1]*dy - 3))
    potential = {v: 0 for u,w,_ in edges for v in (u,w)}
    for k in range(len(potential)):
        new = dict(potential)
        for u, v, cost in edges:
            new[v] = max(new[v], potential[u] + cost)
        if new == potential:
            break
        potential = new
    require(all(potential[v] >= potential[u] + c for u,v,c in edges))
    bound = max(potential.values())
    require(min(potential.values()) == 0)
    require(bound == (65 if coef[0] == 10 else 45))
    serial = "\n".join(f"{s} {h} {potential[s,h]}" for s,h in sorted(potential))
    print("projection", coef, "nodes", len(potential), "edges", len(edges),
          "updates", k, "bound", bound, "end", bound + 8*9)
    print("sha256", sha256(serial.encode("ascii")).hexdigest())


def prices():
    require(F(151,100)**5 < 8)
    require(F(4,3)**5 > 4)
    gamma = F(22,3)
    charge = gamma * F(13,2) + F(2,3)*F(5,2)
    require(charge < 52)
    reserve = 52 - gamma
    require(reserve > gamma*2 + 4*5)
    require(8 <= 62 - 52)
    print("eta",charge,"period reserve",reserve,"upper",1/(52+gamma))


if __name__ == "__main__":
    board_check()
    check_graph((10,12))
    check_graph((12,0))
    prices()
