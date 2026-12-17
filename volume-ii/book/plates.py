"""Vector plates for Volume II. Run from any directory with ReportLab.
The cover and all six part openings use exactly the same measured walk.
"""
from pathlib import Path
from collections import Counter
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import math, os, sys
from cover_check import S,TIMES,data

ROOT=Path(__file__).resolve().parent
FIG=ROOT/"fig"
FIG.mkdir(exist_ok=True)
FONTS=Path(os.environ.get("LH_FONTS",r"C:\Windows\Fonts"))
for name,file in [("Min","simsun.ttc"),("Hei","msyh.ttc"),("Bold","msyhbd.ttc"),
                  ("Geo","georgia.ttf"),("Sans","calibri.ttf"),("N","consola.ttf")]:
    pdfmetrics.registerFont(TTFont(name,str(FONTS/file),subfontIndex=0))
ink="#102c3b"
deep="#091e2b"
night="#071b28"
sea="#006b68"
sky="#91d9ce"
sand="#f9eed7"
gold="#f2be68"
red="#ab401f"
slate="#3f5b66"
mist="#e0eee9"
faint="#cadaD9"
ochre="#8e5019"


def chart(id,w,h):
    global c
    c=Canvas(str(FIG/(id+".pdf")),pagesize=(w,h),invariant=True,pageCompression=1)
    c.setTitle(id.replace("-"," ").title())
    c.setAuthor("Qunxing")
    c.setLineCap(1)
    c.setLineJoin(1)


def box(x,y,w,h,col):
    c.setFillColor(HexColor(col))
    c.rect(x,y,w,h,stroke=0,fill=1)


def label(x,y,t,size=10,col=ink,font="Sans",align="left",tracking=0,weight=0):
    val=str(t)
    length=pdfmetrics.stringWidth(val,font,size)+tracking*max(len(val)-1,0)
    if align=="right":x-=length
    if align=="center":x-=length/2
    c.saveState()
    b=c.beginText(x,y)
    b.setFont(font,size)
    b.setCharSpace(tracking)
    b.setFillColor(HexColor(col))
    if weight:
        c.setLineWidth(weight)
        b.setStrokeColor(HexColor(col))
        b.setTextRenderMode(2)
    b.textOut(val)
    c.drawText(b)
    c.restoreState()


def line(points,col=ink,w=.7,dash=()):
    c.setLineWidth(w)
    c.setStrokeColor(HexColor(col))
    c.setDash(list(dash))
    p=c.beginPath()
    p.moveTo(*points[0])
    for z in points[1:]:p.lineTo(*z)
    c.drawPath(p)
    c.setDash([])


def dot(x,y,r=2.4,fill=sea,stroke=None,width=.75):
    if fill:c.setFillColor(HexColor(fill))
    if stroke:c.setStrokeColor(HexColor(stroke)); c.setLineWidth(width)
    c.circle(x,y,r,fill=bool(fill),stroke=bool(stroke))


def cross(x,y,r=2,col=ink,w=.45):
    line([(x-r,y),(x+r,y)],col,w)
    line([(x,y-r),(x,y+r)],col,w)


def tracks(p,project,scale,theme):
    # Each visited cell appears once. Repeated visits darken the opening
    # plates. On the cover, black cells carry a warm accent.
    if theme=='dark':
        palette=['#247374','#41948c','#5fb0a3','#83c5ab','#f2c577','#ffdf99']
    else:
        palette=['#88aaa9','#569494','#277777','#09645f','#124b52','#0b3345']
    counts=Counter(p)
    def tone(z,n):
        if theme=='dark':
            if (n%2)^(z in S):return 4+int(n>4)
            return min(3,(n-1)//4)
        return min(5,n//3)
    for k in range(len(palette)):
        col=palette[k]
        path=c.beginPath()
        for z,n in counts.items():
            if tone(z,n)!=k:continue
            x,y=project(z)
            u=scale*.92
            path.rect(x-u/2,y-u/2,u,u)
        c.setFillColor(HexColor(col))
        c.drawPath(path,fill=1,stroke=0)


def cover():
    width=198*mm
    h=276*mm
    chart("cover",width,h)
    box(0,0,width,h,night)
    label(44,h-44,"L A N G T O N ’ S   A N T   A N D   T H E   H I G H W A Y",9.6,sky,"Sans")
    label(width-44,h-44,"VOLUME  II",10.2,sky,"Sans","right",1.4)
    line([(44,h-59),(width-44,h-59)],"#426166",.6)
    label(41,h-123,"兰顿蚂蚁的",34.7,sand,"Min",tracking=3.1,weight=.42)
    label(38,h-203,"高速公路",64.2,sand,"Min",tracking=6.7,weight=.76)
    label(width-44,h-195,"II",104,gold,"Geo","right",-2.8)
    label(width-43,h-241,"第二卷",13,gold,"Hei","right",4.5)
    label(44,h-242,"三个黑格与一条无限的路",16.9,gold,"Hei",tracking=2.45)
    unit=1.779
    def xy(z):return 230+unit*z[0],410+unit*z[1]
    for x in range(-100,171,20):
        for y in range(-170,35,20):
            u,v=xy((x,y))
            cross(u,v,1.35,"#21404a",.48)
    tracks(path[:-1],xy,unit,"dark")
    x,y=xy((0,0))
    dot(x,y,3.4,night,sand,.95)
    dot(x,y,1.16,sand)
    for i,(z,off) in enumerate(zip(S,[(43,-1),(-58,21),(-52,41)])):
        x,y=xy(z)
        a,b=off
        target=x+a,y+b
        line([(x,y),target,(x+a+(1 if a>0 else -1)*37,y+b)],gold,.65)
        dot(x,y,6.05,night,gold,1.25)
        box(x-2.25,y-2.25,4.5,4.5,gold)
        label(x+a,y+b+5,f"{first[z]:,}".replace(","," "),10.1,gold,"N","left" if a>0 else "right")
    line([(44,72),(width-44,72)],"#426166",.6)
    label(44,40,"群星",14.5,sand,"Min",tracking=3,weight=.21)
    label(98,40,"著",10.4,sand,"Hei")
    label(width-44,40,"二〇二六年十二月",9.8,sky,"Hei","right",1.55)
    c.save()


def part(i,t):
    w,h=430,241
    chart("part"+str(i),w,h)
    points=path[:t+1]
    xs,ys=zip(*points)
    sx,sy=min(xs),min(ys)
    rx,ry=max(xs)-sx,max(ys)-sy
    unit=min((w-28)/(rx+1),(h-29)/(ry+1),4.2)
    ox=(w-unit*rx)/2-sx*unit
    oy=(h-unit*ry)/2-sy*unit
    def xy(q):return ox+unit*q[0],oy+unit*q[1]
    for a in range(math.ceil(-ox/(unit*20)),math.ceil((w-ox)/(unit*20))):
        for b in range(math.ceil(-oy/(unit*20)),math.ceil((h-oy)/(unit*20))):
            x,y=xy((a*20,b*20))
            cross(x,y,1.36,"#bedaD8",.4)
    tracks(points[:-1],xy,unit,"light")
    for z in S:
        if first[z]>t:continue
        x,y=xy(z)
        dot(x,y,3.9,"#fff9e7",ochre,.8)
        box(x-1.9,y-1.9,3.8,3.8,ochre)
    dot(*xy((0,0)),3.1,"#ffffff",ink,.8)
    dot(*xy((0,0)),1.15,ink)
    x,y=xy(points[-1])
    dot(x,y,6.4,None,'#ffffff',2.3)
    dot(x,y,6.4,None,red,1.12)
    a,b=xy(path[t-1])
    dx,dy=(x-a)/unit,(y-b)/unit
    for u in [1,-1]:
        v=[(x+9*dx-u*2.5*dy,y+9*dy+u*2.5*dx),(x+12*dx,y+12*dy)]
        line(v,'#ffffff',2.1)
        line(v,red,1.1)
    c.save()


if __name__=="__main__":
    path,word,first,W=data()
    cover()
    for i,t in enumerate(TIMES):
        part(i+1,t)
