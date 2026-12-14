"""Original vector figures for the three English window-nine manuscripts.

Run python -B advance/paper/figures-nine.py from the project root.
ReportLab is needed for drawing only. The shipped figures are in PDF.
All physical paths use the literal words in advance/profiles/nine.
"""
from math import atan2, ceil, cos, hypot, pi, sin
from pathlib import Path
import sys

import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "profiles" / "nine"
sys.path.insert(0, str(SRC))
import spiral as s
from check import anchored, bits, replay, rotate, bad

INK = "#142D40"
TEAL = "#00796F"
RUST = "#B04427"
BLUE = "#37508C"
GOLD = "#B67819"
MUTED = "#435C6C"
GREY = "#CCD9DD"
LINE = "#99ADB5"
PALE = "#E1F2ED"
GHOST = "#EEF3F4"
PINK = "#F9E8D8"
WHITE = "#FFFFFF"

FONTS = Path(reportlab.__file__).resolve().parent / "fonts"
for font, file in [("Vera", "Vera.ttf"), ("VeraBold", "VeraBd.ttf")]:
    pdfmetrics.registerFont(TTFont(font, str(FONTS / file)))


def start(name, height):
    global c
    c = canvas.Canvas(str(HERE / ("nine-" + name + ".pdf")),
                      pagesize=(506, height), invariant=1)
    c.setLineCap(1)
    c.setLineJoin(1)
    c.setTitle("Langton's ant / " + name.replace("-", " "))
    c.setCreator("Window nine / supplementary figures")


def label(x, y, text, size=8.5, colour=INK, bold=False, align="left"):
    font = "VeraBold" if bold else "Vera"
    c.setFillColor(HexColor(colour))
    c.setFont(font, size)
    text = str(text)
    width = pdfmetrics.stringWidth(text, font, size)
    lo = x - width * dict(left=0, center=.5, right=1)[align]
    assert -.1 <= lo and lo + width <= 506.1, (lo, width, text)
    c.drawString(lo, y, text)


def path(points, colour=GREY, width=.7, dash=None):
    if len(points) < 2:
        return
    p = c.beginPath()
    p.moveTo(*points[0])
    for pt in points[1:]:
        p.lineTo(*pt)
    c.setLineWidth(width)
    c.setStrokeColor(HexColor(colour))
    c.setDash(dash or [])
    c.drawPath(p)
    c.setDash([])


def line(x0, y0, x1, y1, colour=GREY, width=.7, dash=None):
    path([(x0, y0), (x1, y1)], colour, width, dash)


def node(x, y, radius=2, colour=INK, ring=0):
    c.setFillColor(HexColor(colour))
    c.circle(x, y, radius, fill=1, stroke=0)
    if ring:
        c.setFillColor(HexColor(WHITE))
        c.circle(x, y, ring, fill=1, stroke=0)


def circle(x, y, radius, colour=GREY, width=.6):
    c.setStrokeColor(HexColor(colour))
    c.setLineWidth(width)
    c.circle(x, y, radius, fill=0, stroke=1)


def box(x, y, w, h, colour=GHOST):
    c.setFillColor(HexColor(colour))
    c.rect(x, y, w, h, fill=1, stroke=0)


def arrow(a, b, colour=INK, size=4, width=1):
    """Arrowhead with tip b, pointing from a."""
    ang = atan2(b[1]-a[1], b[0]-a[0])
    pts = [(b[0]-size*cos(ang+d), b[1]-size*sin(ang+d)) for d in (.48,-.48)]
    path([pts[0], b, pts[1]], colour, width)


def direction(a, b, colour, at=.55, size=4):
    z = tuple(a[i]+at*(b[i]-a[i]) for i in (0, 1))
    arrow(a, z, colour, size, 1.2)


def trace_tokens(word):
    """Cartesian read sites and anchor boundary points, fixed initial pose."""
    full = bits(word)
    assert not bad(full)
    (x, y, _), first, _, log = replay(full)
    visited = [(i, j) for i, j, h, bit in log] + [(x, y)]
    boundaries = []
    for idx in range(len(word)+1):
        (i, j, heading), _, _, _ = replay(bits(word[:idx]))
        dx, dy = rotate(.5, -2.5, heading)
        boundaries.append((i+dx, j+dy))
    return visited, boundaries


def anchors():
    start("anchors", 206)
    line(250, 7, 250, 200)
    for x, title, word, kind, fields in (
            (0, "A   Reversal", "CCCDCCC", "D",
             ("D", "4 units west", "north to south")),
            (257, "B   Quarter turn", "CBBBCABCC", "A",
             ("BBBCAB", "16 units north", "north to west"))):
        label(x+1, 192, title, 10, INK, True)
        visited, vertices = trace_tokens(word)
        all_pts = visited + vertices
        xmin, ymin = map(min, zip(*all_pts))
        xmax, ymax = map(max, zip(*all_pts))
        scale = min(127/(xmax-xmin), 158/(ymax-ymin))
        point = lambda i, j: (x+68+scale*(i-(xmin+xmax)/2),
                              96+scale*(j-(ymin+ymax)/2))
        path([point(*z) for z in visited], LINE, .95)
        rr = [point(*z) for z in vertices]
        first = word.index(fields[0])
        group = range(first, first+len(fields[0]))
        for i, (a, b) in enumerate(zip(rr, rr[1:])):
            colour = RUST if i in group else TEAL
            path([a,b], WHITE, 3.4)
            path([a,b], colour, 1.85)
            if hypot(a[0]-b[0], a[1]-b[1]) > 17:
                direction(a,b,colour,.58,3.6)
        for i, z in enumerate(rr):
            node(*z, 2.3, RUST if i-1 in group else TEAL)
        node(*rr[0], 3.4, INK, 1.5)
        node(*rr[-1], 3.1, INK)
        tx = x+144
        label(tx, 158, "Whole path", 8, MUTED)
        label(tx, 144, word, 9, INK, True)
        label(tx, 115, "Middle word", 8, MUTED)
        label(tx, 101, fields[0], 9, RUST, True)
        label(tx, 73, "Anchor shift", 8, MUTED)
        label(tx, 60, fields[1], 8.35, INK, True)
        label(tx, 34, "Heading", 8, MUTED)
        label(tx, 21, fields[2], 8.15, INK, True)
    c.save()


def stem():
    start("stem", 183)
    line(245, 7, 245, 179)
    label(1, 169, "A   One excursion", 10, INK, True)
    P, Q = (81, 80), (209, 80)
    circle(*P, 64, LINE, .8)
    circle(*P, 32, LINE, .8)
    A = (81-64*cos(.20), 80+64*sin(.20))
    B = (81+64*cos(.38), 80+64*sin(.38))
    excursion = [A, (40, 94), (57, 84), (75, 91), (89, 105),
                 (112, 118), B]
    for endpoint in (A, B):
        for origin in (P, Q):
            path([origin, endpoint], GREY, .77, [2, 2])
    path([P,(105,61),(164,61),Q], RUST, 1.8)
    path(excursion, TEAL, 2.2)
    direction(excursion[3], excursion[4], TEAL, .7, 4)
    for point in (A, B):
        node(*point, 2.8, TEAL)
    for point in (P, Q):
        node(*point, 3, INK)
    label(72, 68, "P", 9, INK, True)
    label(213, 77, "Q", 9, INK, True)
    label(77, 149, "D/2", 8, MUTED)
    label(40, 50, "D/4", 8, MUTED)
    label(147, 48, "stem", 8.5, RUST, True)
    label(144, 119, "excursion", 8.5, TEAL, True)

    label(258, 169, "B   Available turn counts", 10, INK, True)
    x = lambda t: 301 + 48*t + 96
    y = lambda j: 147 + 9*j
    for power in (0, -3, -6, -9, -12):
        line(x(-2), y(power), x(2), y(power), GREY)
        label(x(-2)-6,y(power)-3, "1" if not power else "1/"+str(2**(-power)),
              8.1, MUTED, False, "right")
    for power,tick in zip(range(-2,3), ("1/4","1/2","1","2","4")):
        line(x(power), y(0), x(power), y(-12), GREY)
        label(x(power), y(-12)-13, tick, 8.1, MUTED, False, "center")
    path([(x(-2),y(0)), (x(0),y(0)), (x(2),y(-12))], TEAL, 2)
    node(x(0),y(0), 2.8, RUST)
    label(x(-1), y(0)-14, "constant", 8.25, TEAL, True, "center")
    label(x(1.02), y(-4.1), "slope -6", 8.25, RUST, True)
    label(x(0), 5, "Least length divided by the square root of n",
          8.2, MUTED, False, "center")
    c.save()


def spirals():
    start("spirals", 228)
    label(1, 214, "A   Reversals in oblique coordinates", 9.7, INK, True)
    label(258, 214, "B   Bends in Cartesian coordinates", 9.7, INK, True)
    line(249, 8, 249, 221)
    n1, multiplicities = 1, (1, 1, 1, 1, 2, 2)
    x, y, h = 0, 0, 0
    pts = [(x, y)]
    labels = []
    for part, count in s.core(n1, multiplicities):
        (du, dv, dh), _ = anchored(bits(part))
        dx, dy = rotate(du, dv, h)
        x += count*dx
        y += count*dy
        h = (h+dh) % 4
        labels.append(part)
        pts.append((x,y))
    assert (x,y,h) == (25088, -124160, 0)
    inner = [(x,(y-3*x)/4) for x,y in pts]
    cut = labels.index("CAABB")+1
    # The leg out to the outer spiral is cropped only in panel A.
    left = lambda x, y: (113+.053*x, 114+.053*y)
    right = lambda x, y: (382+.00347*x, 114+.00347*y/5)
    for point, extent in ((left, (1700,1700)), (right, (26500,132500))):
        ex, ey = extent
        path([point(-ex,0),point(ex,0)],GREY,.7)
        path([point(0,-ey),point(0,ey)],GREY,.7)
    for i,tok in enumerate(labels[:cut]):
        a, b = left(*inner[i]), left(*inner[i+1])
        path([a,b], TEAL, 1.55)
        if tok in s.FOLDS:
            node(*a, 2.85, RUST)
        else:
            direction(a,b,TEAL,.45,4.4)
    path([left(*inner[cut]), left(1645,inner[cut][1])], TEAL,1.55)
    direction(left(*inner[cut]),left(1645,inner[cut][1]), TEAL, .61, 4.4)
    node(*left(*inner[0]),3.2,INK,1.6)
    label(116, 193, "v", 8.6, MUTED, True)
    label(209, 110, "u", 8.6, MUTED, True)
    label(5, 7, "Four reversals", 8.4,RUST,True)
    label(99, 7, "B then C between them",8.3,MUTED)
    for i,tok in enumerate(labels):
        a, b = right(*pts[i]), right(*pts[i+1])
        colour = TEAL if i < cut+1 else BLUE
        path([a,b],colour,1.1 if i < cut else 1.55)
        if i >= cut and tok not in s.BENDS:
            direction(a,b,colour,.5,4.4)
        if tok in s.BENDS:
            node(*b,2.85,RUST)
    node(*right(*pts[0]),2.8,INK,1.2)
    node(*right(*pts[-1]),3.8,RUST)
    node(*right(*pts[-1]),2,INK)
    label(387, 189, "y / 5",8.4,MUTED,True)
    label(479, 110, "x",8.6,MUTED,True)
    label(258, 7, "Four bends", 8.4,RUST,True)
    label(334, 7, "C before each bend",8.3,MUTED)
    c.save()


def profiles():
    for draw in (anchors, stem, spirals):
        draw()


if __name__ == "__main__":
    profiles()
