"""Finite checks for FOUR-AXIS.md. Run with Python 3, without -O."""
from itertools import product
from cycle_remainders import sample
from two_rows import step


def scan(m, prefix, reflect):
    # Reflected cases reverse the x-coordinate and all cell colours.
    # x=0 bottom is V and y=0 top is H.
    board = {}
    for x in range(m+1):
        board[x,-1] = int(0 < x < m or (prefix and x == m))
        board[x,0] = int(x in (0,m))
    if reflect:
        board = {(-x,y):1-b for (x,y),b in board.items()}
    x,y,dx,dy = 0,-1,0,1
    bits = ''
    word = ''
    east = []
    for _ in range(m*(6 if prefix else 2)):
        b = board[x,y]
        bits += str(b)
        board[x,y] ^= 1
        x,y,dx,dy = step(x,y,dx,dy,b)
        if dx:
            word += '+' if dx==1 else '-'
            if not y and dx == 1:
                east.append(x-1)
    assert (x,y,dx,dy) == (-m if reflect else m, -2, 0, -1)
    return bits,word,east


def exclusions():
    word = sample()[1]*2
    codes = {word[i:i+8] for i in range(104)}
    result = {}
    for m, triple, west in product((1,3),(0,1),(0,1)):
        bits, moves, east = scan(m,triple,west)
        if east:
            assert len(set(east)) == 1 or moves == "---+++---"
            result[moves] = bits
    assert result == {"-+-":"100001", "+++":"010010",
                      "+++---+++":"010011110011110010",
                      "---+++---":"101100001100001101"}
    assert result["+++---+++"][:8] not in codes
    for m,triple,west in product(range(5,40,2),(0,1),(0,1)):
        bits = scan(m,triple,west)[0]
        bad = bits[1:9] if west else bits[:8]
        assert bad == ("01100110" if west else "01001100") and bad not in codes
    print("Top-row east steps", result)


def forbidden():
    word = sample()[1]*2
    allowed = {word[i:i+8] for i in range(104)}
    # Begin at x=-1 bottom V, highest row y=0. Pre-colour only the
    # lower row implied by the four-cell inequalities at the cut.
    board = {(x,-1): int(c) ^ int(x % 2 == 0)
             for x,c in zip(range(-3,5),"00001100")}
    initial = dict(board)
    x,y,dx,dy = -1,-1,0,1
    bits = ''
    first = {}
    for j in range(23):
        assert y <= 0
        options = {i for i in range(2) if (bits[-7:]+str(i)) in word}
        if j in (6,7,15,16,17,22):
            assert len(options) == 1
        if j == 10:
            # A white read at this U would violate the adjacent exclusion.
            assert (x,y,dx,dy) == (2,0,0,1)
            options &= {1}
        if j < 6:
            options &= {int('010010'[j])}
        if (x,y) in board:
            options &= {board[x,y]}
        assert len(options) == 1, (j, x, y, bits, options)
        b = options.pop()
        first.setdefault((x,y),j)
        initial.setdefault((x,y),b)
        board[x,y] = 1-b
        bits += str(b)
        x,y,dx,dy = step(x,y,dx,dy,b)
    assert bits == "01001000011110100001011"
    assert all(bits[i:i+8] in allowed for i in range(len(bits)-7))
    assert [first[x,0] for x in (1,2,4)] == [3,10,22]
    assert [initial[x,0]^(x%2) for x in (1,2,4)] == [1,1,1]
    print("Forced prefix", bits, "initial top occupations at 1,2,4 are all 1")


if __name__ == "__main__":
    exclusions()
    forbidden()
