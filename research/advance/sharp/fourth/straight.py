"""Centers with pure R legs for the support at lengths 175 and 176."""
from shortguard import LAST
from neighbor import Ascent, descend, T, P, M, Z, R, G, V, COMMON
from boundary import B
from arms import advance, lower_tip, left_g, paste


class Straight(Ascent):
    def __init__(self, center, margin=4, tie_right=False):
        super().__init__(center, 2*center, margin, tie_right)
        self.special_b = center == 4
        self.left = [T(i) for i in range(16)]+[M*16+Z]
        self.right = [T(i) for i in range(16)]+[P+M*16]
        for i in range(LAST+1):
            assert T(i).endswith(self.left[min(i, 16)])
            assert T(i).startswith(self.right[min(i, 16)])
            assert T(i).startswith(COMMON)
        self.older = {6: [], 7: []}

    def finish(self, s):
        # The predecessor has stopped. A pure R leg cannot extend
        # indefinitely or end at any of these right-hand words.
        ends = [B(0), B(1)] if self.special_b else self.right
        d = 0
        while s is not None:
            assert d < 10
            self.depths[d] += 1
            assert all(paste(s, 1, w) is None for w in ends)
            s = advance(s, 1, R, self.margin)
            d += 1

    def left_stop(self, i, s):
        x, y, h, _ = s
        minimum = 6 if self.special_b else h-5
        for j, word in enumerate(self.left):
            g = left_g(s)
            ordinary = 2*j+g >= minimum
            special = self.center == 10 and (j, g) in [(6, 1), (7, 0)]
            if not ordinary and not special:
                continue
            v = paste(s, -1, word)
            if v is None:
                continue
            dx, dy, tab = v
            new = x, y, h, frozenset(tab.items())
            if ordinary:
                self.finish(new)
            if special:
                # At the right tip we have either R and the certain V,
                # or a full ordinary turn beginning with COMMON.
                for w in (R+V, COMMON):
                    z = paste(new, 1, w)
                    if z is not None:
                        self.older[j].append((i, dx, dy, 1, frozenset(z[2].items())))

    def right_stop(self, i, s):
        x, y = s[:2]
        if self.special_b:
            for k in (0, 1):
                z = paste(s, 1, B(k))
                if z is not None:
                    self.right_stops[k] += 1
                    self.forward.append((i, x+z[0], y+z[1], 1, frozenset(z[2].items())))
        else:
            for k, w in enumerate(self.right):
                if paste(s, 1, w) is not None:
                    assert k <= self.center-4
                    self.right_stops[k] += 1

    def build(self):
        for i, s in enumerate(self.nodes):
            side = lower_tip(s, self.tie_right)
            if side < 0:
                self.left_stop(i, s)
            else:
                self.right_stop(i, s)
            for w in ((R, G) if side < 0 else (R,)):
                new = advance(s, side, w, self.margin)
                if new is None:
                    continue
                if new not in self.ids:
                    self.ids[new] = len(self.nodes)
                    self.nodes.append(new)
                    self.pred.append([])
                self.pred[self.ids[new]].append((i, side, w))
        self.low = [min(0, s[1])-self.margin for s in self.nodes]


def check(center, margin=4, tie_right=False):
    graph = Straight(center, margin, tie_right)
    graph.build()
    print('Center, states, left-stop depths, right stops',
          center, len(graph.nodes), dict(sorted(graph.depths.items())),
          dict(sorted(graph.right_stops.items())))
    if center == 10:
        for index, older in [(6, T(10)[79:]), (7, Z)]:
            graph.backward = graph.older[index]
            print('Predecessor index, older-word tests', index, len(graph.backward))
            descend(graph, backward=True, terminal_word=older)
    if center == 4:
        common = T(0)[:295]
        assert all(T(k).startswith(common) for k in range(LAST+1))
        descend(graph, terminal_word=common)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    for center in [4, 7, 8, 9, 10]:
        check(center)
    print('PASS')
