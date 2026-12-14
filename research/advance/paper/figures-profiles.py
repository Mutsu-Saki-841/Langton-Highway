"""Bilingual figures for the defect profiles manuscript."""
import sys,math
import figures as g
from figures import (INK,TEAL,RUST,BLUE,GOLD,MUTED,GREY,GHOST,PALE,PINK,WHITE,
    HERE,CN,lang,start,text,mark,box,line,path,node,labeled,pdfmetrics)
sys.path.insert(0,str(HERE.parent/'profiles'))
import ports as p
from tiles import weighted,count,certify,P
from terminal import compute,solve
from math import sqrt,pi

def grid():
    start('portgrid',506,145)
    text(1,132,lang('Possible residues of long interior matches, modulo 104','长内部匹配的可行长度余数（模 104）'),9.6,INK,True)
    lab=lang('admitted','可实现')
    box(350,131,8,8,TEAL);text(363,132,lab,8.2,MUTED)
    box(428,131,8,8,GHOST);text(441,132,lang('excluded','已排除'),8.2,MUTED)
    w=3.99
    for idx in list(range(0,104,8))+[103]:
        x=26+w*(idx+.5)
        text(x,109,idx,7.6,MUTED,False,'center')
        line(x,106,x,103,MUTED,.6)
    text(8,109,'k',8,INK,True)
    for i,k in enumerate(range(4,9)):
        s=p.residue_table(k)
        y=89-17*i
        for h in range(104):
            col=TEAL if h in s else GHOST
            box(26+w*h,y,w-.37,12.6,col)
        text(10,y+3,k,8.1,INK,True,'center')
        text(464,y+3,len(s),8.5,TEAL,True,'right')
        text(502,y+3,'%.3f'%(pi*sqrt(len(s)/156)),8.3,INK,False,'right')
    text(465,109,'d',8,INK,True,'right')
    text(502,109,'c',8,INK,True,'right')
    text(26,2,lang('Residues increase from left to right. Row 4 also applies to k = 1, 2, 3.',
                  '横坐标从左至右依次为余数 0 至 103。第一行也适用于 k = 1，2，3。'),7.9,MUTED)
    g.c.save()


def equality():
    start('spectrumtwins',506,205)
    col=[TEAL,RUST]
    xs=[[1,2,0,3],[1,3,0,2]]
    text(0,191,lang('A   Two walks with 53 black sites each','A   两条不同的轨迹，各从 53 个黑格出发'),9.15,INK,True)
    text(292,191,lang('B   One shared profile','B   两条轨迹共用一条曲线'),9.15,INK,True)
    line(275,11,275,199,GREY,.72)
    for j,gaps in enumerate(xs):
        seq=''.join(p.W*i+P for i in gaps)
        e=len(seq)-7
        ink=certify(seq,e,8)
        u=lambda f:6+(f+1)*5.0
        v=lambda d:(134-84*j)+d*3.14
        stations=list(p.trace(seq))
        line(u(-1),v(0),u(50),v(0),GREY,.6)
        for a in range(5):
            x=u(4*sum(1+t for t in gaps[:a]))
            line(x,v(-7),x,v(11),GHOST,.85)
        pts=[(u(f),v(d))for (f,d,h),b in stations]
        path(pts,col[j],.74)
        for x,y in ink:
            f=y-x;d=y+x
            if f<=52:node(u(f),v(d),1.18,INK)
        node(pts[0][0],pts[0][1],2.8,col[j])
        text(3,174-84*j,'  '.join(map(str,weighted(gaps))),8.35,col[j],True)
    text(7,1,lang('Dot positions use diagonal coordinates.','黑点是初始黑格，采用对角坐标。'),7.7,MUTED)
    x=lambda r:320+177*r/350
    y=lambda n:36+121*n/700
    for t in (0,200,400,600):
        line(320,y(t),497,y(t))
        text(315,y(t)-2.6,t,7.6,MUTED,False,'right')
    for t in (0,100,200,300):
        text(x(t),23,t,7.6,MUTED,False,'center')
        line(x(t),36,x(t),33,MUTED)
    for n in sorted(weighted(xs[0])):
        b=8+n
        line(x(b),36,x(b),y(count(xs[0],b)),GREY,.65)
    path([(x(k),y(count(xs[0],k)))for k in [1,8,22,119,230,334,350]],INK,1.9)
    for k in (22,119,230,334):
        node(x(k),y(count(xs[0],k)),2.5,TEAL)
    text(497,y(673)+9,'E = 673',8.3,INK,True,'right')
    text(320,170,lang('number of defects','缺陷数'),8,MUTED)
    text(320,6,lang('window length','窗口长度'),7.7,MUTED)
    g.c.save()


def profilecount():
    start('basincount',506,143)
    seq=compute()[0]
    x=lambda e:21+476*e/96
    y=lambda m:25+10.6*m
    box(x(47)-2.3,25,x(71)-x(47),90,PALE)
    box(x(71)-2.3,25,x(95)-x(71),90,GHOST)
    for m in (0,2,4,6,8):
        line(21,y(m),498,y(m),WHITE if m!=0 else GREY,.6)
        text(15,y(m)-2.8,m,7.7,MUTED,False,'right')
    for e,t in enumerate(seq[:97]):
        c=INK if e<47 else TEAL if e<71 else BLUE
        line(x(e),25,x(e),y(len(t)),c,2.12)
    for e in (0,10,20,30,40,47,60,71,80,90,96):
        text(x(e),13,e,7.7,MUTED,False,'center')
    text(0,128,lang('Distinct profiles with no bad length-9 start','九位窗口全部合法时的完整缺陷谱种数'),9.35,INK,True)
    text(x(59)-3,120,lang('first period','首个完整周期'),8.1,TEAL,True,'center')
    text(x(83)-3,120,lang('repeat','第二个周期'),8.1,BLUE,True,'center')
    text(21,0,lang('entry time e','入轨时刻 e'),8,MUTED)
    g.c.save()


if __name__=='__main__':
    for g.OUT in (HERE,CN):
        if g.OUT==CN and 'CN'not in pdfmetrics.getRegisteredFontNames():continue
        for draw in [grid,equality,profilecount]:draw()
