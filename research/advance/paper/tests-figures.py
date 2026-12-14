"""Set the two English figures from the certified lists. Python 3.10+, ReportLab.

The Chinese chapter uses the same drawing code via its local tests-figures.py.
Only tests-two.pdf and tests-triples.pdf in the requested directory are written.
"""
from collections import defaultdict, Counter
from pathlib import Path
import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

HERE = Path(__file__).resolve().parent
BASE = HERE.parent/"prescribe"
INK, MID, LINE = "#142D40", "#456070", "#C8D8DD"
SEA, LIGHT = "#00796F", "#E1F3F0"
RUST, PEACH = "#AC4227", "#F9E8DB"
PALE, WHITE = "#EDF3F5", "#FFFFFF"
WIDTH = 500


def data(name):
    return [tuple(map(int,t.split())) for t in (BASE/name).read_bytes().splitlines()]


class Sheet:
    def __init__(self, output, chinese=False):
        self.output = output
        self.chinese = chinese
        fonts = Path(reportlab.__file__).resolve().parent/"fonts"
        pdfmetrics.registerFont(TTFont("NormalTest", str(fonts/"Vera.ttf")))
        pdfmetrics.registerFont(TTFont("BoldTest", str(fonts/"VeraBd.ttf")))
        if chinese:
            pdfmetrics.registerFont(TTFont("NormalZH", "C:/Windows/Fonts/msyh.ttc"))
            pdfmetrics.registerFont(TTFont("BoldZH", "C:/Windows/Fonts/msyhbd.ttc"))

    def start(self, name, height):
        self.c = canvas.Canvas(str(self.output/f"tests-{name}.pdf"),pagesize=(WIDTH,height),invariant=1)
        self.c.setTitle("Langton's ant / "+name)
        self.c.setCreator("Certified test lists")
        self.c.setLineWidth(.65)

    def box(self, x, y, w, h, c):
        self.c.setFillColor(HexColor(c))
        self.c.rect(x,y,w,h,fill=1,stroke=0)

    def circle(self, x, y, r, c):
        self.c.setFillColor(HexColor(c))
        self.c.circle(x,y,r,fill=1,stroke=0)

    def text(self, x, y, msg, size=8.4, color=INK, bold=False, align=0):
        msg = str((msg[1] if self.chinese else msg[0]) if isinstance(msg,tuple) else msg)
        east = any(ord(x)>255 for x in msg)
        font = ("Bold" if bold else "Normal") + ("ZH" if east else "Test")
        size *= 1.08 if east else 1
        self.c.setFont(font,size)
        self.c.setFillColor(HexColor(color))
        width = pdfmetrics.stringWidth(msg,font,size)
        x -= (1+align)*width/2
        if x<0 or x+width>WIDTH: raise ValueError((x,msg,width))
        self.c.drawString(x,y,msg)

    def two(self):
        lists = [set(t) for t in data("short-lists.txt")]
        mandatory = data("necessary.txt")
        forced = {v[1] for v in mandatory if len(v)==2}
        rows = [906,1022,1039,1046,1058,1094,1126,1225]
        groups = {n:set(t) for n,*t in mandatory if n in rows}
        assert len(lists)==20 and len(forced)==42
        assert Counter(map(max,lists))=={95:2,97:12,101:6}
        self.start("two",310)
        self.text(2,297,("Choices completing the 42 compulsory tests","在 42 个必选长度上补入的八项"),10.0,INK,True,-1)
        self.text(498,297,("Column labels are target totals","右侧八列以目标缺陷数为列名"),8.2,MID,False,1)
        self.box(0,272,WIDTH,17,INK)
        pos = lambda j: 103+j*49.4
        self.text(15,277,("ID","编号"),8.0,WHITE,True)
        self.text(54,277,("Max","最大值"),8.0,WHITE,True)
        for j,n in enumerate(rows): self.text(pos(j),277,n,8.2,WHITE,True)
        for i,t in enumerate(lists):
            y = 260-i*12.2
            add = [t&groups[n] for n in rows]
            assert all(len(v)==1 for v in add)
            assert t == forced.union(*add) and len(t)==50
            if i%2: self.box(0,y-3.3,WIDTH,12.2,PALE)
            if i in (2,14): self.box(0,y+8.3,WIDTH,.85,LINE)
            self.box(35,y-3.2,38,12.0,LIGHT if max(t)==95 else PEACH if max(t)==101 else LINE)
            self.text(15,y,i+1,7.8,MID)
            self.text(54,y,max(t),8.2,SEA if max(t)==95 else RUST if max(t)==101 else INK,True)
            for j,v in enumerate(add):
                common = rows[j] in (906,1039)
                self.text(pos(j),y,next(iter(v)),8.35,SEA if common else INK,common)
        self.box(0,22,WIDTH,.7,LINE)
        self.text(2,6,("Two further widths occur in every shortest list",
                   "最短清单还共同包含两个长度"),8.4,SEA,True,-1)
        self.text(498,6,("71 from row 906 and 53 from row 1039",
                   "目标 906 选 71，目标 1039 选 53"),8.4,SEA,True,1)
        self.c.save()

    def triples(self):
        choices = defaultdict(list)
        for i,j,a,b in data("tests-cross/one-triples.txt"):
            assert i<j<a and (b<0 or a<=b)
            choices[i,j].append((a,b))
        rows = sorted({i for i,j in choices})
        tails = {t for t,v in choices.items() if any(b==-1 for a,b in v)}
        assert (len(rows),len(choices),len(tails))==(11,89,28)
        self.start("triples",217)
        self.text(1,202,("First two widths of a valid one-cell triple",
                        "能补成一格有效三元清单的前两项"),10,INK,True,-1)
        self.text(499,202,("89 feasible pairs","共 89 对"),8.6,MID,False,1)
        x = lambda j: 36+(j-7)*13.15
        y = lambda i: 169-rows.index(i)*12.0
        self.text(12,184,"i",8,MID,True)
        self.text(495,184,"j",8,MID,True)
        for j in range(7,42): self.text(x(j),184,j,7.4,MID)
        for rank,i in enumerate(rows):
            if rank%2==0:self.box(0,y(i)-6,WIDTH,12,PALE)
            self.text(12,y(i)-2.7,i,7.9,INK,True)
            for j in range(7,42):
                if j<=i: continue
                if (i,j) in tails:
                    self.circle(x(j),y(i),4.0,RUST)
                    self.circle(x(j),y(i),1.55,WHITE)
                elif (i,j) in choices:
                    self.circle(x(j),y(i),3.25,SEA)
                else:self.circle(x(j),y(i),.87,LINE)
        self.box(0,34,WIDTH,.7,LINE)
        self.circle(7,18,3.25,SEA)
        self.text(16,15,("Finitely many third widths","第三项只有有限种取法"),8.1,SEA,True,-1)
        self.circle(206,18,4,RUST)
        self.circle(206,18,1.55,WHITE)
        self.text(215,15,("Every sufficiently large third width","第三项可取任意充分大的长度"),8.1,RUST,True,-1)
        self.circle(423,18,1.2,LINE)
        self.text(429,15,("None","不能补成"),8.15,MID,False,-1)
        self.c.save()


def draw(where=HERE, chinese=False):
    fig = Sheet(where,chinese)
    fig.two()
    fig.triples()


if __name__ == "__main__":
    draw()
