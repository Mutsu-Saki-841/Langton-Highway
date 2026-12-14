"""Third and later positive turns for the length-177 supporting line.

The local guard of THIRD.md is used. The predecessor and successor here
are both ordinary turns. At the last demanded G on a third arm we also
test the next 180 guaranteed letters. This extra condition matters.
"""
from critical import Ascent, descend
from arms import R, G, T, piece, paste, advance, lower_tip, left_g
from direct import M, P, Z

V = (R*2)[:180]
COMMON = P+M*2


class Neighbors(Ascent):
    def left_end(self, node, s, index, depth):
        assert depth <= 4
        x, y, score, _ = s
        p = left_g(s)+2*index
        assert p >= 6
        self.depths[depth] += 1
        if score >= 7:
            if p == 6:
                # An older T_0[79:] and a string of R's are compulsory.
                # At 12 the next letter block must be R or T. Below 12
                # even the shorter standard prefix is enough.
                dx, dy, _, _ = piece(T(index), -1)
                for w in ((V,) if score < 12 else (R+V, COMMON)):
                    z = paste(s, 1, w)
                    if z is not None:
                        self.backward.append((node, dx, dy, 1, frozenset(z[2].items())))
                return
            # In the original range the guard forces k <= 2.
            # An extended check may instead test every index.
            assert all(paste(s, 1, w) is None for w in self.left_choices)
        for w in (R, G):
            new_score = score+int(w == G)
            if new_score > 12:
                continue
            z = paste(s, 1, w)
            if z is not None:
                new = x+z[0], y+z[1], new_score, frozenset(z[2].items())
                self.left_end(node, new, index, depth+1)

    def build(self, last=25, use_guard=True):
        assert 3 <= last <= 27 or (last >= 3 and not use_guard)
        if use_guard:
            right = [T(k) for k in range(last+1)]
            self.left_choices = right[:3]
        else:
            right = [T(k) for k in range(10)]+[P+M*10]
            assert all(T(k).startswith(right[min(k, 10)]) for k in range(last+1))
            self.left_choices = right
        left = [T(j) for j in range(8)]+[M*8+Z]
        for j in range(last+1):
            assert T(j).endswith(left[min(j, 8)])
            assert T(j).startswith(COMMON)
        for i, s in enumerate(self.nodes):
            x, y, h, _ = s
            side = lower_tip(s, self.tie_right)
            if side < 0:
                for j, w in enumerate(left):
                    if left_g(s)+2*j < 6:
                        continue
                    v = paste(s, -1, w)
                    if v is not None:
                        self.left_end(i, (x, y, h, frozenset(v[2].items())), j, 0)
            elif h >= 7:
                # For h <= 10 guard already forces the next index <= 1.
                if h >= 11 or not use_guard:
                    assert all(paste(s, 1, w) is None for w in right[3:])
                for k in range(3):
                    v = paste(s, 1, T(k))
                    if v is not None:
                        self.forward.append((i, x+v[0], y+v[1], 7-2*k,
                                             frozenset(v[2].items())))
            for w in (R, G):
                if side > 0 and h+int(w == G) > 12:
                    continue
                t = advance(s, side, w, self.margin)
                if t is None:
                    continue
                if t not in self.ids:
                    self.ids[t] = len(self.nodes)
                    self.nodes.append(t)
                    self.pred.append([])
                self.pred[self.ids[t]].append((i, side, w))
        self.low = [min(0, s[1])-self.margin for s in self.nodes]


def check(j, margin=4, tie_right=False):
    graph = Neighbors(j, 12, margin, tie_right)
    graph.build()
    print('Center, states, right and older-neighbor tests, left depth counts',
          j, len(graph.nodes), len(graph.forward), len(graph.backward),
          dict(sorted(graph.depths.items())), flush=True)
    desc1 = descend(graph, backward=True)
    desc2 = descend(graph, final_suffix=V)
    return len(graph.nodes), len(graph.forward), len(graph.backward), desc1, desc2


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    rows = [check(j) for j in range(7)]
    print('Totals', *map(sum, zip(*rows)))
    print('PASS')
