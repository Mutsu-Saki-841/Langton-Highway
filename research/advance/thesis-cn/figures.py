"""Typeset vector figures from integer data. Regeneration requires ReportLab."""
from pathlib import Path
import reportlab
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
from witness import trace
from collections import Counter
from csv import DictReader

PAPER=Path(__file__).resolve().parent
FONTS=Path(reportlab.__file__).resolve().parent/'fonts'
for font,file in [('Regular','Vera.ttf'),('Bold','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(font,str(FONTS/file)))

pdfmetrics.registerFont(TTFont('CN','C:/Windows/Fonts/msyh.ttc'))
pdfmetrics.registerFont(TTFont('CNBold','C:/Windows/Fonts/msyhbd.ttc'))
INK='#132c3f';TEAL='#00786d';RED='#bd452a';MUTED='#485e6a';GREY='#d3dee0';PALE='#e6f3ef'
def start(name,w,h):
    global c
    c=canvas.Canvas(str(PAPER/(name+'.pdf')),pagesize=(w,h),invariant=1)
    c.setTitle(name)
    c.setCreator('Translated patches / reproducible figure')
    c.setLineCap(1);c.setLineJoin(1)

def text(x,y,s,size=8,col=INK,bold=False,at='left'):
    if any(ord(t)>127 for t in str(s)):
        c.setFont('CNBold' if bold else 'CN',size*1.12)
    else: c.setFont('Bold' if bold else 'Regular',size)
    c.setFillColor(HexColor(col))
    {'center':c.drawCentredString,'left':c.drawString,'right':c.drawRightString}[at](x,y,str(s))

def line(x,y,x1,y1,clr=GREY,w=.65):
    c.setStrokeColor(HexColor(clr));c.setLineWidth(w);c.line(x,y,x1,y1)

def mark(x,y,r,col):
    c.setFillColor(HexColor(col));c.circle(x,y,r,stroke=0,fill=1)

def box(x,y,w,h,fill):
    c.setFillColor(HexColor(fill));c.rect(x,y,w,h,stroke=0,fill=1)

def seeds():
    start('patches',466,102)
    for i,(mask,note,colour) in enumerate([(0x1176,'七格，共边连通',TEAL),
            (0x1437,'七格，三个连通分量',INK),(0x9602,'五格，四个连通分量',INK),
            (0x4238,'五格，步幅为十',RED)]):
        x=58.25+116.5*i
        w=3 if i<=1 else 4
        left=x-w*15/2
        if i:line(116.5*i,5,116.5*i,98)
        for j in range(w):
            for k in range(4):
                xx=left+j*15;yy=36+k*15
                box(xx,yy,15,15,'#b5c4c9')
                box(xx+.55,yy+.55,13.9,13.9,colour if (mask>>(j+4*k))&1 else '#ffffff')
        c.setStrokeColor(HexColor('#b5c4c9'));c.setLineWidth(.7)
        c.rect(left,36,w*15,60,stroke=1,fill=0)
        text(x,20,'0x%04X'%mask,9,colour,True,'center')
        text(x,6,note,7.6,MUTED,False,'center')
    c.save()

def seam():
    start('cut',466,185)
    _,walk,_=trace(0x1176,-42,-15,22874)
    def x(h):return 6+(h+36)*1.29
    def y(a):return 13+(a+65)*1.29
    text(5,173,'（a）旋转坐标系下的有限轨迹',8.1,INK,True)
    text(216,173,'（b）两条切线上的穿越记录',8.1,INK,True)
    box(x(22),12,x(26)-x(22),151,'#e6c6b7')
    edges=Counter()
    for (u,v,_),(a,b,_) in zip(walk,walk[1:]):
        edges[tuple(sorted(((-u-v,u-v),(-a-b,a-b))))]+=1
    for ((ha,aa),(hb,ab)),count in sorted(edges.items(),key=lambda e:e[1]):
        line(x(ha),y(aa),x(hb),y(ab),('#8194a3' if count==1 else INK),.36)
    for h in [22,26]:
        line(x(h),12,x(h),162,RED,1.05)
    mark(x(0),y(0),2.8,TEAL)
    line(x(0)+2,y(0)+2,65,137,TEAL)
    text(63,140,'起点',7,TEAL,True,'center')
    for j in range(16):
        if (0x1176>>j)&1:
            a,b=-42+j%4,-15+j//4
            mark(x(-a-b),y(a-b),1.23,RED)
    line(x(58),y(-28),153,20,RED)
    text(156,17,'初始图形',7,RED,True)
    text(x(24),2,'22    26',7,RED,True,'center')
    text(x(93),2,'h',7.2,INK,True,'right')
    def crossings(cut):
        return [(a-b,d) for (x0,y0,_),(a,b,d) in zip(walk,walk[1:]) if max(-x0-y0,-a-b)==cut]
    series=crossings(22)
    assert series==crossings(26) and len(series)==60
    px=lambda i:245+(i-1)*3.55
    py=lambda a:70+4.8*(a+33)
    for r in (-33,-28,-23,-18):
        line(241,py(r),459,py(r))
        text(236,py(r)-2.3,r,7,MUTED,False,'right')
    for i in (1,10,20,30,40,50,60):
        text(px(i),11,i,7,MUTED,False,'center')
    for i,(a,d) in enumerate(series,1):
        if i>1:line(px(i-1),py(series[i-2][0]),px(i),py(a),TEAL,1)
        mark(px(i),py(a),1.29,TEAL)
        box(px(i)-1.29,29+6*(3-d),2.58,4.4,RED)
    for d in range(4):text(236,28.6+6*(3-d),'北东南西'[d],5.2,MUTED,True,'right')
    text(218,155,'到达点横向坐标 x − y',7.1,TEAL,True)
    text(218,57,'到达时朝向',7,RED,True)
    text(350,2.5,'各切线上的穿越序号',7.05,MUTED,False,'center')
    c.save()

def waves():
    start('residues',466,156)
    onset=[142388,125481,141339,128776,125320,143616,137776,149312,138972,180588]
    defect=[61814,52277,61029,53682,51532,61079,58322,64484,58188,81873]
    for off,table,t0,t1,step,name,cl in [
        (0,onset,120000,220000,6912,'永久入轨时间 E',TEAL),
        (242,defect,50000,90000,1324,'十位窗口缺陷数',RED)]:
        text(off+1,144,name,8.4,INK,True)
        
        px=lambda n:off+29+3.19*n
        py=lambda z:24+106*(z-t0)/(t1-t0)
        for m in range(5):
            t=t0+(t1-t0)*m//4
            line(off+26,py(t),off+221,py(t))
            text(off+22,py(t)-2.1,str(t//1000)+'k',7,MUTED,False,'right')
        for j,u in enumerate(table):
            line(px(j),py(u),px(j+50),py(u+5*step),cl if j==9 else '#9aadb5',1.2 if j==9 else .55)
            for k in range(6):
                mark(px(j+10*k),py(u+step*k),2 if j==9 else 1.25,cl if j==9 else INK)
        for n in range(0,61,10):
            text(px(n),12,n,6.9,MUTED,False,'center')
        text(off+120,2.4,'平移序号 n',7.1,MUTED,False,'center')
    c.save()

def frozen():
    start('frozen',466,175)
    _,_,ink=trace(0x1176,-42,-15,22874)
    block={(a-b,-a-b) for a,b in ink if 22<=-a-b<26}
    _,_,end=trace(0x1176,-144-10,-117-10,34094+5*220)
    actual={(a-b,-a-b) for a,b in end if 22<=-a-b<46}
    assert {(r,j+4*i) for r,j in block for i in range(6)}==actual
    text(2,164,'（a）连续六条带中最终保留的黑格',8.1,INK,True)
    text(278,164,'（b）单条带内的分层计数',8.1,INK,True)
    scale=7.6
    for i in range(6):
        for h in range(4):
            for r in range(-34,-17):
                if (r+h)%2:continue
                xx=38+(4*i+h)*scale
                yy=23+(r+34)*scale
                size=scale-.32
                t=c.beginPath()
                t.moveTo(xx-size,yy);t.lineTo(xx,yy+size)
                t.lineTo(xx+size,yy);t.lineTo(xx,yy-size);t.close()
                cl=(TEAL if i%2==0 else INK) if (r,22+h) in block else '#e4eaeb'
                c.setFillColor(HexColor(cl));c.drawPath(t,fill=1,stroke=0)
        text(38+(4*i+1.5)*scale,4,'i = '+str(i),7,TEAL if i%2==0 else INK,True,'center')
    for r in range(-34,-17,4):
        text(25,23+(r+34)*scale-2.1,r,6.9,MUTED,False,'right')
    text(1,151,'x - y',6.8,MUTED,True)
    for n,row in enumerate([('层号','读取','十位缺陷','黑格'),
         (22,66,14,6),(23,61,16,5),(24,44,10,8),(25,49,7,5),('合计',220,47,24)]):
        for j,(x,z) in enumerate(zip([280,359,410,455],row)):
            text(x,140-20*n,z,7.9,TEAL if n==5 else INK,n in (0,5),'right' if j else 'left')
    line(279,133,456,133);line(279,53,456,53)
    text(280,16,'层号取自编号为 0 的条带',7.4,MUTED)
    c.save()

def asymptotes():
    """Limiting slopes, computed from the checked two-cycle spectrum."""
    start('scaling',466,118)
    with (PAPER.parents[1]/'data'/'spectrum.csv').open() as f:
        slope=[int(r['wave2752'])/20 for r in DictReader(f)]
    assert slope[-1]==137.6 and slope[9]==66.2
    for j in (0,1):
        o=j*239
        text(o+1,108,('（a）固定窗口长度时的极限','（b）窗口随半径增长时的极限')[j],8.4,INK,True)
        x=lambda value:o+33+184*value/(50,80)[j]
        y=lambda value:24+72*value/(150,365)[j]
        for h in ([0,66.2,137.6],[0,137.6,345.6])[j]:
            line(x(0),y(h),x([50,80][j]),y(h))
            text(o+28,y(h)-2.5,h,7.0,MUTED,False,'right')
        for t in ([0,5,10,20,30,40,45,50],[0,20,40,52,60,80])[j]:
            text(x(t),13,t,6.9,MUTED,False,'center')
        if j==0:
            for m in range(1,51):
                z=slope[min(m,45)-1]
                mark(x(m),y(z),1.37,TEAL)
            line(x(10),y(0)+2,x(10),y(66.2)-3,'#91a6ae',.55)
        else:
            line(x(52),y(0)+2,x(52),y(345.6)-2,'#91a6ae',.55)
            line(x(0),y(137.6),x(52),y(345.6),RED,1.5)
            line(x(52),y(345.6),x(80),y(345.6),RED,1.5)
            mark(x(52),y(345.6),2,RED)
            mark(x(0),y(137.6),2,RED); mark(x(0),y(137.6),1.18,'#ffffff')
        text(o+125,2.6,('窗口长度 r','窗口与半径之比 r / R')[j],7,MUTED,False,'center')
    c.save()

def records():
    start('thresholds',466,118)
    with (PAPER.parents[1]/'data'/'radius.csv').open() as f:
        lines=[tuple(int(r[k]) for k in ('radius','delay','E')) for r in DictReader(f) if int(r['k'])<10]
    for j in [0,1]:
        off=j*239
        text(off+1,108,('（a）永久入轨时间','（b）十位窗口缺陷数')[j],8.2,INK,True)
        lo,hi=(800,930) if not j else (1500,1620)
        y0,y1=(393000,445000) if not j else (168500,178000)
        x=lambda r:off+30+190*(r-lo)/(hi-lo)
        y=lambda z:24+72*(z-y0)/(y1-y0)
        for z in ([400000,420000,440000],[169000,173000,177000])[j]:
            line(x(lo),y(z),x(hi),y(z))
            text(off+26,y(z)-2.5,str(z//1000)+'k',7,MUTED,False,'right')
        for r in ([800,824,844,864,884,904,924],[1500,1524,1544,1564,1584,1604])[j]:
            text(x(r),13,r,6.9,MUTED,False,'center')
        for which in [0,1]:
            last=None
            for r in range(lo,hi+1):
                if which:
                    z=[180588,81873][j]+[6912,1324][j]*((r-164)//20)
                else:
                    z=173750 if j else max(b+c*((r-t)//2) for t,c,b in lines if t<=r)
                if last is not None:
                    col=RED if which else TEAL
                    line(x(r-1),y(last),x(r),y(last),col,1.22)
                    if z!=last:line(x(r),y(last),x(r),y(z),col,1.22)
                last=z
                if r==(864,1564)[j] and which: mark(x(r),y(z),2.25,col)
        text(off+126,2.6,'锚点半径 R',7,MUTED,False,'center')
    c.save()

if __name__=='__main__':
    seeds();seam();waves();frozen();records();asymptotes()
def blank():
    start("blank",466,201)
    bits,walk,_=trace(0,0,0,9977+104*19)
    text(2,188,'（a）全白初态的暂态与随后 19 个周期',8.5,INK,True)
    text(248,188,'（b）相邻两块的平移关系',8.5,INK,True)
    line(235,1,235,198)
    def path(seg,X,Y,color,width):
        edges={tuple(sorted((p[:2],q[:2]))) for p,q in zip(seg,seg[1:])}
        for (x,y),(u,v) in sorted(edges):
            line(X(x),Y(y),X(u),Y(v),color,width)
    x=lambda a:146+2.42*a
    y=lambda a:118+2.42*a
    path(walk[:9978],x,y,'#8296a4',.51)
    path(walk[9977:],x,y,TEAL,.65)
    mark(x(0),y(0),2.7,RED)
    line(x(0),y(0),178,66,RED)
    text(179,58,'原点',8,RED)
    text(12,161,'入轨位置',8,TEAL)
    line(57,161,x(-15),y(10),TEAL)
    mark(x(-15),y(10),2,TEAL)
    text(22,18,'每 104 步向西、向南各移两格',8,TEAL)
    x=lambda a:280+(a+21)*14
    y=lambda a:22+14*a
    for a in range(-21,-13):line(x(a),y(0),x(a),y(10),'#d5dbdf',.44)
    for a in range(0,11):line(x(-21),y(a),x(-14),y(a),'#d5dbdf',.44)
    path(walk[9977:10082],x,y,TEAL,2.8)
    path(walk[10081:10186],x,y,RED,1.04)
    for t,s,col in [(9977,'9977',TEAL),(10081,'10081',RED),(10185,'10185',INK)]:
        u,v,_=walk[t]
        mark(x(u),y(v),2.8,col)
        line(x(u),y(v),396,y(v)+6,col,.7)
        text(400,y(v)+3,'t = '+s,8,col)
    line(389,61,401,61,TEAL,2.8)
    line(389,44,401,44,RED,1.04)
    text(406,58,'第一块',7.8,INK)
    text(406,41,'第二块',7.8,INK)
    c.save()
if __name__=='__main__':blank()
