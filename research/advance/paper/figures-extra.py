"""Figures for sparse initial sets, gap expansion, rank and delay.
Run from the bundle root. See figures.py for fonts and the two output paths.
"""
import sys,math
from importlib.util import spec_from_file_location,module_from_spec
import figures as g
from figures import (INK,TEAL,RUST,BLUE,GOLD,MUTED,GREY,GHOST,PALE,PINK,WHITE,
    HERE,CN,lang,start,text,mark,box,line,path,node,labeled,pdfmetrics)
BASE=HERE.parent
def helper(sub,file):
    spec=spec_from_file_location('example_'+sub,BASE/sub/file)
    obj=module_from_spec(spec)
    sys.modules[spec.name]=obj
    spec.loader.exec_module(obj)
    return obj
ep=helper('pair','extrema.py')
def maximum():
    start('pairmax',506,186)
    text(0,171,lang('A   A fixed pair wins through length 5,739','A   固定的两格在长度 5739 以前及该点均最优'),9.4,INK,True)
    text(267,171,lang('B   The two changes of maximizer','B   最优摆放的两次切换'),9.4,INK,True)
    line(255,22,255,179,GREY)
    u=lambda r:24+211*(math.log(r)-math.log(5))/(math.log(1000)-math.log(5))
    v=lambda n:26+116*n/300000
    for t in (0,100,200,300):
        line(24,v(t*1000),235,v(t*1000))
        text(20,v(t*1000)-2.5,t,7.5,MUTED,False,'right')
    for t in (5,10,20,50,100,250,500,1000):
        line(u(t),26,u(t),23,MUTED)
        text(u(t),12,t,7.5,MUTED,False,'center')
    for key,color in [('two_late',BLUE),('two_mixed',RUST),('two',TEAL)]:
        path([(u(r),v(ep.profile(key,r,0 if key=='two' else 100))) for r in [*range(5,104),*range(104,1001,8)]],color,1.75)
    node(u(10),v(146154),2.55,TEAL)
    text(u(10)+8,v(146154)-6,'146,154',8.1,TEAL,True)
    text(30,150,lang('defects (thousands)','缺陷数（千次）'),7.6,MUTED)
    x=lambda r:292+203*r/125000
    y=lambda z:26+116*z/700000
    for z in (0,200,400,600):
        line(292,y(z*1000),495,y(z*1000))
        text(288,y(z*1000)-2.5,z,7.5,MUTED,False,'right')
    for t in (0,25000,50000,75000,100000,125000):
        line(x(t),26,x(t),23,MUTED)
        text(x(t),12,t//1000,7.5,MUTED,False,'center')
    for r in [5740,94046]:
        line(x(r),27,x(r),y(ep.sharp(2,r)),MUTED,.7)
    for key,color in [('two_late',BLUE),('two_mixed',RUST),('two',TEAL)]:
        path([(x(r),y(ep.profile(key,r,0 if key=='two' else 1300))) for r in range(1000,125001,250)],color,1.2)
    for a,b,col in ((1000,5739,TEAL),(5740,94046,RUST),(94047,125000,BLUE)):
        line(x(a),y(ep.sharp(2,a)),x(b),y(ep.sharp(2,b)),col,2.55)
    for r in [5740,94046]:node(x(r),y(ep.sharp(2,r)),2.7,INK)
    text(x(5740)-2,y(267794)+8,'5,740',8,INK,True)
    text(x(94046)-3,y(532716)+8,'94,047',8,INK,True,'right')
    text(292,150,lang('defects (thousands)','缺陷数（千次）'),7.6,MUTED)
    text(24,0,lang('window length (log scale)','窗口长度（对数刻度）'),7.7,MUTED)
    text(292,0,lang('window length (thousands)','窗口长度（千位）'),7.7,MUTED)
    labeled(166,150,'C',TEAL);labeled(193,150,'D',RUST);labeled(220,150,'F',BLUE)
    g.c.save()
def schedule():
    start('schedule',506,171)
    rows=[tuple(map(int,s.split())) for s in (BASE/'spectrum'/'table.txt').read_text().splitlines()]
    text(0,157,lang('A   Minimum mass for the first 61 entry times','A   前 61 个入轨时刻所需的最少黑格数'),9.4,INK,True)
    text(255,157,lang('B   Which times need more than two cells?','B   哪些时刻需要超过两格'),9.4,INK,True)
    line(239,11,239,165)
    x=lambda e:18+206*e/60
    y=lambda n:23+9.3*n
    for n in [0,3,6,9,11,13]:
        line(x(0)-2,y(n),x(60)+2,y(n))
        text(12,y(n)-2.7,n,7.5,MUTED,False,'right')
    for e,m,_ in rows[:61]:
        line(x(e),23,x(e),y(m),TEAL if m!=13 else RUST,2.2)
    for e in range(0,61,10):text(x(e),10,e,7.7,MUTED,False,'center')
    for e in [1,2,4,5,6]:mark(x(e),y(13),1.35,RUST)
    left=280;w=4.05
    # One row of 50 consecutive times per line. End at 999.
    for block in range(20):
        if block%2==0 or block==19:text(left-5,137.2-block*6.02,str(50*block),7.2,MUTED,False,'right')
        for i in range(50):
            e=50*block+i
            m=rows[e][1] if e<955 else 2
            box(left+w*i,136.2-block*6.02,w-.39,5.45,GHOST if m<=2 else RUST if m==3 else TEAL)
    xx=left+w*4+1.8
    line(xx,20,xx,14,RUST)
    text(xx,5,'954',7.5,RUST,True,'center')
    for i,(label,col) in enumerate([(lang('1 or 2','一格或两格'),GHOST),('3',RUST),(lang('4 or more','至少四格'),TEAL)]):
        bx=[329,392,426][i]
        box(bx,5,7,7,col);text(bx+11,5,label,7.6,MUTED)
    for i in [0,10,20,30,40,49]:
        text(left+w*i+w/2,145,'+'+str(i),7,MUTED,False,'center')
    text(122,0,lang('entry time','入轨时刻'),7.5,MUTED,False,'center')
    g.c.save()
def wave():
    wt=helper('wave','wave.py')
    start('detour',506,164)
    w,trace=wt.base()
    height=[-x-y for x,y,_ in trace]
    x=lambda i:32+460*i/len(height)
    y=lambda z:31+111*z/1300
    for c,z in enumerate([0,200,600,900,1200]):
        line(32,y(z),492,y(z))
        text(27,y(z)-2.7,z,7.4,MUTED,False,'right')
    box(32,y(200),460,y(240)-y(200),PINK)
    for t in (0,25000,50000,75000,100000,125000,150000,175000):
        text(x(t),13,str(t//1000),7.6,MUTED,False,'center')
    for k,(a,b,p,d) in enumerate(wt.PARTS):
        col=TEAL if k!=4 else RUST
        line(x(a),141,x(b),141,col,2.5)
        text(x((a+b)/2),147,'ABCDE'[k],8.6,col,True,'center')
    pieces=[(0,INK)]
    for i,(a,b,p,d) in enumerate(wt.PARTS):
        pieces.extend([(a,TEAL if i!=4 else RUST),(b,INK)])
    pieces.append((len(height)-1,INK))
    for (a,col),(b,_) in zip(pieces,pieces[1:]):
        pts=[(x(a),y(height[a]))]
        for j in range(a,b,76):
            s=height[j:min(b,j+76)]
            lo=s.index(min(s));hi=s.index(max(s))
            for v in sorted({lo,hi}):pts.append((x(j+v),y(s[v])))
        pts.append((x(b),y(height[b])))
        path(pts,col,.78 if col==INK else .95)
    mark(x(wt.E),y(height[wt.E]),2.8,RUST)
    text(492,14,'E',8.3,RUST,True,'center')
    text(1,148,'-x-y',8,INK,True)
    text(29,1,lang('time (thousands of steps)','时刻（千步）'),7.65,MUTED)
    labeled(189,1,lang('standard','标准段'),TEAL,7.65)
    labeled(280,1,lang('wave','波段'),RUST,7.65)
    box(350,1,10,6,PINK);text(366,1,lang('replicated layers 200 to 239','复制高度层 200 至 239'),7.65,MUTED)
    g.c.save()
if __name__=='__main__':
    for g.OUT in (HERE,CN):
        if g.OUT==CN and 'CN' not in pdfmetrics.getRegisteredFontNames():continue
        for draw in [maximum,schedule,wave]:draw()

