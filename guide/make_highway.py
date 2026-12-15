"""Plot the walk from a white board, with a magnified 104-step segment.

python -B guide/make_highway.py checks the diagram. Add --write to redraw it.
Only the pictured finite walk is tested here. For the permanent tail see
guide/check_examples.py and the blank-board proof in research/formal/.
"""
import argparse
from pathlib import Path

OUT = Path(__file__).with_name("highway.svg")
ENTRY, PERIOD, REPEATS = 9977, 104, 62
GOLD, PAPER, TEAL, NAVY = "#e9be67", "#f7f1df", "#77c9c2", "#0b2230"


def trace():
    steps = ((0, 1), (1, 0), (0, -1), (-1, 0))
    black = set()
    x = y = d = 0
    poses, reads = [(x, y, d)], []
    for _ in range(ENTRY + REPEATS * PERIOD):
        b = int((x, y) in black)
        reads.append(b)
        d = (d + 1 - 2*b) % 4
        black.symmetric_difference_update({(x, y)})
        dx, dy = steps[d]
        x, y = x + dx, y + dy
        poses.append((x, y, d))
    if poses[ENTRY] != (-15, 10, 3) or reads[ENTRY-1] == reads[ENTRY-1+PERIOD]:
        raise ValueError("Check the junction with the blank-board highway")
    for t in range(ENTRY, len(poses) - PERIOD):
        x, y, d = poses[t]
        if poses[t+PERIOD] != (x-2, y-2, d):
            raise ValueError(f"Wrong displacement at t={t}")
    w = reads[ENTRY:ENTRY+PERIOD]
    if reads[ENTRY:] != w * REPEATS or w.count(1) != 46:
        raise ValueError("Unexpected 104-bit word")
    return poses, w


def draw(poses, word):
    # A rotation and a uniform scale. South-west is to the right.
    def screen(p):
        x, y, _ = p
        return 175 - 4*(x+y), 218 + 4*(y-x)

    def route(points, color, width):
        # Coincident traversals need just one stroke.
        edges = set()
        for a, b in zip(points, points[1:]):
            edges.add(tuple(sorted((a, b))))
        d = "".join(f"M{x} {y}l{u-x} {v-y}" for (x, y), (u, v) in sorted(edges))
        return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>'

    def dot(pt, color, r=6):
        x, y = pt
        return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="{NAVY}" stroke-width="3"/>'

    def text(x, y, s, size, ink):
        return f'<text x="{x}" y="{y}" font-size="{size}" fill="{ink}" text-anchor="middle">{s}</text>'

    path = [screen(p) for p in poses]
    ox, oy = path[ENTRY]
    cycle = [(970+(x-ox)*4, 161+(y-oy)*4) for x, y in path[ENTRY:ENTRY+PERIOD+1]]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1260" height="366" '
        'viewBox="0 0 1260 366" role="img" aria-labelledby="title desc">',
        '<title id="title">Langton’s ant on the initially white grid</title>',
        '<desc id="desc">The first 9977 steps are ivory. The next 62 cycles are gold. '
        'One 104-step path appears at four times the scale above the strip. '
        'Each dark tick in the middle represents a black reading.</desc>',
        f'<rect width="1260" height="366" rx="13" fill="{NAVY}"/>',
        '<defs><pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse" x="10" y="1">'
        '<path d="M0 0L32 32M0 32L32 0" fill="none" stroke="#244352" stroke-width="1.1"/>'
        '</pattern></defs>',
        '<path d="M345 48H861M345 246H861" stroke="#325363" stroke-width="1"/>',
        '<rect x="932" y="25" width="246" height="220" fill="url(#grid)"/>',
        route(path[:ENTRY+1], PAPER, 1.48),
        route(path[ENTRY:], GOLD, 1.9),
        dot(path[0], TEAL, 7), dot(path[ENTRY], GOLD, 8), dot(path[-1], GOLD, 6),
        '<path d="M932 245L1019 284M1178 245L1075 284" fill="none" '
        'stroke="#728382" stroke-dasharray="4 5" stroke-width="1.5"/>',
        route(cycle, GOLD, 3.3),
        dot(cycle[0], PAPER, 7), dot(cycle[-1], GOLD, 7),
        '<g font-family="Georgia,Times New Roman,serif">',
        text(603, 117, "P(t + 104) = P(t) + (−2, −2)", 41, PAPER),
        text(603, 167, "t ≥ 9,977", 30, GOLD),
        '</g>',
    ]
    for k, b in enumerate(word):
        svg.append(f'<rect x="{345+5*k}" y="199" width="3.3" height="20" rx="0.65" '
                   f'fill="{"#396071" if b else TEAL}"/>')
    return ("\n".join(svg + ["</svg>", ""])).encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate guide/highway.svg")
    args = parser.parse_args()
    data = draw(*trace())
    if args.write:
        OUT.write_bytes(data)
    if not OUT.is_file() or OUT.read_bytes() != data:
        raise SystemExit("Diagram differs. Run python -B guide/make_highway.py --write.")
    print(f"PASS {ENTRY} initial steps, {REPEATS} matching cycles and {PERIOD} colour readings.")
