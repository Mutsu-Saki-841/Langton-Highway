"""Exact inverse problems. Draw bilingual vector figures from the proof files."""
import sys,math,gzip
from collections import Counter
import figures as g
from figures import (HERE,CN,lang,start,line,box,node,text,labeled,path,mark,
 INK,MUTED,TEAL,RUST,BLUE,GOLD,GHOST,GREY,PINK,PALE,WHITE,pdfmetrics)
U=HERE.parent/'prescribe'
P=HERE.parent/'prices'
sys.path[:0]=[str(P),str(U)]
from exact import least,records,score,seed
from three import SEEDS
from ribbons import read,recorded

def seeds():
    start('fourpatch',506,163)
    text(0,148,lang('Four patches at the same count','同一五位总数下的四幅初图'),10.4,INK,True)
    text(505,148,lang('At b = 231  /  north up','b = 231，北向上'),8.5,MUTED,False,'right')
    for idx,name in enumerate('XABC'):
        pts=SEEDS[name];x=idx*128+60
        u=min(p[0]for p in pts);v=min(p[1]for p in pts)
        w=max(p[0]for p in pts)-u+1;h=max(p[1]for p in pts)-v+1
        c=(INK,TEAL,BLUE,RUST)[idx]
        s=7.5
        for i in range(w):
            for j in range(h):
                active=(u+i,v+j) in pts
                box(x+s*(i-w/2)+.35,83+s*(j-h/2)+.35,s-.7,s-.7,c if active else GHOST)
        text(x,128,name+'   /   '+lang(str(len(pts))+' cells',str(len(pts))+' 格'),9,c,True,'center')
        text(x,25,str(w)+' × '+str(h),8.2,MUTED,False,'center')
        d=score(name,231,10)-score('X',231,10)
        text(x,6,lang('baseline','基准') if idx==0 else lang(f'+{d} at length 10',f'十位多 {d} 次'),9.3,c,True,'center')
        if idx<3:line(x+64,1,x+64,137,GREY,.7)
    g.c.save()

def masses():
    start('pricemap',506,189)
    text(1,175,lang('Minimum mass at a prescribed five-letter total','指定五位缺陷总数所需的最少黑格数'),10,INK,True)
    for j,col in enumerate([INK,GOLD,TEAL,RUST]):
        x=328+j*47
        box(x,175,7.7,7.7,col);text(x+12,175,str(j),8.5,INK)
    # Left panel is an exact 24 by 25 raster, b = 25*row+column.
    for b in range(600):
        y,x=divmod(b,25)
        box(31+x*5.35,148-y*5.35,4.95,4.95,[INK,GOLD,TEAL,RUST][least(b)])
    for j in (0,4,8,12,16,20):
        text(25,148-j*5.35,str(25*j),7.4,MUTED,False,'right')
    for j in (0,6,12,18,24):
        text(33.5+5.35*j,159,'+'+str(j),7.1,MUTED,False,'center')
    text(95,7,lang('First 600 individual totals','逐个标出前 600 个目标值'),8.7,INK,True,'center')
    line(183,5,183,163,GREY,.65)
    x=lambda b:217+b*282/8000
    y=lambda t:31+119*t
    for i in range(3):
        text(211,y(i/2)-2.2,str(50*i)+'%',7.2,MUTED,False,'right')
        line(217,y(i/2),499,y(i/2),GREY,.45)
    for b in range(0,8000,100):
        a=Counter(least(k)for k in range(b,b+100))
        k=0
        for j,c in enumerate([INK,GOLD,TEAL,RUST]):
            box(x(b),y(k/100),3.34,y(a[j]/100)-y(0),c)
            k+=a[j]
    for b in range(0,8001,2000):
        text(x(b),19,str(b),7.2,MUTED,False,'center'if b<8000 else 'right')
    for b in (2951,7502):
        line(x(b),151,x(b),155,MUTED,.74)
        text(x(b),158,str(b),7.7,INK,True,'center')
    text(359,4,lang('Share in consecutive blocks of 100','每 100 个相邻目标中的占比'),8.7,INK,True,'center')
    g.c.save()

def cascade():
    start('turnprice',506,175)
    text(0,160,lang('Beating X at every length from 6 onward','从长度 6 起逐项严格超过 X'),10.2,INK,True)
    text(505,160,lang('best worst-case gain, mass at most two','至多两格时，最优的最小增益'),8.2,MUTED,False,'right')
    data={}
    for s in gzip.decompress((P/'margin.txt.gz').read_bytes()).splitlines():
        a,b,d,r,*_=map(int,s.split())
        if b==0:data[a]=d
    base=87
    for i in (0,-100,-200,100):
        y=base+i*(.45 if i>0 else .27)
        text(28,y-2.2,str(i),7.75,MUTED,False,'right')
        line(33,y,502,y,GREY,.6)
    for j,b in enumerate(range(225,240)):
        z=40+25*j;y=base+.45*data[b]
        box(z,base,16,y-base,TEAL)
        text(z+8,y+3,str(data[b]),7.9,TEAL,True,'center')
        text(z+8,base-11,str(b),7.7,INK,False,'center')
    line(420,19,420,147,GREY,.7)
    x=463
    box(x-15,base-209*.27,30,209*.27,RUST)
    text(x,base-209*.27-11,'-209',8.4,RUST,True,'center')
    text(x,base+7,lang('from 240','从 240 起'),8.7,INK,True,'center')
    text(219,39,lang('All fifteen totals admit a strict improvement.','这 15 个目标各自都能严格改进。'),9,INK,False,'center')
    text(219,22,lang('The smallest gain is 6 at b = 236.','最小的优势是 6，出现在 b = 236。'),8.3,MUTED,False,'center')
    text(505,3,lang('Best later value at b = 245, r = 25','右列在 b = 245、r = 25 取到'),7.7,MUTED,False,'right')
    g.c.save()
def uniform():
    start('uniformprice',506,198)
    text(1,184,lang('When an intermediate length costs one extra cell','中等窗口恰好多花一个黑格的位置'),10.3,INK,True)
    for x,c,t in [(326,TEAL,lang('entry','入轨时间')),(408,RUST,lang('all lengths','所有窗口'))]:
        mark(x+3,187,3.1,c);text(x+12,184,t,8.1,INK)
    rows=[tuple(map(int,l.split()))for l in (P/'small/pointwise.txt').read_text().splitlines()]
    x=lambda n:26+n*2.23
    y=lambda m:26+(m-2)*11.9
    for n in range(0,211,30):
        line(x(n),y(2),x(n),y(13),GREY,.42)
        text(x(n),11,str(n),7.9,MUTED,False,'center')
    for m in range(2,14):
        text(17,y(m)-2.9,str(m),7.7,MUTED,False,'right')
        line(26,y(m),x(210),y(m),GREY,.42)
    for n,m,t,_ in rows:
        if t>m:
            line(x(n),y(t),x(n),y(m),RUST,.87)
            mark(x(n),y(t),1.48,RUST)
        mark(x(n),y(m),1.15,TEAL)
    n=78
    for j,(s,c) in enumerate([(lang('n = 78','目标 78'),INK),(lang('5 at entry, 6 at length 35','指定入轨用 5 格，窗口 35 要 6 格'),MUTED)]):
        text(x(n)+7,133-14*j,s,8.5,c,not j)
    line(x(n),y(6)+4,x(n),136,INK,.74)
    text(502,1,lang('target','目标值'),7.4,MUTED,False,'right')
    g.c.save()

def obstructions():
    start('fifty',506,210)
    S=[set(map(int,t.split()))for t in (U/'short-lists.txt').read_text().splitlines()]
    base=set.intersection(*S)
    extras=sorted(set.union(*S)-base)
    text(0,195,lang('The twenty shortest two-cell test lists','两格判据的 20 份最短清单'),10.2,INK,True)
    text(505,195,lang('44 common lengths omitted','省略共同的 44 个长度'),8.6,MUTED,False,'right')
    x=lambda j:47+j*446/len(extras)
    w=446/len(extras)
    y=lambda j:158-7.72*j
    for j,r in enumerate(extras):text(x(j)+w/2,171,str(r),7.9,MUTED,False,'center')
    for i,t in enumerate(S):
        c={95:TEAL,97:BLUE,101:RUST}[max(t)]
        for j,r in enumerate(extras):
            box(x(j)+.5,y(i),w-1.1,6.62,c if r in t else GHOST)
        if i in (0,2,14):
            text(33,y(i)+.8,str(max(t)),8,c,True,'right')
        if i and max(t)!=max(S[i-1]):
            line(0,y(i)+7.25,497,y(i)+7.25,WHITE,1.2)
    text(33,171,lang('max','最大'),7.5,MUTED,False,'right')
    g.c.save()
def record():
    from three import replay,height
    start('returning',506,203)
    text(0,188,lang('One departure','恰好 1 次缺陷'),10.5,INK,True)
    text(188,188,lang('The base of the one-million example','恰好 100 万次所用的原始轨迹'),10.5,INK,True)
    line(170,6,170,200,GREY,.66)
    sys.path.insert(0,str(P/'triples'))
    from short import solve
    m=solve(10,1)['sites']
    x=lambda p:15+17*p
    y=lambda q:117+17*q
    for i in range(10):
        line(x(i-.5),y(-3.5),x(i-.5),y(1.5),GREY,.48)
    for j in range(-3,3):line(x(-.5),y(j-.5),x(8.5),y(j-.5),GREY,.48)
    for i,j in m:box(x(i)-7.3,y(j)-7.3,14.6,14.6,INK)
    for i in (0,4,8):
        text(x(i),y(1.5)+6,str(i),7.6,MUTED,False,'center')
    path([(x(0)-4,y(0)-4),(x(0),y(0)+4),(x(0)+4,y(0)-4)],RUST,1.9)
    line(x(0),y(0)-6,x(0),y(0)+4,RUST,1.9)
    line(x(0),y(0),x(1),y(0),TEAL,1)
    mark(x(1),y(0),2.9,TEAL)
    text(78,35,lang('13 sites   /   E = 1','13 格，E = 1'),9.5,INK,True,'center')
    text(78,16,lang('Start at (0, 0), facing north','原点朝北，第一步向东'),8.2,MUTED,False,'center')
    e=75360
    _,where,_,_,_,_=replay([(273,-284),(264,-285),(-4,10)],e)
    heights=[p.real-p.imag for p in where]
    u=lambda t:215+t*285/e
    v=lambda h:41+h*116/610
    for h in (0,250,500):
        text(209,v(h)-2.4,str(h),7.3,MUTED,False,'right')
        line(215,v(h),500,v(h),GREY,.55)
    box(215,v(69),285,v(24)-v(0),PINK)
    for n in (0,25000,50000,e):
        text(u(n),22,f'{n:,}',7.5,MUTED,False,'center' if n!=e else 'right')
    for a,b,col in [(0,2488,MUTED),(2488,16533,TEAL),(16533,21872,MUTED),(21872,35022,TEAL),(35022,36209,MUTED),(36209,71878,RUST),(71878,e,MUTED)]:
        path([(u(j),v(heights[j]))for j in range(a,b,8)],col,.58)
    for i,t,c in [(9000,'W',TEAL),(30200,'W',TEAL),(54000,'Z',RUST)]:
        text(u(i),164,t,9.5,c,True,'center')
    text(356,5,lang('Three passages across the same band','三个区间先后三次穿过同一色带'),8.4,MUTED,False,'center')
    g.c.save()

if __name__=='__main__':
    for g.OUT in (HERE,CN):
        if g.OUT==CN and 'CN' not in pdfmetrics.getRegisteredFontNames():continue
        seeds();masses();cascade();uniform();obstructions();record()
