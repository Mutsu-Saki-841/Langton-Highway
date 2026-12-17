"""Draw the three-cell article figures with ReportLab.
All points are produced from the displayed seeds. No external asset files.
"""
from pathlib import Path
import sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'triples' / 'all'))
from fourth import trace, need

ink = '#102d40'
blue = '#076967'
red = '#ad401c'
grey = '#4f6671'
faint = '#d3dee1'
gold = '#a65c10'
cream = '#faedd5'
white = '#ffffff'
pale = '#e2f2ee'


def figure(name, height):
    global c
    c = Canvas(str(ROOT / (name+'.pdf')), pagesize=(430, height), pageCompression=1, invariant=True)
    c.setTitle(name.replace('-',' ').title())
    c.setAuthor('Qunxing')
    c.setLineCap(1)
    c.setLineJoin(1)


def box(x,y,w,h,col):
    c.setFillColor(HexColor(col))
    c.rect(x,y,w,h,fill=1,stroke=0)


def line(pts, col=ink, w=.7, dash=None):
    c.setDash(dash or [])
    c.setStrokeColor(HexColor(col)); c.setLineWidth(w)
    q=c.beginPath()
    q.moveTo(*pts[0])
    for p in pts[1:]:
        q.lineTo(*p)
    c.drawPath(q,stroke=1,fill=0)
    c.setDash([])


def label(x,y,t,size=9,col=ink,font='Helvetica',align='left'):
    c.setFont(font,size)
    c.setFillColor(HexColor(col))
    {'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[align](x,y,t)


def pin(x,y,col,rad=2.1):
    c.setLineWidth(.85); c.setStrokeColor(HexColor(white)); c.setFillColor(HexColor(col))
    c.circle(x,y,rad,fill=1,stroke=1)


def arrow(x,y,u,v,col=ink,w=.8):
    import math
    dx=u-x;dy=v-y
    length=math.hypot(dx,dy)
    a=dx/length;b=dy/length
    line([(x,y),(u,v)],col,w)
    line([(u-4*a+1.6*b,v-4*b-1.6*a),(u,v),(u-4*a-1.6*b,v-4*b+1.6*a)],col,w)


def profile():
    g=[(-399,-380),(-378,-389),(-21,38)]
    T=506050
    pos,_,first=trace(set(g),T)
    need(list(first.items())==list(zip(g,[29913,33463,82285])))
    pts=[(-x-y,-x+y) for x,y in pos]
    D,H=zip(*pts)
    figure('three-orbit',301)
    x=lambda d: 56+.412*d
    y=lambda h: 203+.412*h
    label(2,291,'A    The three-cell trajectory',10,ink,'Helvetica-Bold')
    label(428,291,'D = -x - y      H = -x + y',9,grey,'Times-Italic','right')
    box(x(218),y(-110),x(310)-x(218),y(160)-y(-110),cream)
    for d in [218,310]:
        line([(x(d),y(-110)),(x(d),y(160))],gold,.62)
        label(x(d),y(-110)-10,str(d),8,gold,'Helvetica','center')
    label(x(264),y(160)-11,'strip',8,gold,'Helvetica-Bold','center')
    for h in [-80,0,80]:
        line([(x(-68),y(h)),(x(856),y(h))],faint,.45)
        label(x(-68)-5,y(h)-2.7,str(h),8,grey,'Helvetica','right')
    for d in [0,500,800]:
        line([(x(d),y(-110)),(x(d),y(-110)-3)],grey,.45)
        label(x(d),y(-110)-10,str(d),8,grey,'Helvetica','center')
    line([(x(-68),y(-110)),(x(856),y(-110))],grey,.46)
    label(x(856)+8,y(-110)-3,'D',10,grey,'Times-Italic')
    label(x(-68)-8,y(160)-1,'H',10,grey,'Times-Italic')
    # One mark per physical site. Adjacent projection levels have opposite parity.
    path=c.beginPath()
    for d,h in sorted(set(pts)):
        path.rect(x(d)-.242,y(h)-.242,.484,.484)
    c.setFillColor(HexColor(ink));c.drawPath(path,stroke=0,fill=1)
    for tag,idx,off,ty in [('P',29913,20,34),('Q',33463,29,-23),('Z',82285,-4,27)]:
        d,h=pts[idx];u,v=x(d),y(h)
        line([(u,v),(u+off,v+ty)],red,.78)
        pin(u,v,red,2.7)
        label(u+off,v+ty+(3 if ty>0 else -10),tag,10,red,'Times-BoldItalic','center')
    u,v=x(0),y(0)
    line([(u,v),(u-20,v-32)],grey,.7)
    pin(u,v,ink,2.2)
    label(u-21,v-41,'start',8,grey,'Helvetica','center')
    line([(x(d),y(h)) for d,h in pts[504386:]],blue,.66)
    arrow(x(92),y(147),x(92),y(180),blue,1)
    label(x(92)+6,y(178),'104-step tail',8.4,blue,'Helvetica-Bold')
    label(2,125,'B    The same path in time order',10,ink,'Helvetica-Bold')
    label(428,125,'506,050 steps',9,grey,'Helvetica','right')
    u=lambda i:31+382*i/T
    v=lambda d:24+.095*d
    box(u(0),v(218),u(T)-u(0),v(310)-v(218),cream)
    for d in (0,400,800):
        line([(u(0),v(d)),(u(T),v(d))],faint,.48)
        label(u(0)-5,v(d)-2.7,str(d),8,grey,'Helvetica','right')
    label(u(0)-9,111,'D',10,grey,'Times-Italic')
    for d in [218,310]:
        line([(u(0),v(d)),(u(T),v(d))],gold,.46)
    # The vertical range in each bin is exact, the line joins successive bins.
    poly=[]
    for j in range(1880):
        a,b=j*T//1880,(j+1)*T//1880
        low,high=min(D[a:b]),max(D[a:b])
        poly.extend([(u(a),v(low)),(u(a),v(high))] if D[a]<D[b] else [(u(a),v(high)),(u(a),v(low))])
    line(poly,blue,.45)
    for tag,t in zip('PQZ',first.values()):
        pin(u(t),v(D[t]),red,2.4)
        x0,y0=u(t),v(D[t])
        if tag=='Z':
            line([(x0,y0),(x0+10,13.5)],red,.65);label(x0+13,10.5,tag,9,red,'Times-BoldItalic')
        else:
            a=-7 if tag=='P' else 8
            line([(x0,y0),(x0+a,105)],red,.62);label(x0+a,107,tag,9,red,'Times-BoldItalic','center')
    for t,tag in [(0,'0'),(200000,'200,000'),(300000,'300,000'),(400000,'400,000'),(T,'506,050')]:
        label(u(t),3,tag,8,grey,'Helvetica','center')
    label(u(142000),3,'time',8.8,grey,'Times-Italic','center')
    c.save()

def split():
    figure('one-mark',171)
    for h,x in [(125,207),(52,355)]:
        expanded=h==52
        label(2,h+31,'B    Moving the third site' if expanded else 'A    One four-level band',10,ink,'Helvetica-Bold')
        label(2,h+12,'n = 4' if expanded else 'n = 0',9,grey,'Times-Italic')
        end=78+(5 if expanded else 1)*37
        box(78,h-11,end-78,22,cream)
        line([(35,h),(x+58,h)],ink,.68)
        for i in range(6 if expanded else 2):
            y=78+37*i
            line([(y,h-13),(y,h+13)],gold,.65)
            if i<(5 if expanded else 1):
                pin(y+15,h,red if (not expanded or i==1) else white,2.7)
                if expanded and i!=1:
                    c.setStrokeColor(HexColor(gold))
                    c.setLineWidth(.83); c.circle(y+15,h,2.4,stroke=1,fill=0)
        pin(46,h,ink,2.6)
        label(46,h-18,'0',8,ink,'Helvetica','center')
        pin(x-36,h,ink,2.6); pin(x+30,h,ink,2.6)
        label(x-36,h+8,'P',10,ink,'Times-BoldItalic','center')
        label(x+30,h+8,'Q',10,ink,'Times-BoldItalic','center')
        label(130 if expanded else 93,h+15,'Z',10,red,'Times-BoldItalic','center')
        label(78,h-23,'c',9,gold,'Times-Italic','center')
        label(end,h-23,'c + 20' if expanded else 'c + 4',9,gold,'Times-Italic','center')
        arrow(x+50,h,x+59,h,ink)
        label(x+65,h-2,'s',10,ink,'Times-Italic','center')
    arrow(167,98,303,98,blue)
    label(234,106,'move both outer sites by 4v',8.5,blue,'Helvetica','center')
    arrow(96,20,128,20,red)
    arrow(132,20,240,20,blue)
    label(111,6,'i = 1',9,red,'Times-Italic','center')
    label(186,6,'j = 3',9,blue,'Times-Italic','center')
    label(424,6,'n = i + j',10,ink,'Times-Italic','right')
    c.save()


def join():
    figure('two-cut',166)
    label(1,155,'One copy',10,ink,'Helvetica-Bold')
    label(1,72,'Two copies',10,ink,'Helvetica-Bold')
    x=87
    def slab(y,parts):
        z=x
        for name,width,col,lc in parts:
            box(z,y,width,22,col)
            label(z+width/2,y+8,name,9.3,lc,'Helvetica-Bold','center')
            z+=width
    slab(110,[('Left',90,pale,blue),('Strip',68,cream,gold),('Right',90,'#dce7f0',ink)])
    slab(27,[('Left',90,pale,blue),('Strip',68,cream,gold),('Strip',68,cream,gold),('Right',90,'#dce7f0',ink)])
    for z in [177,245]:
        line([(z,107),(z,136)],grey,.66)
    label(177,141,'b',10,grey,'Times-Italic','center')
    label(245,141,'b + 4q',10,grey,'Times-Italic','center')
    for z in [177,245,313]:
        line([(z,24),(z,53)],grey,.66)
    for z in [211,290]:
        arrow(z+3,103,z+68,57,ink)
    for z in [87,211]:
        arrow(z,103,z,57,blue)
    label(140,81,'keep',9,blue,'Helvetica-Bold','center')
    label(363,81,'shift',9,ink,'Helvetica-Bold','center')
    label(341,117,'width 4q',8.3,grey)
    label(1,2,'Time in the strip',8.8,grey,'Helvetica')
    label(211,2,'L visits',9.2,gold,'Helvetica-Bold','center')
    label(279,2,'L visits',9.2,gold,'Helvetica-Bold','center')
    c.save()


if __name__=='__main__':
    profile()
    split()
    join()
