"""Expanded endpoints and the low-score test for lengths 175 and 176."""
from gc import collect
from neighbor import Neighbors, descend, V, M, P, Z
from boundary import test, GT, C, B, T, G


LAST = 54


def endpoints():
    # Larger indices have fixed end pieces, adequate for these exclusions.
    turns = [(int(i > 0), T(i)[79:]) for i in range(10)]+[(1, M*10+Z)]
    following = [('T', T(i)) for i in range(10)]+[('T', P+M*10)]
    for i in range(LAST+1):
        assert T(i)[79:].endswith(turns[min(i, 10)][1])
        assert T(i).startswith(following[min(i, 10)][1])
    exits = [('B', B(i)+V) for i in range(25)]
    exits += [('C', C(i)+V) for i in range(15)]
    exits += [('GT', GT(i)+V) for i in range(18)]
    hits, loops = test(turns, following+exits, 8, False, include_infinite=True)
    assert all(y+(tag == 'GT') >= 6+p for p, tag, y in hits)
    assert all(y >= 6+p for p, y in loops)
    collect()
    entries = [('B', B(i)) for i in range(14)]
    entries += [('C', C(i)) for i in range(4)]
    entries += [('GT' if i else 'GT0', T(i)[104:]) for i in range(9)]
    hits, loops = test(entries, following, 4, True)
    minimum = dict(B=7, C=5, GT=7, GT0=6)
    assert all(y >= minimum[tag] for tag, _, y in hits)
    assert all(y >= minimum[tag] for tag, y in loops)
    collect()


def low():
    # An initial GT_0 with no intervening G offers a slightly shorter
    # older suffix. At an outgoing GT_i, count its initial G virtually.
    older = T(0)[81:]
    appended = V[:149]
    assert GT(0).endswith(older)
    assert all(GT(i).startswith(G+appended) for i in range(18))
    rows = []
    for j in range(7):
        graph = Neighbors(j, 12)
        graph.build(last=LAST, use_guard=False)
        a = descend(graph, backward=True, terminal_word=older)
        b = descend(graph, final_suffix=appended)
        row = len(graph.nodes), len(graph.forward), len(graph.backward), a, b
        print('Low center, states, right stops, older stops, backward, forward',
              j, *row, flush=True)
        rows.append(row)
        del graph
        collect()
    print('Totals', *map(sum, zip(*rows)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Use Python without -O')
    endpoints()
    low()
    print('PASS')
