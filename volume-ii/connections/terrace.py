"""Top aperture checks for terrace.md.  No time or visit cut-off."""


def test(radius, depth, parity, erased, eight=False):
    left, right = (-radius, radius) if not eight else (-3, 1)
    width = right - left + 1
    if eight:
        from axis3 import W
    cells = {(x, y): 1 << (x - left - width * y)
             for y in range(1 - depth, 1)
             for x in range(left, right + 1)}
    row = (1 << width) - 1
    cleared = sum(cells[x, 0] for x in range(left, right + 1)
                  if erased == "all" or (erased == "V" and x % 2 == parity))
    if erased == "two":
        cleared = (1 << (2 * width)) - 1

    def allowed(x, y):
        return y <= 0 and (x, y) != (0, -depth)

    entries = []
    for x, y in cells:
        directions = (((0, 1), (0, -1)) if (x + y) % 2 == parity
                      else ((1, 0), (-1, 0)))
        for dx, dy in directions:
            if (x - dx, y - dy) not in cells and allowed(x - dx, y - dy):
                entries.append((x, y, dx, dy))

    todo = [(0, 0)]
    seen = set(todo)
    moves = 0
    for state, touched in todo:
        assert not (touched == row and not state & cleared)
        for x, y, dx, dy in entries:
            board, support = state, touched
            local = set()
            word = ""
            while (x, y) in cells:
                pose = (board, x, y, dx, dy)
                assert pose not in local
                local.add(pose)
                bit = cells[x, y]
                if eight:
                    word = (word + str(int(bool(board & bit))))[-8:]
                    if word not in W:
                        break
                if board & bit:
                    dx, dy = -dy, dx
                else:
                    dx, dy = dy, -dx
                board ^= bit
                support |= bit & row
                x, y = x + dx, y + dy
            if (x, y) not in cells and allowed(x, y):
                moves += 1
                if (board, support) not in seen:
                    seen.add((board, support))
                    todo.append((board, support))
    print("window", width, depth, "axis", parity, "erased", erased,
          "entries", len(entries), "states", len(todo), "moves", moves)
    return len(todo)


if __name__ == "__main__":
    assert test(1, 2, 0, "none") == 6
    assert test(1, 2, 1, "V") == 10
    assert test(2, 3, 1, "all") == 304
    assert test(2, 4, 0, "two", eight=True) == 1500
