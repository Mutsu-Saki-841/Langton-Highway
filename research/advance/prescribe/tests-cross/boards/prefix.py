"""Verify the finite early-window lemma for a budget of at most two cells.

No data files or dependencies.  This checks just the prefix argument, not
the separate list of 3,354 targets or its earliest saturation widths.
"""
W = ("1011000011011000011000011010000101111000010010000111"
     "1010000100001111010000101100111100110000110010110110")
GOOD = {(W + W)[i:i+20] for i in range(104)}
DELTA = (1j, 1, -1j, -1)


def check():
    if len(W) != 104 or len(GOOD) != 104:
        raise ValueError("reference word")
    visited = {}
    leaves = []
    expanded = 0

    def extend(point, heading, black, word):
        nonlocal expanded
        if word[-20:] in GOOD:
            leaves.append(len(word)-20)
            return
        if len(word) >= 69:
            raise ValueError("no legal start in 0..49", word)
        expanded += 1
        old = visited.get(point)
        if old is not None:
            choices = (old,)
        else:
            choices = (0, 1) if black < 2 else (0,)
        for bit in choices:
            visited[point] = 1-bit
            d = (heading + 1 - 2*bit) % 4
            extend(point + DELTA[d], d, black + (bit if old is None else 0),
                   word + str(bit))
        if old is None:
            del visited[point]
        else:
            visited[point] = old

    extend(0j, 0, 0, "")
    if (expanded, len(leaves), max(leaves)) != (2292, 124, 49):
        raise ValueError("unexpected census")
    print("Expanded prefixes", expanded)
    print("Terminal words", len(leaves))
    print("Latest first standard width-20 start", max(leaves))
    print("PASS")


if __name__ == "__main__":
    check()
