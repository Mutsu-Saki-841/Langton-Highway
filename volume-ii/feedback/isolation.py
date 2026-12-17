"""Local integer certificate for eight-legal words. Python 3.10+, standalone."""
from hashlib import sha256

W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
D = ((0, 1), (1, 0), (0, -1), (-1, 0))
LEGAL = {(W+W)[j:j+8] for j in range(104)}


def check(ok, *args):
    if not ok:
        raise AssertionError(args)


def add(z, w):
    return z[0]+w[0], z[1]+w[1]


def near(z):
    return {add(z, d) for d in D}


def words(lo=40, hi=40):
    """No finite margin test and no assumption on unread colors."""
    last = {}

    def dfs(word, z, h):
        if lo <= len(word) <= hi:
            yield word
        if len(word) == hi:
            return
        for b in "01":
            if len(word) >= 7 and word[-7:]+b not in LEGAL:
                continue
            old = last.get(z)
            if old == b:
                continue
            last[z] = b
            g = (h+1-2*int(b)) % 4
            yield from dfs(word+b, add(z, D[g]), g)
            if old is None:
                del last[z]
            else:
                last[z] = old

    yield from dfs("", (0, 0), 0)


def trace(word, h=0):
    """Return the states on the forced set, computed from the first reads."""
    z = (0, 0)
    seen, board, path, heads = set(), set(), [z], [h]
    for b in word:
        if z not in seen and b == "1":
            board.add(z)
        seen.add(z)
        h = (h+1-2*int(b)) % 4
        z = add(z, D[h])
        path.append(z)
        heads.append(h)
    states = [board.copy()]
    for j, b in enumerate(word):
        check((path[j] in board) == (b == "1"), j)
        board.symmetric_difference_update([path[j]])
    states.append(board)
    return path, heads, seen, states


def upper(known, before, after):
    """Both parities. All four neighbors outside 'known' keep their colors."""
    changed = before ^ after
    sites = changed | {add(z, d) for z in changed for d in D}
    u = [0, 0]
    for z in sites:
        par = sum(z) % 2
        nb = near(z)
        was_free = not (nb & before)
        now_free = not (nb & after)
        if z not in known:
            u[par] += int(now_free and not was_free)
        elif z in after and now_free:
            u[par] += int(z not in before or not was_free)
        elif z in before and was_free and nb <= known:
            u[par] -= 1
    return u


def cases(word, left, right):
    """Enclose two signed charges on [left,right), rotating four ways."""
    path, heads, known, states = trace(word)
    before = states[0]
    for z in path[:left]:
        before.symmetric_difference_update((z,))
    after = before.copy()
    for z in path[left:right]:
        after.symmetric_difference_update((z,))
    u = upper(known, before, after)
    x = path[right][0]-path[left][0]
    y = path[right][1]-path[left][1]
    for q, dx in enumerate((x, y, -x, -y)):
        bank = sum(1-2*int(word[j]) for j in range(left, right) if j % 2 == q % 2)
        retreat = 17*dx + 2*u[q % 2] - 4*(right-left)
        growth = 5*(3*u[q % 2]+bank) - 4*(right-left)
        yield (heads[left]+q) % 4, (heads[right]+q) % 4, (retreat, growth)


def maximum(a, b):
    return (max(a[0], b[0]), max(a[1], b[1]))


def data():
    """Overlapping words for the interior, both ends, and short segments."""
    edges, initial, terminal = [], {}, {}
    short = (0, 0)
    for word in words():
        for a, b, weights in cases(word, 10, 30):
            edges.append(((word[:20], a), (word[20:], b), weights))
    count = 0
    for word in words(1, 30):
        k = len(word)
        count += 1
        if k < 20:
            for _, _, weights in cases(word, 0, k):
                short = maximum(short, weights)
            continue
        for _, h, weights in cases(word, 0, k-10):
            u = word[-20:], h
            initial[u] = maximum(initial.get(u, weights), weights)
        if k < 30:
            for h, _, weights in cases(word, 10, k):
                u = word[:20], h
                terminal[u] = maximum(terminal.get(u, weights), weights)
    nodes = {z for a, b, _ in edges for z in (a, b)}
    check(nodes == set(initial) == set(terminal))
    check((len(LEGAL), len(edges), len(nodes)) == (73, 51856, 2372))
    check(count == 19631 and short == (71, 137))
    print("length-8 factors, length-40 physical words:", len(LEGAL), len(edges)//4)
    print("vertices, edges, length 1..30 words:", len(nodes), len(edges), count)
    print("short segments (<20) maxima:", short)
    return edges, initial, terminal


def certificate(edges, initial, terminal, sign):
    pot = {u: v[sign] for u, v in initial.items()}
    for rounds in range(1, 101):
        nxt = pot.copy()
        for a, b, weights in edges:
            nxt[b] = max(nxt[b], pot[a]+weights[sign])
        if nxt == pot:
            break
        pot = nxt
    else:
        raise ArithmeticError("no certificate found")
    check(all(pot[a] >= cost[sign] for a, cost in initial.items()))
    check(all(pot[b] >= pot[a]+cost[sign] for a, b, cost in edges))
    best = max(pot[a]+cost[sign] for a, cost in terminal.items())
    values = min(pot.values()), max(pot.values()), best
    check(values == ((-119, 71, 67), (-45, 115, 124))[sign])
    print(("retreat", "growth")[sign], "rounds incl. final test:", rounds)
    print("integer potential min/max, maximum for length >=20:", values)
    text = "".join(f"{w} {h} {pot[w,h]}\n" for w, h in sorted(pot))
    print("ASCII potential SHA-256:", sha256(text.encode("ascii")).hexdigest())


def wake():
    def level(z):
        return z[1]-z[0]

    p, h, v, _ = trace(W)
    check((p[-1], h[-1], min(map(level, v)), max(map(level, v))) ==
          ((-2, 2), 0, 0, 10))
    _, _, _, states = trace(12*W)
    final = states[-1]
    band = sorted(z for z in final if 24 <= level(z) <= 27)
    check(len(band) == 12 and all(near(z) & final for z in band))
    print("W, black cells in mature slice:", band)
    u = "10000100"
    check(all((u+u)[i:i+8] in LEGAL for i in range(8)))
    p, h, _, states = trace(u, 2)
    check((p[-1], h[-1], states[0]) == ((2, 0), 2, {(0, 0)}))
    check(states[-1] == {(0, -1), (1, -1), (0, 0), (1, 1), (2, 1)})
    print("sharpness example: word, displacement, start/end headings:",
          u, p[-1], h[0], h[-1])

if __name__ == "__main__":
    graph = data()
    for index in (0, 1):
        certificate(*graph, index)
    wake()
