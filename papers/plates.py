"""Recreate the English plates in volumes V to VII from the project data.

Run with python -B papers/plates.py. Requires ReportLab for VI and VII.
The delivered PDFs are sufficient to compile the papers without this script.
"""
from pathlib import Path
import runpy
import shutil
import sys

from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

PAPERS = Path(__file__).resolve().parent
SOURCE = PAPERS.parent / "research" / "advance" / "paper"


def blank(path):
    # Sample at integer times before the turn. The permanent-tail proof is
    # in research/formal/Blank.lean, not in these finite drawing checks.
    e, period = 9977, 104
    black = set()
    p = [(0, 0)]
    d = 0
    for _ in range(e + period * 19):
        x, y = p[-1]
        d = (d + (-1 if (x, y) in black else 1)) % 4
        black.symmetric_difference_update({(x, y)})
        u, v = ((0, 1), (1, 0), (0, -1), (-1, 0))[d]
        p.append((x + u, y + v))
    assert all(p[i + period] == (p[i][0] - 2, p[i][1] - 2)
               for i in range(e, len(p) - period))
    ink, teal, rust, gray = map(HexColor, ("#142D40", "#00796F", "#B04427", "#8798A6"))
    c = canvas.Canvas(str(path), pagesize=(510, 236), invariant=1)
    c.setTitle("The white board and its first two highway periods")

    def label(x, y, t, color=ink, size=9, bold=False):
        c.setFillColor(color)
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawString(x, y, t)

    def line(points, color, width=1):
        c.setStrokeColor(color)
        c.setLineWidth(width)
        c.setLineJoin(1)
        c.setLineCap(1)
        c.setDash()
        q = c.beginPath()
        q.moveTo(*points[0])
        for xy in points[1:]:
            q.lineTo(*xy)
        c.drawPath(q)

    def transform(points, x0, w):
        xs, ys = zip(*points)
        k = min(w / (max(xs) - min(xs)), 166 / (max(ys) - min(ys)))
        midx, midy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        return lambda pt: (x0 + w/2 + (pt[0]-midx)*k, 122 + (pt[1]-midy)*k)

    label(2, 222, "A    From the origin to the highway", size=11, bold=True)
    label(270, 222, "B    Two consecutive periods", size=11, bold=True)
    line([(255, 4), (255, 231)], HexColor("#CBDADC"), .6)
    a = transform(p, 6, 231)
    b = transform(p[e:e + 2 * period + 1], 273, 230)
    line(list(map(a, p[:e + 1])), gray, .52)
    line(list(map(a, p[e:])), teal, .7)
    for idx, col in [(0, ink), (e, rust)]:
        c.setFillColor(col)
        c.circle(*a(p[idx]), 2.5, stroke=0, fill=1)
    # The wider first line remains visible where edges overlap.
    for j, col, thickness in [(0, teal, 4.8), (1, rust, 1.9)]:
        start = e + j * period
        line(list(map(b, p[start:start+period+1])), col, thickness)
    for j in range(3):
        x, y = b(p[e + j*period])
        c.setFillColor(ink)
        c.circle(x, y, 3.25, stroke=0, fill=1)
    label(2, 17, "Origin", ink, bold=True)
    label(50, 17, "Entry at 9,977", rust, bold=True)
    label(134, 17, "Next 19 periods", teal, bold=True)
    label(2, 3, "North is up. Each edge represents one move.", size=8.5)
    label(270, 17, "9,977 to 10,081", teal, bold=True)
    label(380, 17, "10,081 to 10,185", rust, bold=True)
    label(270, 3, "Each period moves two cells west and two south.", size=8.5)
    c.save()


def main():
    # Reuse the existing English labels instead of the localized book plates.
    for name in ("caproute.pdf", "equalcost.pdf"):
        shutil.copyfile(SOURCE / name, PAPERS / "05-entropy-reconstruction/figures" / name)
    # Use the English branch of the original bilingual rendering code, but
    # never let it write to either the book or the earlier English papers.
    sys.path.insert(0, str(SOURCE))
    mod = runpy.run_path(str(SOURCE / "figures-area.py"))
    mod["g"].OUT = PAPERS / "06-spatial-growth/figures"
    mod["diagram"]()
    blank(PAPERS / "07-translation-classification/figures/blank.pdf")


if __name__ == "__main__":
    main()
