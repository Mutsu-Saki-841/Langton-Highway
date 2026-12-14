"""Draw the two-peak test path, critical curve and the 6 by 7 tile.

Run python -B advance/paper/escape-figures.py from the supplied repository.
The published PDFs are included. Redrawing needs ReportLab and Microsoft
YaHei from Windows for the Chinese text. Pass --english to omit that text.
All paths and coordinates are directly from sections 3 and 6.
"""
import math
import sys
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

here = Path(__file__).resolve().parent
chinese = here.parent / "thesis-cn"
ink, muted, sea, rust, pale, sky, faint = map(HexColor, (
    "#172D40", "#445F6B", "#00796F", "#A44225", "#CBDADC",
    "#E7F4F1", "#F1F5F7"))

class Drawing:
    def __init__(self, cn, name, height):
        self.cn = cn
        path = (chinese if cn else here) / ("escape-"+name+".pdf")
        c = self.c = canvas.Canvas(str(path), pagesize=(442,height),
                                   invariant=1, pageCompression=1)
        c.setTitle("Langton's ant   /   "+name)
        c.setAuthor("Escape times and the limits of fixed clocks")
        c.setLineJoin(1)
        c.setLineCap(1)

    def label(self,x,y,en,zh=None,sz=9,color=ink,bold=False,align=0,italic=False):
        text = en
        font = 'Helvetica-Bold' if bold else ('Helvetica-Oblique' if italic else 'Helvetica')
        if self.cn and zh is not None:
            font = "CnB" if bold else "Cn"
            text = zh
        self.c.setFillColor(color)
        self.c.setFont(font,sz)
        modes = [self.c.drawString,self.c.drawCentredString,self.c.drawRightString]
        modes[align](x,y,text)

    def line(self,pts,color,width=1,dash=None):
        c=self.c
        c.setLineWidth(width)
        c.setStrokeColor(color)
        if dash:
            c.setDash(dash)
        p=c.beginPath()
        p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        c.drawPath(p)
        c.setDash()

    def arrow(self,u,v,color,width=1.5,s=5):
        self.line([u,v],color,width)
        x,y=v
        a=math.atan2(y-u[1],x-u[0])
        self.line([(x-s*math.cos(a-.52),y-s*math.sin(a-.52)),(x,y),
                   (x-s*math.cos(a+.52),y-s*math.sin(a+.52))],color,width)

    def dot(self,z,r,color,stroke=None):
        self.c.setFillColor(color)
        self.c.setStrokeColor(stroke or color)
        self.c.setLineWidth(1)
        self.c.circle(*z,r,stroke=int(stroke is not None),fill=1)

    def rect(self,x,y,w,h,color):
        self.c.setFillColor(color)
        self.c.rect(x,y,w,h,fill=1,stroke=0)

    def finish(self):
        self.c.showPage()
        self.c.save()

def peaks(cn):
    d=Drawing(cn,'peaks',176)
    d.label(3,161,'A   Three negative reads','A   三处负号读点',10.5,sea,True)
    d.label(235,161,'B   The critical curve','B   临界曲线',10.5,sea,True)
    d.line([(222,6),(222,170)],pale,.5)
    P=lambda x,y:(125+21*x,119+21*y)
    for x in range(-5,4):
        d.line([P(x,-4),P(x,1)],pale,.45)
    for y in range(-4,2):
        d.line([P(-5,y),P(3,y)],pale,.45)
    positive=[(-5,-4),(-5,-3),(-4,-3),(-4,-2),(-3,-2),
              (-3,-1),(-2,-1),(-2,0),(-1,0),(-1,1),(0,1)]
    core=[(0,1),(0,0),(1,0)]
    negative=[(1,0),(1,-1),(0,-1),(0,-2),(-1,-2),
              (-1,-3),(-2,-3),(-2,-4),(-3,-4)]
    for pts,col in [(positive,sea),(core,rust),(negative,sea)]:
        d.line([P(*p) for p in pts],col,2.4)
    for (u,v) in [(positive[2],positive[3]),(negative[5],negative[6])]:
        d.arrow(P(*u),P(*v),sea,1.6)
    for pt in core: d.dot(P(*pt),3.2,rust)
    for x,y,s in [(131,137,'(0, 1)'),(113,107,'(0, 0)'),(152,116,'(1, 0)')]:
        d.label(x,y,s,None,8.2,rust,True)
    d.label(102,9,'The two arms have positive products.','两臂上各点的乘积均为正。',8.9,muted,align=1)
    low,high=1,3.2
    X=lambda a:260+73*(a-low)
    Y=lambda b:28+53*(b-low)
    for i in [1,2,3]:
        d.line([(X(i),Y(low)),(X(i),Y(high))],pale,.45)
        d.line([(X(low),Y(i)),(X(high),Y(i))],pale,.45)
        d.label(X(i),14,str(i),None,8,muted,align=1)
        d.label(250,Y(i)-3,str(i),None,8,muted,align=2)
    d.arrow((X(low),Y(low)),(X(high),Y(low)),muted,.8)
    d.arrow((X(low),Y(low)),(X(low),Y(high)),muted,.8)
    d.label(429,24,"a",None,10,ink,italic=True)
    d.label(245,144,"b",None,10,ink,italic=True)
    d.line([(X(1),Y(1)),(X(high),Y(high))],muted,.8,[3,3])
    def root(a):
        x=a-1
        return (math.sqrt((x+3)**2+4*(x+2)**2/x)-(x+3))/2
    start=root(high)
    a=[start+(high-start)*k/200 for k in range(201)]
    d.line([(X(t),Y(root(t))) for t in a],sea,2)
    alpha=(3+math.sqrt(17))/4
    dot=X(alpha),Y(alpha)
    d.dot(dot,3,rust)
    d.line([dot,(dot[0]+8,dot[1]+39),(dot[0]+18,dot[1]+39)],rust,.75)
    d.label(dot[0]+22,dot[1]+36,'a = b',None,9.5,rust,True)
    d.finish()

def tiles(cn):
    d=Drawing(cn,'tiles',170)
    d.label(3,155,'A   One eastward tile','A   向东的一个单元',10.5,sea,True)
    d.label(212,155,'B   Alternating rows of tiles','B   相邻两行反向铺排',10.5,sea,True)
    d.line([(197,4),(197,164)],pale,.5)
    P=lambda x,y:(36+18*x,29+18*y)
    d.rect(27,20,108,126,faint)
    d.rect(27,56,90,72,sky)
    for x in range(6):
        for y in range(7):
            d.dot(P(x,y),1.2,pale)
    # The listed gamma_2 has products ++--- and starts at (0,2).
    core=[(0,2),(0,3),(1,3),(1,2),(2,2),(2,1)]
    tail=[(2,1),(3,1),(3,0),(4,0),(4,1),(5,1),(5,2),(6,2)]
    d.arrow(P(-1,2),P(0,2),sea,1.6)
    d.line([P(*p) for p in core],sea,2.2)
    d.line([P(*p) for p in tail],ink,2)
    d.arrow(P(5,2),P(6,2),ink,1.6)
    d.dot(P(1,2),3.1,rust)
    d.label(53,52,'p',None,10,rust,True,align=1,italic=True)
    d.label(82,5,'Product bits 11000','取乘积词 11000',9,muted,align=1)
    # The variable-width gap separates the left and right ends of the row.
    Q=lambda x,y:(232+10*x,13+9*y)
    for row in range(2):
        y0=row*7
        for t in [0,11]:
            d.rect(Q(t,0)[0]-5,Q(0,y0)[1]-4.5,60,63,faint)
            for i in range(6):
                for j in range(7): d.dot(Q(t+i,y0+j),.7,pale)
            def R(x,y):return Q(t+(5-x if row else x),y0+y)
            d.line([R(*p) for p in core],sea,1.45)
            d.line([R(*p) for p in tail[:-1]],ink,1.45)
            d.dot(R(1,2),2.1,rust)
        d.label(312,Q(0,y0+2)[1]-1,'...',None,15,muted,align=1)
    for x in [5,16]:
        d.arrow(Q(x,2),Q(x+1,2),ink,1.1,3)
    for x in [0,11]:
        d.arrow(Q(x,9),Q(x-1,9),ink,1.1,3)
    qs=[Q(17,2)]
    for i in range(7):
        qs.append(Q(17+i%2,3+i))
        if i!=6: qs.append(Q(18-i%2,3+i))
    qs.append(Q(16,9))
    d.line(qs,ink,1.45)
    d.arrow(Q(17,9),Q(16,9),ink,1.1,3)
    d.finish()

def run():
    peaks(False)
    tiles(False)
    if '--english' in sys.argv:
        return
    for name,filename in [('Cn','msyh.ttc'),('CnB','msyhbd.ttc')]:
        pdfmetrics.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/filename)))
    peaks(True)
    tiles(True)

if __name__ == '__main__':
    run()

