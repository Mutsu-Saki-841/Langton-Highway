"""Two additional interior-turn tests for 44 X - 15 K at length 178.

We grow both arms from the center.  From the right stop we test the
following leg, using last colors.  In one case we continue *backwards*
from a left stop, using first colors.  See FOURTH.md.
"""
from __future__ import annotations

from collections import Counter, deque
from functools import lru_cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'audit3'))
from arms import R, G, T, piece, initial, paste, advance, lower_tip, left_g
from direct import concrete


class Ascent:
    def __init__(self, center, target, margin=4, tie_right=False):
        self.center = center
        self.target = target
        self.margin = margin
        self.tie_right = tie_right
        root = initial(center, margin)
        self.nodes = [root]
        self.ids = {root: 0}
        self.pred = [[]]
        self.forward = []
        self.backward = []
        self.depths = Counter()
        self.right_stops = Counter()
        self.left_stops = Counter()

    def after_left(self, node, state, needs_predecessor, depth):
        x, y, score, board = state
        self.depths[needs_predecessor, depth] += 1
        assert depth < 10  # a failure, never a truncation
        if score == self.target:
            if needs_predecessor:
                # The left turn was a full T_0. Its older neighbor must
                # contain the suffix T_0[79:] followed by only R's.
                a, b, h, _ = piece(T(0), -1)
                assert (a, b, h) == (18, 2, 2)
                self.backward.append((node, a, b, 1, board))
                self.left_stops[depth] += 1
                return
            assert all(paste(state, 1, T(k)) is None for k in range(7))
        for w in (R, G):
            t = score+int(w == G)
            if t > self.target:
                continue
            q = paste(state, 1, w)
            if q is not None:
                dx, dy, tab = q
                # No further clipping after the first stop.
                new = x+dx, y+dy, t, frozenset(tab.items())
                self.after_left(node, new, needs_predecessor, depth+1)

    def build(self):
        for i, s in enumerate(self.nodes):
            x, y, score, _ = s
            side = lower_tip(s, self.tie_right)
            if side < 0:
                for j in range(7):
                    p = left_g(s)+2*j
                    if p < 6:
                        continue
                    exceptional = self.center == 0 and p == 6
                    if exceptional and j > 0:
                        continue  # the predecessor already pays for this case
                    q = paste(s, -1, T(j))
                    if q is not None:
                        z = x, y, score, frozenset(q[2].items())
                        self.after_left(i, z, exceptional, 0)
            elif score == self.target:
                for k in range(7):
                    q = paste(s, 1, T(k))
                    if q is None:
                        continue
                    dx, dy, tab = q
                    assert k <= 2 and (dx, dy) == (-18-4*k, -2)
                    self.forward.append((i, x+dx, y+dy, 7-2*k, frozenset(tab.items())))
                    self.right_stops[k] += 1
            for w in (R, G):
                if side > 0 and score+int(w == G) > self.target:
                    continue
                new = advance(s, side, w, self.margin)
                if new is None:
                    continue
                if new not in self.ids:
                    self.ids[new] = len(self.nodes)
                    self.nodes.append(new)
                    self.pred.append([])
                self.pred[self.ids[new]].append((i, side, w))
        self.low = [min(0, s[1])-self.margin for s in self.nodes]
        print('Center, score, margin, tie-right, states',
              self.center, self.target, self.margin, self.tie_right, len(self.nodes))
        print('Left stop depths (older neighbor required, depth)',
              dict(sorted(self.depths.items())))
        print('Right attachments by index', dict(sorted(self.right_stops.items())))
        print('Older-neighbor tests by depth', dict(sorted(self.left_stops.items())))

    def incoming(self, j):
        # Return the old left tip offset and dropped colors, both expressed
        # in the present left frame. Include every incoming possibility.
        if j == 0:
            yield (-1, 0, 0, tuple((x, y, a, b)
                   for x, y, a, b in piece(T(self.center), 0)[3] if y < self.low[0]))
        for i, side, w in self.pred[j]:
            dx, dy, board = paste(self.nodes[i], side, w)
            if side > 0:
                dx = dy = 0
            assert dy+self.low[j] >= self.low[i]
            patch = []
            top = {}
            for (x, y), (before, after) in board.items():
                a, b = x-dx, y-dy
                if b < self.low[j]:
                    assert y >= self.low[i]
                    patch.append((a, b, before, after))
                else:
                    top[a, b] = before, after
            assert frozenset(top.items()) == self.nodes[j][3]
            yield i, -dx, -dy, tuple(patch)


def shifts(backward, terminal_word=''):
    if backward:
        # The older left end faces south. Undo R repeatedly, then undo
        # the final suffix. Swap in/out colors and rotate by 180 degrees.
        for w in (R, terminal_word or T(0)[79:]):
            dx, dy, _, cells = piece(w, -1)
            yield (-dx, -dy, int(w != R),
                   tuple((-x, -y, b, a) for x, y, a, b in cells))
    else:
        for w in (R, terminal_word or G):
            dx, dy, h, cells = piece(w, 0)
            assert h == 0 or w == terminal_word
            yield dx, dy, int(w != R), cells


def rays(moves, demand):
    # At most demand-1 of the non-R blocks can precede a future read.
    # Repeating R gives offset (2m,-2m) on either side.
    assert moves[0][:3] == (2, -2, 0) and moves[1][2] == 1
    dx, dy = moves[1][:2]
    limits = {}
    for n in range(demand):
        for _, _, _, cells in moves:
            for i, j, _, _ in cells:
                x, y = i+dx*n, j+dy*n
                key = x+y, x % 2
                limits[key] = min(x, limits.get(key, x))
    return limits


def descend(graph, backward=False, final_suffix='', terminal_word=''):
    starts = graph.backward if backward else graph.forward
    if terminal_word:
        # A single non-R move ends the test, so it need not preserve
        # the heading. It can be a required prefix or a required suffix.
        assert terminal_word != R and not final_suffix
        assert all(d == 1 for _, _, _, d, _ in starts)
    moves = tuple(shifts(backward, terminal_word))
    need = min(y for _, _, _, patch in moves for x, y, a, b in patch)
    last = moves
    if final_suffix:
        # On the last required G, a guaranteed prefix of the future may
        # also be checked. Its endpoint is never used. The displacement
        # stored here is still the ordinary displacement for earlier Gs.
        assert not backward
        last = (moves[0], (*moves[1][:3], piece(G+final_suffix, 0)[3]))
    last_need = min(y for _, _, _, patch in last for x, y, a, b in patch)
    index = 0 if backward else 1
    limits = {d: rays(last, d) for d in range(1, 8)}
    queue = deque()
    seen = set()
    stats = Counter()

    @lru_cache(512)
    def restore(i):
        return tuple(graph.incoming(i))

    def enqueue(i, lx, ly, d, table):
        # Head at (0,0). Left frame origin at (lx,ly). The bottom marker
        # has no history left, so its frame origin carries no information.
        if i < 0:
            lx = ly = 0
        thresholds = limits[d]
        cells = tuple(sorted((x, y, bit) for (x, y), bit in table.items()
                             if (lo := thresholds.get((x+y, x % 2))) is not None and x >= lo))
        # The byte constructor rejects overflows. Fixed-width pairs keep
        # this an injection, with the last bit giving the color.
        key = i, lx, ly, d, bytes(v for x, y, b in cells
                                  for v in (x+128, 2*(y+64)+b))
        if key not in seen:
            seen.add(key)
            queue.append((i, lx, ly, d, cells))

    for i, x, y, d, board in starts:
        enqueue(i, -x, -y, d, {(a-x, b-y): pair[index] for (a, b), pair in board})
    while queue:
        i, lx, ly, d, cells = queue.popleft()
        stats[d] += 1
        if i >= 0 and (last_need if d == 1 else need) < ly+graph.low[i]:
            for j, dx, dy, patch in restore(i):
                tab = {(x, y): bit for x, y, bit in cells}
                for x, y, a, b in patch:
                    p = x+lx, y+ly
                    assert p not in tab
                    tab[p] = (a, b)[index]
                enqueue(j, lx+dx, ly+dy, d, tab)
        else:
            for dx, dy, cost, patch in (last if d == 1 else moves):
                tab = {(x, y): bit for x, y, bit in cells}
                for x, y, a, b in patch:
                    if tab.get((x, y), a) != a:
                        break
                    tab[x, y] = b
                else:
                    assert d > cost, ('unexcluded branch', backward, i, lx, ly)
                    enqueue(i, lx-dx, ly-dy, d-cost,
                            {(x-dx, y-dy): bit for (x, y), bit in tab.items()})
    print('Backward' if backward else 'Forward', 'states, by remaining demand',
          len(seen), dict(sorted(stats.items())))
    return len(seen)


def check(center, target, margin=4, tie_right=False):
    graph = Ascent(center, target, margin, tie_right)
    graph.build()
    nf = descend(graph)
    nb = descend(graph, True)
    if (margin, tie_right) == (4, False):
        assert (len(graph.nodes), len(graph.forward), len(graph.backward), nf, nb) == {
            (1, 7): (1809, 24, 0, 379, 0),
            (0, 12): (5468, 420, 42, 42517, 4658)
        }[center, target]


def witness():
    w = T(0)+R*25+T(0)+G*6+R*48+T(0)+G*13
    result = concrete(w)
    print('Witness mass, K, N175..178', *result)
    assert result == (340, 144, 4016, 4038, 4060, 4082)
    for k, n in [(56, 1588), (144, 4082)]:
        assert 44*(n-28*k)-15*k == 40


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    witness()
    check(1, 7)
    check(0, 12)
    print('PASS')
