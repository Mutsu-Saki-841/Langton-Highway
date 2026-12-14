"""Bilingual vector figures for the second research bundle.
From the project root use python -B advance/paper/figures.py
ReportLab is needed only for regeneration. The PDFs are shipped.
"""
from pathlib import Path
import sys, math
from collections import Counter
import reportlab
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
HERE=Path(__file__).resolve().parent
CN=HERE.parent/'thesis-cn'
sys.path[:0]=[str(HERE.parent/k) for k in ('entry','joint','global')]
from entry import extremizer,template,replay,R as R24,B as B11,W,maximum,minimum
from solve import growing
from query import Table,A
FONTS=Path(reportlab.__file__).resolve().parent/'fonts'
for font,file in [('Regular','Vera.ttf'),('Bold','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(font,str(FONTS/file)))
if Path('C:/Windows/Fonts/msyh.ttc').exists():
    pdfmetrics.registerFont(TTFont('CN','C:/Windows/Fonts/msyh.ttc'))
    pdfmetrics.registerFont(TTFont('CNBold','C:/Windows/Fonts/msyhbd.ttc'))
INK='#142D40';TEAL='#00796F';RUST='#B04427';BLUE='#37508C';GOLD='#B67819'
MUTED='#435C6C';GREY='#CCD9DD';GHOST='#EEF3F4';PALE='#E1F2ED';PINK='#F9E8D8';WHITE='#FFFFFF'
OUT=None
def lang(en,zh):
    return zh if OUT==CN else en
def start(name,w,h):
    global c
    c=canvas.Canvas(str(OUT/(name+'.pdf')),pagesize=(w,h),invariant=1)
    c.setTitle(name)
    c.setCreator('Langton / integer certificates / second edition')
    c.setLineCap(1)
    c.setLineJoin(1)
def text(x,y,s,size=8,col=INK,bold=False,at='left'):
    if any(ord(t)>500 for t in str(s)):
        c.setFont('CNBold' if bold else 'CN',size*1.08)
    else:c.setFont('Bold' if bold else 'Regular',size)
    c.setFillColor(HexColor(col))
    {'center':c.drawCentredString,'left':c.drawString,'right':c.drawRightString}[at](x,y,str(s))
def line(x,y,x1,y1,clr=GREY,w=.65):
    c.setStrokeColor(HexColor(clr));c.setLineWidth(w);c.line(x,y,x1,y1)
def mark(x,y,r,col):
    c.setFillColor(HexColor(col));c.circle(x,y,r,stroke=0,fill=1)
def box(x,y,w,h,fill):
    c.setFillColor(HexColor(fill));c.rect(x,y,w,h,stroke=0,fill=1)
def path(points,col,width=1.1):
    p=c.beginPath();p.moveTo(*points[0])
    for pt in points[1:]:p.lineTo(*pt)
    c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.drawPath(p)
def node(x,y,r,col=INK):
    mark(x,y,r+1.1,WHITE);mark(x,y,r,col)
def labeled(x,y,t,clr,fs=8):
    line(x,y+2.6,x+12,y+2.6,clr,2);text(x+17,y,t,fs,clr)
def first():
    start('entry',506,180)
    for i,(mid,m) in enumerate(zip((70,218,401),(11,12,17))):
        ink=extremizer(m)
        p,n=template(m)
        s=p+R24*n+B11
        z,*_,log=replay(s+W)
        seen=[(x,y) for x,y,*_ in log]+[z[:2]]
        x0=min(x for x,y in seen);x1=max(x for x,y in seen)
        y0=min(y for x,y in seen);y1=max(y for x,y in seen)
        assert y1-y0==8
        size=13.2
        left=mid-(x1-x0+1)*size/2
        u=lambda x:left+(x-x0+.5)*size
        v=lambda y:31+(y-y0+.5)*size
        for j in range(x0,x1+2):line(u(j-.5),31,u(j-.5),v(y1+.5),GREY,.45)
        for j in range(y0,y1+2):line(left,v(j-.5),u(x1+.5),v(j-.5),GREY,.45)
        for x,y in ink:box(u(x)-5.8,v(y)-5.8,11.6,11.6,INK)
        pl=[(u(x),v(y)) for x,y in seen]
        for a,col,w in [(pl[:len(s)+1],RUST,1.85),(pl[len(s):],TEAL,1.25)]:
            path(a,WHITE,w+1);path(a,col,w)
        node(*pl[0],3.2,RUST)
        node(*pl[len(s)],3.2,TEAL)
        mark(*pl[len(s)],1.3,WHITE)
        text(mid,162,'m = '+str(m)+'      E = '+str(maximum(m)),10,INK,True,'center')
    line(143,28,143,171);line(291,28,291,171)
    box(28,6,7.3,7.3,INK)
    text(41,6,lang('initial black cells','初始黑格'),8.4)
    labeled(179,6,lang('before entry','永久入轨前'),RUST,8.4)
    labeled(321,6,lang('first full period from entry','入轨后的首个完整周期'),TEAL,8.4)
    c.save()
def sharp():
    start('conversion',506,177)
    def fun(r):
        if r<=20:return r-13
        if r==21:return 9
        if r<=38:return r-11
        if r<=174:return 28
        if r<=178:return (r+106)/10
        return (r-8)/6
    text(1,163,lang('A   Best multiplier for the total count','A   缺陷总数的最优系数'),9.5,INK,True)
    text(287,163,lang('B   The four transition lengths','B   四个过渡长度'),9.5,INK,True)
    x=lambda r:20+(r-14)*239/216
    y=lambda z:23+z*3.35
    for z in (0,10,20,28,36):
        line(x(14),y(z),x(230),y(z))
        text(16,y(z)-2.7,z,7.4,MUTED,False,'right')
    for r in (14,39,100,174,230):
        line(x(r),23,x(r),20,MUTED)
        text(x(r),9,r,7.5,MUTED,False,'center')
    path([(x(r),y(fun(r))) for r in range(14,231)],TEAL,1.9)
    for r in (14,21,39,174,179,230):mark(x(r),y(fun(r)),2.1,TEAL)
    text(x(98),y(28)+6,'28',8.7,TEAL,True,'center')
    text(x(125),y(14),'(r - 8) / 6',8.7,TEAL,False,'center')
    line(x(155),y(14)+4,x(202),y(fun(202))-3,TEAL,.7)
    line(276,4,276,170)
    x=lambda r:314+22.8*(r-173)
    y=lambda z:24+(z-27.8)*111
    box(x(174.5),24,x(178.5)-x(174.5),113,PINK)
    for z in (27.8,28,28.2,28.4,28.6,28.8):
        line(x(173),y(z),x(181),y(z),GREY)
        text(310,y(z)-2.5,'%.1f'%z,7.3,MUTED,False,'right')
    for r in range(173,182):
        text(x(r),9,r,7.4,MUTED,False,'center')
    c.saveState()
    rect=c.beginPath();rect.rect(314,23,184,116);c.clipPath(rect,stroke=0)
    c.setDash(3,2)
    for func,col in [(lambda r:28,INK),(lambda r:(r+106)/10,RUST),(lambda r:(r-8)/6,TEAL)]:
        line(x(173),y(func(173)),x(181),y(func(181)),col,.9)
    c.restoreState()
    for r in range(173,182):node(x(r),y(fun(r)),2.5,INK if r<=174 else RUST if r<=178 else TEAL)
    text(x(176),128,'(r + 106) / 10',8.2,RUST,True,'center')
    c.save()
def tree():
    start('ordertree',506,156)
    text(1,141,lang('A   Merged crossing times','A   两条切线的穿越次序'),9.4,INK,True)
    text(330,141,lang('B   Ordered tree','B   对应的有序根树'),9.4,INK,True)
    line(310,4,310,148)
    merged='A'+''.join(letter*2 for letter in 'AABABB')+'B'
    X=lambda i:16+20.6*i
    h=0;rank=Counter();v=[(X(-.5),82)]
    for i,b in enumerate(merged):
        col=TEAL if b=='A' else RUST
        h+=1 if b=='A' else -1
        rank[b]+=1
        v.append((X(i+.5),82+h*8))
        text(X(i),62,b+str(rank[b]),8.4,col,True,'center')
    line(X(-.5),82,X(13.5),82,MUTED,.8)
    path(v,INK,1.6)
    for j in range(7):
        a=j*2
        line(X(a),55,X(a+1),55,INK,1.15)
        for t in (a,a+1):line(X(t),55,X(t),58,INK,1)
    for j,b in enumerate('AABABB'):
        x=X(1.5+2*j)
        line(x-10,41,x+10,41,TEAL if b=='A' else RUST,.9)
        text(x,28,b,9,TEAL if b=='A' else RUST,True,'center')
    text(150,5,lang('Each underlined pair is one excursion.','相邻的两个下划线端点组成一次带内游程。'),8,MUTED,False,'center')
    pos=[(405,116),(367,76),(450,76),(367,36)]
    for j,k in [(0,1),(0,2),(1,3)]:line(*pos[j],*pos[k],TEAL,1.55)
    for j,(x,y) in enumerate(pos):
        mark(x,y,10,TEAL if j!=3 else RUST)
        text(x,y-3,j,9,WHITE,True,'center')
    for j,y in enumerate((116,76,36)):text(498,y-3,j,8.1,MUTED,False,'right')
    text(401,5,lang('Depth sequence  0 1 2 1 0 1 0','深度序列  0 1 2 1 0 1 0'),8,MUTED,False,'center')
    c.save()
def four():
    start('four',506,135)
    for i,(m,x) in enumerate([(0x4504,-63),(0x8a09,-64),(0x8a18,-64),(0x8a19,-64)]):
        mid=63.25+126.5*i;left=mid-40;low=28
        for j in range(5):
            line(left,low+20*j,left+80,low+20*j,GREY,.65)
            line(left+20*j,low,left+20*j,low+80,GREY,.65)
        for j in range(16):
            if m>>j&1:
                a=x+j%4+64;b=j//4
                box(left+20*a+1,low+20*b+1,18,18,RUST if a==0 else INK)
        text(mid,118,'0x%04X'%m,10,INK,True,'center')
        text(mid,9,'(%d, -37)'%x,9,MUTED,False,'center')
    c.save()
def switches():
    start('switch',506,213)
    B=630000;R=1000000
    gs=list(growing(HERE.parent/'joint/data/positive.csv'))
    s=next(g for g in gs if g.m==0x6e3e)
    opts=[next(g for g in gs if g.m==0x4238 and g.x==t) for t in (-152,-154)]
    def gap(g,r):
        u=g.score(r,g.end(B,R)) if g else 6*r+149078
        return (u-s.score(r,s.end(B,R)))/1000
    assert gap(opts[1],10926771)==0 and gap(None,11577216)==.001
    l,r=10000000,11700000
    x=lambda a:37+459*(a-l)/(r-l)
    y=lambda b:119+.104*b
    text(0,200,lang('Lead over the short placement, in thousands of defects','相对短分支的缺陷数差值（千次）'),9.3,INK,True)
    text(502,200,'B = 630,000     R = 1,000,000',8.6,MUTED,False,'right')
    for u in (-400,-200,0,200,400,600):
        line(37,y(u),496,y(u),INK if u==0 else GREY,.75)
        text(32,y(u)-2.9,str(u),8,MUTED,False,'right')
    limits=[l,10175669,10362748,10926771,11577216,r]
    clr=[TEAL,GOLD,RUST,TEAL,BLUE]
    for i,label in enumerate(('S','L3','L4','S','O')):
        left=x(limits[i]);w=x(limits[i+1])-left
        box(left,30,w-.5,17,clr[i]);text(left+.5*w,35,label,8.8,WHITE,True,'center')
        if i:
            c.setDash(1.8,2.4);line(left,50,left,181,GREY,.8);c.setDash()
    c.saveState()
    rect=c.beginPath();rect.rect(37,54,460,131);c.clipPath(rect,stroke=0)
    for g,col,lo,hi in [(opts[0],GOLD,l,10362748),(opts[1],RUST,10362748,r),(None,BLUE,l,r)]:
        pts=[lo,hi]
        if g:pts.extend(t+1040*g.end(B,R)+1 for t in g.mobile if lo<t+1040*g.end(B,R)+1<hi)
        path([(x(z),y(gap(g,z))) for z in sorted(pts)],col,1.8)
    line(37,y(0),496,y(0),TEAL,1.6)
    c.restoreState()
    node(x(10926771),y(0),2.8,RUST)
    text(x(10926771)+5,y(0)+8,lang('tie','并列'),8.4,RUST,True)
    for j in [10,10.2,10.4,10.6,10.8,11,11.2,11.4,11.6]:
        text(x(round(j*1e6)),17,'%.1f'%j,7.8,MUTED,False,'center')
    text(268,3,lang('Window length r in millions','窗口长度 r（百万步）'),8.4,INK,False,'center')
    c.save()
def budget():
    start('budget',506,167)
    t=Table()
    text(3,154,lang('A   Last obstruction at budget 280','A   十位窗口的最后一次反超'),9.3,INK,True)
    text(280,154,lang('B   A late reversal at length 55,981','B   长度 55,981 的短暂逆转'),9.3,INK,True)
    line(259,5,259,161)
    for col,lo,hi,r,scale,levels in [(0,266,292,10,.136,[-400,-200,0,200,400]),(1,3818,3829,55981,.075,[-1000,-500,0,500])]:
        x=lambda b:37+col*261+202*(b-lo)/(hi-lo)
        if col:x=lambda b:304+188*(b-lo)/(hi-lo)
        y=lambda u:(82 if not col else 98)+scale*u
        for u in levels:
            line(x(lo),y(u),x(hi),y(u),INK if u==0 else GREY,.6)
            text(x(lo)-4,y(u)-2.5,u,7.1,MUTED,False,'right')
        for b in range(lo,hi+1):
            gap=t.residual(b,r)[0]-A(b,r)
            xp=x(b)
            yp=y(gap)
            if 18<=yp<=145:
                line(xp,y(0),xp,yp,RUST if gap>=0 else TEAL,1)
                mark(xp,yp,2.1,RUST if gap>=0 else TEAL)
            elif col:
                assert gap<-65000
                line(xp,y(0),xp,27,TEAL,.9)
                path([(xp-2.4,31),(xp,27),(xp+2.4,31)],TEAL,1)
                if b==3818:
                    text(xp-2,127,lang('below -65,000','低于 -65,000'),7.4,TEAL,True)
            if b in ([266,272,276,280,286,292] if not col else [3818,3823,3826,3829]):
                text(xp,9,str(b),7.6,MUTED,False,'center')
            if b in (280,3823):
                assert gap==4
                text(xp+2,y(0)+10,'+4',8.2,RUST,True,'left')
    c.save()
if __name__=='__main__':
    for OUT in (HERE,CN):
        if OUT==CN and 'CN' not in pdfmetrics.getRegisteredFontNames():continue
        for f in (first,sharp,tree,four,switches,budget):f()
