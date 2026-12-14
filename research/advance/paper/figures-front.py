"""Rebuild the vector figures in front.tex and front-count.tex.

Use Python 3.10+ with ReportLab. Only front-*.pdf in this directory are written.
The plots use the same bit strings as the independent construction checks.
"""
from pathlib import Path
import sys
import math
import reportlab
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"five-other"/"narrow"/"front"/"sweep9"))
import sequence as sw
import fibre
import simplex as sx
import sparse as sp

DIR = Path(reportlab.__file__).resolve().parent/"fonts"
for name, file in (("Text", "Vera.ttf"), ("Strong", "VeraBd.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(DIR/file)))
INK = "#142D40"
TEAL = "#00796F"
RUST = "#B04427"
BLUE = "#37508C"
GOLD = "#B67819"
MUTED = "#435C6C"
GREY = "#CCD9DD"
GHOST = "#EEF3F4"
PALE = "#E1F2ED"
PINK = "#F9E8D8"
WHITE = "#FFFFFF"
WID = 506


def begin(name, height):
    global c
    c = canvas.Canvas(str(HERE/("front-"+name+".pdf")), pagesize=(WID, height), invariant=1)
    c.setTitle("Langton's ant / "+name)
    c.setCreator("Reproducible data figures for diagonal drawdowns")
    c.setLineJoin(1)
    c.setLineCap(1)


def text(x, y, message, size=8.5, col=INK, bold=False, align="left"):
    c.setFont("Strong" if bold else "Text", size)
    c.setFillColor(HexColor(col))
    {"left": c.drawString, "center": c.drawCentredString,
     "right": c.drawRightString}[align](x, y, str(message))


def line(x, y, u, v, col=GREY, width=.65):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(width)
    c.line(x, y, u, v)


def box(x, y, w, h, col):
    c.setFillColor(HexColor(col))
    c.rect(x, y, w, h, fill=1, stroke=0)


def dot(x, y, r, col):
    c.setFillColor(HexColor(col))
    c.circle(x, y, r, fill=1, stroke=0)


def node(x, y, r, col):
    dot(x, y, r+.8, WHITE)
    dot(x, y, r, col)


def path(p, col, width=1.25, fill=None):
    z = c.beginPath()
    z.moveTo(*p[0])
    for a in p[1:]:
        z.lineTo(*a)
    if fill is not None:
        z.close()
        c.setFillColor(HexColor(fill))
    c.setLineWidth(width)
    c.setStrokeColor(HexColor(col))
    c.drawPath(z, fill=int(fill is not None))


def key(x, y, label, col, fs=8.25):
    line(x, y+2.6, x+12, y+2.6, col, 2.1)
    text(x+17, y, label, fs, col, True)


def arrow(x, y, u, v, col, w=1.15, tip=4):
    line(x, y, u, v, col, w)
    th = math.atan2(v-y, u-x)
    for z in (-.50, .50):
        line(u, v, u-tip*math.cos(th+z), v-tip*math.sin(th+z), col, w)


def records():
    begin("records", 171)
    w0 = sw.W*3
    w1 = sw.P*2+sw.R+sw.Q*2+sw.L
    for i, (word, use, title, hits) in enumerate((
            (w0, 104, "A    Two standard periods", 9),
            (w1, 0, "B    One transverse pass", 8))):
        off = 260*i
        at = sw.walk((1, 3, 1), word)[0]
        highest, vals = 3, []
        for _, f, _ in at:
            highest = max(highest, f)
            vals.append((f, highest, highest-f))
        vals = vals[use:]
        low = min(f for f, r, d in vals)
        hi = max(r for f, r, d in vals)
        x = lambda j: off+20+220*j/(len(vals)-1)
        y = lambda f: 34+99*(f-low)/(hi-low)
        text(off+1, 156, title, 10, INK, True)
        text(off+240, 142, f"{len(vals)} readings", 8.1, MUTED, False, "right")
        text(off+2, 142, f"Maximum drop   {hits}", 8.1, RUST, True)
        for g in (hi, low):
            line(x(0), y(g), x(len(vals)-1), y(g), GREY, .55)
            text(x(0)-5, y(g)-2.4, g, 7.4, MUTED, False, "right")
        for j in (0, len(vals)//2, len(vals)-1):
            line(x(j), 31, x(j), 33.5, MUTED, .5)
            text(x(j), 21, j, 7.4, MUTED, False, "center")
        for b, col in ((0, TEAL), (1, INK)):
            path([(x(j), y(t[b])) for j, t in enumerate(vals)], col, .95 if not b else 1.5)
        for j, (f, r, d) in enumerate(vals):
            if d == hits:
                node(x(j), y(f), 2.2, RUST)
    line(253, 19, 253, 165)
    key(18, 3, "Height F", TEAL)
    key(148, 3, "Running maximum", INK)
    dot(338, 6, 2.45, RUST)
    text(346, 3, "Largest drops", 8.4, RUST, True)
    c.save()


def height():
    begin("height", 178)
    text(0, 163, "A    Restrict new transverse rows", 9.7, INK, True)
    text(262, 163, "B    Raise the minimum row", 9.7, INK, True)
    line(251, 6, 251, 173)
    # Representative groups. The displayed widths are schematic.
    x = lambda i: 24+i*7.0
    y = lambda j: 43+7.8*j
    box(x(0)-3, y(0)-3, 7*8-1, 7.8*12, PALE)
    box(x(21)-3, y(0)-3, 7*8-1, 7.8*12, PALE)
    box(x(8)-3, y(0)-3, 7*13-1, 8*7.8, GHOST)
    for i in range(29):
        for j in range((i+1) % 2, 12, 2):
            dot(x(i), y(j), .86, GREY)
    for j, lab in ((0, "q-B"), (8, "q")):
        line(x(0)-3, y(j), x(28)+5, y(j), MUTED, .55)
        text(x(0)-5, y(j)-2.2, lab, 7.35, MUTED, False, "right")
    # A sample past with parity D+F odd in displayed indices.
    hist = [(9, 0), (8, 1), (9, 2), (10, 3), (11, 2), (12, 3), (13, 4),
            (14, 3), (15, 4), (16, 5), (17, 4), (18, 5), (19, 6),
            (20, 7), (19, 8)]
    path([(x(i), y(j)) for i, j in hist], INK, 1.4)
    node(x(19), y(8), 2.6, RUST)
    arrow(x(7), y(9.7), x(0), y(9.7), TEAL)
    arrow(x(21), y(9.7), x(28), y(9.7), TEAL)
    text(x(14), 141, "First arrival at q", 8.2, RUST, True, "center")
    line(x(16), 138, x(19), y(8)+4, RUST, .6)
    for middle, desc in ((3.5, "New"), (14, "History"), (24.5, "New")):
        text(x(middle), 25, desc, 8.2, TEAL if middle != 14 else INK, True, "center")
    text(x(14), 7, "Transverse coordinate D", 8, MUTED, False, "center")
    x = lambda i: 279+i*24
    y = lambda j: 36+j*10
    for i in range(4):
        low, high = i*1.95, 11-i*1.2
        col = (GHOST, PALE, "#BEDFD9", "#94CDC1")[i]
        box(x(i), y(low), x(9)-x(i), y(high)-y(low), col)
        line(x(i), y(low), x(i), y(high), TEAL, 1.1)
        text(x(i), 23, ("a", "a+1", "a+2", "a+3")[i], 7.8, TEAL, True, "center")
        if i:
            line(x(i), y(low), x(9), y(low), WHITE, .75)
            line(x(i), y(high), x(9), y(high), WHITE, .75)
    text(267, 140, "v", 8.2, MUTED)
    text(267, 34, "u", 8.2, MUTED)
    text(470, y(9.9), "Upper loss", 7.8, INK, False, "right")
    text(470, y(.7), "Lower loss", 7.8, INK, False, "right")
    text(422, y(6.35), "Rows retained", 8.1, INK, True, "center")
    text(388, 7, "Each trim removes one extreme", 8, MUTED, False, "center")
    c.save()


def cuts():
    begin("cuts", 183)
    text(1, 169, "A    The 76-step crossing", 9.8, INK, True)
    text(260, 169, "B    Landing heights at the eight cuts", 9.8, INK, True)
    p, end = sw.walk((1, 3, 1), sw.P)
    coords = [x[:2] for x in p]+[end[:2]]
    x = lambda i: 12+i*24.8
    y = lambda j: 17+j*14.0
    for d in range(1, 10):
        for f in range(1 if d%2 else 2, 10, 2):
            dot(x(d), y(f), 1, GREY)
    for d in range(8):
        line(x(d+.5), y(1)-4, x(d+.5), y(9)+4, GREY, .65)
        text(x(d+.5), 12, d, 7.5, MUTED, False, "center")
    for f in (1, 5, 9):
        text(7, y(f)-2, f, 7.6, MUTED, False, "center")
    path([(x(d), y(f)) for d, f in coords], TEAL, 1.2)
    arrow(x(0), y(2), x(1), y(3), RUST, 1.35)
    node(x(1), y(3), 2.5, RUST)
    node(x(9), y(3), 2.5, TEAL)
    text(0, 153, "g", 8.4, MUTED, True)
    text(140, 2, "cut number", 7.5, MUTED, False, "center")
    line(248, 5, 248, 179)
    rows = []
    for z in (sx.HERE/"sweep9.txt").read_text(encoding="ascii").splitlines():
        if z.startswith("cycle 23 0 "):
            rows = [x.split(",")[0] for x in z.split()[3:]]
    assert len(rows) == 8 and sum(map(len, rows)) == 76
    for j, w in enumerate(rows):
        y0 = 142-16.1*j
        if j % 2 == 0:
            box(258, y0-3.5, 246, 14.5, GHOST)
        text(266, y0, j, 8.5, MUTED, True)
        for k, b in enumerate(w):
            text(285+10.1*k, y0, b, 8.7, RUST if int(b) == 1 else TEAL,
                 int(b) == 1, "center")
        text(499, y0, len(w), 8.5, INK, True, "right")
    text(265, 156, "Cut", 7.1, MUTED)
    text(325, 156, "Visits in time order", 7.1, MUTED)
    text(500, 156, "Total", 7.1, MUTED, False, "right")
    text(261, 8, "Three visits at height 1", 8.1, RUST, True)
    text(500, 8, "76 landings", 8.1, INK, True, "right")
    c.save()


def triangle():
    begin("triangle", 185)
    text(1, 171, "A    All attainable limit points", 9.6, INK, True)
    text(246, 171, "B    The three limiting histograms", 9.6, INK, True)
    x = lambda u: 40+(u-3)*48
    y = lambda v: 33+(v-3)*37
    for k in range(3, 7):
        line(x(3), y(k), x(6), y(k), GREY, .6)
        line(x(k), y(3), x(k), y(6), GREY, .6)
        text(x(k), 18, k, 7.8, MUTED, False, "center")
        text(24, y(k)-2.4, k, 7.8, MUTED, False, "right")
    corners = [(x(6), y(3)), (x(3), y(3)), (x(3), y(6))]
    path(corners, TEAL, 1.25, PALE)
    for j, ((u, v), col) in enumerate(zip(corners, (TEAL, BLUE, RUST))):
        node(u, v, 3.2, col)
        text(u+6, v+4, "V"+str(j), 8.1, col, True)
    text(2, 154, "Drop 8", 7.9, MUTED, True)
    text(122, 2, "Drop 0", 8, MUTED, True, "center")
    line(227, 5, 227, 180)
    x = lambda u: 263+28*u
    y = lambda v: 30+5.15*v
    for k in (0, 5, 10, 15, 20):
        line(x(0)-11, y(k), x(8)+10, y(k))
        text(248, y(k)-2.4, k, 7.2, MUTED, False, "right")
    for j, col in enumerate((TEAL, BLUE, RUST)):
        key(270+j*73, 150, "V"+str(j), col)
        row = [a+b for a, b in zip(sx.PH, (0,)*j+sx.QH)]
        for k, z in enumerate(row):
            box(x(k)+6*(j-1)-2.4, y(0), 4.8, y(z)-y(0), col)
    for k in range(9):
        text(x(k), 17, k, 7.5, MUTED, False, "center")
    text(371, 2, "Drawdown in levels", 8, MUTED, True, "center")
    c.save()


def sweeps():
    begin("sweeps", 194)
    text(1, 180, "A    Three passes of increasing width", 9.7, INK, True)
    text(322, 180, "B    One eight-row unit", 9.7, INK, True)
    line(310, 5, 310, 190)
    widths = [3, 4, 5]
    x = lambda u: 51+5.95*u
    y = lambda v: 17+5.15*v
    for k in range(1, 30, 4):
        line(11, y(k), 299, y(k), GHOST, .65)
    pos = 1, 3, 1
    for n in widths:
        for w, col in ((sw.P*n, TEAL), (sw.R, GOLD), (sw.Q*n, BLUE), (sw.L, GOLD)):
            sites, end = sw.walk(pos, w)
            path([(x(d), y(f)) for d, f, b in sites]+[(x(end[0]), y(end[1]))], col, .9)
            pos = end
    node(x(1), y(3), 2.5, INK)
    text(x(1)-5, y(3)-9, "start", 7.5, INK, True, "right")
    node(x(pos[0]), y(pos[1]), 2.5, RUST)
    text(x(pos[0])-1, y(pos[1])+7, "to W", 7.5, RUST, True, "center")
    key(4, 3, "Outward P", TEAL)
    key(109, 3, "Return Q", BLUE)
    key(213, 3, "Connectors", GOLD)
    x = lambda u: 342+16.5*u
    y = lambda v: 16+10.9*v
    for d in range(1, 9):
        for f in range(1 if d%2 else 2, 14, 2):
            dot(x(d), y(f), .9, GREY)
    for u, t, col in (((1, 3, 1), sw.P, TEAL), ((8, 8, 0), sw.Q, BLUE)):
        at, end = sw.walk(u, t)
        path([(x(d), y(f)) for d, f, b in at]+[(x(end[0]), y(end[1]))], col, 1.2)
    for d, f in sw.A:
        box(x(d)-1.95, y(f)-1.95, 3.9, 3.9, INK)
    for f in (1, 7, 13):
        text(328, y(f)-2, f, 7.6, MUTED, False, "right")
    text(325, 164, "F", 7.8, MUTED, True)
    box(332, 4, 4.9, 4.9, INK)
    text(343, 3, "Eight required black inputs", 8.2, INK)
    c.save()


def hull(cells):
    p = sorted(set(cells))
    def half(v):
        h = []
        for a in v:
            while len(h) > 1:
                b, d = h[-2:]
                if (d[0]-b[0])*(a[1]-b[1]) > (d[1]-b[1])*(a[0]-b[0]):
                    break
                h.pop()
            h.append(a)
        return h
    return half(p)[:-1]+half(reversed(p))[:-1]


def twins():
    begin("twins", 233)
    e = [(i, j) for i in range(1, 8) for j in range(1, 8)]
    s1 = {(i, j) for i, j in e if (i+j)%2 == 1}
    s2 = {(i, j) for i, j in e if (i+2*j)%7 <= 2} | {(1, 1), (2, 1), (3, 1)}
    assert len(s1) == len(s2) == 24
    common = sw.seed([8]*8)
    edges = hull(common)
    for i, z in enumerate((s1, s2)):
        initial = fibre.make(8, 8, z)
        assert len(initial) == 180 and hull(initial) == edges
        x0 = 256*i
        text(x0+4, 218, "Seed "+("A", "B")[i], 10, INK, True)
        text(x0+244, 218, "24 of 49 changes", 8.2, MUTED, False, "right")
        pos = lambda u: (x0+143+2.84*u[0], 31+2.84*u[1])
        path([pos(v) for v in edges], GREY, .7, GHOST)
        for a, b in sorted(initial):
            u, v = pos((a, b))
            if (a, b) in common:
                dot(u, v, 1.29, INK)
            else:
                dot(u, v, 2.22, RUST)
        node(*pos((0, 0)), 2.6, TEAL)
    line(253, 20, 253, 228)
    for x, label, col in ((17, "156 fixed black sites", INK), (211, "24 added sites", RUST),
                          (385, "Ant at the origin", TEAL)):
        dot(x, 7, 2.5, col)
        text(x+10, 4, label, 8.1, col, True)
    c.save()


def lanes():
    begin("lanes", 213)
    text(1, 199, "A seven-lane example with six return periods", 9.6, INK, True)
    text(505, 199, "n = 6      a = s = 0", 8.4, MUTED, False, "right")
    n = 6
    use = {0, 2, 3, 5}
    mult = 4*n
    start = sp.boot(n, 0, 0)
    x = lambda f: 14+1.39*(f+135)
    y = lambda d: 42+1.46*d
    for k in range(7):
        line(x(16*k-3), 28, x(16*k-3), 186, GHOST, .7)
    root = start
    for word, col, weight in (
        (sp.L+sp.W*(25+mult)+sp.A+sp.W*(42+mult)+sp.Y+sp.W*(58+mult)
         +sp.X+sp.W*(50+mult)+sp.Z+sp.W*(41+mult)+sp.Y+sp.W*(42+mult)
         +sp.A+sp.W*(19+mult)+sp.IN, "#AABEC5", .67),
        ("".join(sp.SHORT if i in use else sp.C for i in range(n)), TEAL, .74),
        (sp.OUT+sp.W*2, BLUE, .87)):
        v, root = sp.walk(root, word)
        path([(x(f), y(d)) for f, d, h, b in v]+[(x(root[0]), y(root[1]))], col, weight)
    for j in use:
        node(x(20+16*j), y(4), 2.5, RUST)
    node(x(start[0]), y(start[1]), 2.4, INK)
    text(x(start[0])+6, y(start[1])-2, "start", 7.7, INK, True)
    text(2, 183, "D", 7.8, MUTED, True)
    text(496, 25, "F", 7.8, MUTED, True)
    key(3, 4, "Earlier passes", MUTED)
    key(132, 4, "Return periods", TEAL)
    key(266, 4, "Exit and tail", BLUE)
    dot(403, 6.8, 2.5, RUST)
    text(412, 4, "Added sites", 8.3, RUST, True)
    c.save()


def clusters():
    begin("clusters", 158)
    text(1, 144, "Two orders of the same four cluster types", 9.6, INK, True)
    text(505, 144, "35 return periods    /    k = 2050", 8.3, MUTED, False, "right")
    xs = lambda j: 16.5+13.9*j
    for row, (y, words) in enumerate(((108, ((5, 6, 7), (10, 12, 13), (19, 20, 22), (26, 28, 30))),
                                      (51, ((5, 7, 9), (13, 15, 16), (19, 20, 21), (27, 28, 30))))):
        for j in range(35):
            box(xs(j)-5.8, y-4.8, 11.6, 9.6, GHOST)
            if j % 5 == 0 or j == 34:
                text(xs(j), y-15, j, 6.9, MUTED, False, "center")
        dot(xs(0), y, 3.1, INK)
        text(xs(0), y+12, "fixed", 7.4, INK, True, "center")
        for a, b, d in words:
            u, v = b-a, d-b
            col = {(1, 1): TEAL, (1, 2): BLUE, (2, 1): RUST, (2, 2): GOLD}[(u, v)]
            line(xs(a), y, xs(d), y, col, 1.4)
            for x in (a, b, d):
                dot(xs(x), y, 3.0, col)
            text((xs(a)+xs(d))/2, y+12, f"({u}, {v})", 7.7, col, True, "center")
    line(1, 81, 505, 81, GREY, .5)
    dot(12, 12, 2.8, INK)
    text(22, 9, "Each point adds a black site", 8.0, INK)
    text(504, 9, "Pairs give the two spacings inside a cluster", 8.0, MUTED, False, "right")
    c.save()


if __name__ == "__main__":
    for make in (records, height, cuts, triangle, sweeps, twins, lanes, clusters):
        make()
        print(make.__name__, "OK")
