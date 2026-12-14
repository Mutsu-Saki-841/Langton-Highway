"""Rebuild the six vector figures for cascade.tex in English and Chinese.

Run python -B advance/paper/figures-cascade.py from the project root.
All paths and matrices come from the finite certificates in prices/triples.
"""
from functools import cache
import sys

import figures as g
from figures import (HERE, CN, INK, TEAL, RUST, MUTED, GREY, WHITE, BLUE, GOLD,
                     GHOST, PALE, PINK, start, lang, box, line, node, mark, path,
                     text, labeled, pdfmetrics)

SOURCES = HERE.parent/"prices"/"triples"
sys.path.insert(0,str(SOURCES))
from passages import passage
from waves import canonical, check, data, replay, seed, verify
from neighbor import sites, LCP, STEP, ENTRY
from budgets import values
from inventory import SUPPLY

COLORS = (MUTED, TEAL, BLUE, GOLD, RUST)
TYPES = (3,1,13,0,17)


@cache
def orbit():
    row = data()[17]
    word,pos,head,phase,drift,seen = replay(seed(17),row[6])
    return row,word,pos


def sampled(points,left,right,stride,x,y):
    """Temporal bins with both exact height extrema in their original order."""
    out = []
    for i in range(left,right,stride):
        ids = range(i,min(i+stride,right))
        for t in sorted({i,min(ids,key=points.__getitem__),max(ids,key=points.__getitem__)}):
            out.append((x(t),y(points[t])))
    out.append((x(right),y(points[right])))
    return out


def route():
    row,_,pos = orbit()
    heights = [-z.real-z.imag for z in pos]
    k = 17
    e = ENTRY+STEP*k
    t = LCP+STEP*k
    alt = replay(sites(k),e)[1]
    other = [-z.real-z.imag for z in alt]
    check(heights[:t+1] == other[:t+1])
    start("cascade-route",506,199)
    x = lambda j:32+466*j/row[6]
    y = lambda h:36+(h+68)*.121
    text(0,185,lang("Seven crossings on the same diagonal","同一对角带上的七次穿越"),10.5,INK,True)
    text(504,185,lang("k = 17    /    height H = -x - y","k = 17    /    高度 H = -x - y"),8.6,MUTED,False,"right")
    box(32,y(row[8]),466,y(row[8]+row[9])-y(row[8]),PALE)
    for h in (0,300,600,900):
        line(32,y(h),498,y(h),GREY,.46)
        text(24,y(h)-2.4,str(h),7.4,MUTED,False,"right")
    for j in (0,50000,100000,150000,200000,250000):
        text(x(j),23,f"{j:,}",7.4,MUTED,False,"center")
        line(x(j),34,x(j),31,MUTED,.48)
    path(sampled(heights,0,row[6],74,x,y),"#92A4AD",.52)
    for j,(a,b,p) in enumerate(zip(row[12::4],row[13::4],row[15::4])):
        col = TEAL if p == 104 else RUST
        path(sampled(heights,a,b,70,x,y),col,.72)
        mid = x((a+b)/2)
        line(mid,162,mid,165,col,.7)
        text(mid,169,"W" if p == 104 else f"{p}",8.25,col,True,"center")
    path(sampled(other,t,e,30,x,y),BLUE,.93)
    for j,h,sgn,col in ((t,heights[t],-1,INK),(e,other[e],1,BLUE)):
        path(((x(j),y(h)),(x(j)+sgn*19,y(148)),(x(j)+sgn*23,y(148))),col,.6)
        node(x(j),y(h),2.25,col)
    node(x(row[6]),y(heights[row[6]]),2.3,RUST)
    text(x(t)-25,y(148)-2.4,lang("split","分岔"),7.5,INK,True,"right")
    text(x(e)+25,y(148)-2.4,lang("T enters","T 入轨"),7.5,BLUE,True)
    labeled(0,5,lang("standard","标准穿越"),TEAL,8.05)
    labeled(88,5,lang("nonstandard","非标准穿越"),RUST,8.05)
    labeled(198,5,lang("shifted marker","末格西移一格"),BLUE,8.05)
    box(318,5,10,6,PALE)
    text(332,5,lang("strip","中间带"),8.1,INK)
    text(505,5,lang("entry of S    270,908","S 入轨    270,908"),8.15,RUST,True,"right")
    g.c.save()


def tree():
    # Build the parent relation by deleting W from each row, including
    # the shorter histories occurring as strict prefixes of a row.
    parent = {}
    for row in data():
        prev = None
        for p in row[15::4]:
            if p == 104:
                continue
            check(parent.setdefault(p,prev) == prev)
            prev = p
    check(len(parent) == 20)
    start("cascade-tree",506,218)
    columns = (
        (44,INK,[(1780,100)]),
        (176,TEAL,[(p,182-18*i) for i,p in enumerate(
            (1204,532,2508,2524,2324,3276,3596,4144,5060,21456))]),
        (313,BLUE,[(3032,182),(5212,146),(5428,128),(5432,110),
                   (5492,92),(13692,74),(1624,38)]),
        (452,RUST,[(1516,189),(5664,171)]))
    centers = {p:(x,y,color) for x,color,col in columns for p,y in col}
    check(set(centers) == set(parent))
    for j,(x,col,rows) in enumerate(columns):
        text(x,206,lang(f"Depth {j+1}",f"第 {j+1} 层"),9.1,col,True,"center")
        line(x-36,201,x+36,201,GREY,.6)
    for p,previous in parent.items():
        if previous is None:
            continue
        x0,y0,_ = centers[previous]
        x,y,col = centers[p]
        a,b=x0+26,x-26
        g.c.setStrokeColor(g.HexColor(col))
        g.c.setLineWidth(.9)
        g.c.bezier(a,y0,(a+b)/2,y0,(a+b)/2,y,b,y)
    for p,(x,y,col) in centers.items():
        box(x-26,y-6.6,52,13.2,col)
        text(x,y-2.78,str(p),8.1,WHITE,True,"center")
    box(380,49,125,76,GHOST)
    text(389,108,lang("Shortest histories","最短穿越历史"),9,INK,True)
    for i,s in enumerate((lang("20 target words","20 个目标周期词"),
                          lang("4 possible depths","4 种最小深度"),
                          lang("1 forced start","1 个必经起点"))):
        text(389,93-14*i,s,8.2,MUTED)
    text(1,.9,lang("Edges show consecutive distinguished passages. Standard crossings are omitted.",
                  "连线表示相邻的指定穿越。其间的标准穿越省略不画。"),8,MUTED)
    g.c.save()


def fields():
    row,word,pos = orbit()
    frames = []
    for a,p in zip(row[12::4],row[15::4]):
        w = word[a:a+p]
        u = passage(canonical(w))
        j = a+(w+w).index(u.word)
        frames.append((pos[j],(pos[j+p]-pos[j])/complex(u.m,u.m),u))
    O,F,_ = frames[-1]
    black = set()
    pictures = []
    for i,(o,f,u) in enumerate(frames):
        sign = int((F*f.conjugate()).real)
        shift = (O-o)*f.conjugate()
        dx,dl = int(shift.real),int(shift.real-shift.imag)
        for (l,x),b in u.initial.items():
            for t in range((sign*(x-dx))%u.m,36,u.m):
                pt = sign*(l-dl),t
                check((pt in black) == bool(b))
                if (l,x) in u.toggle:
                    black.symmetric_difference_update({pt})
        if i >= 2:
            period = next(h for h in range(1,37) if all(
                (l,(x+h)%36) in black for l,x in black))
            pictures.append((u.p,period,set(black)))
    check([h for p,h,b in pictures] == [2,12,36,36,36])
    check([len(b) for p,h,b in pictures] == [648,888,908,1004,1120])
    start("cascade-fields",506,232)
    text(.5,218,lang("Black cells after each crossing","每次穿越后的黑格"),10.3,INK,True)
    text(505,218,lang("36 axial positions per row","每行表示轴向连续 36 格"),8.45,MUTED,False,"right")
    step = 1.98
    y = lambda l:35+(l+42)*step
    for l in (-40,-20,0,20,35):
        text(19,y(l)-1.7,str(l),7.3,MUTED,False,"right")
        line(21,y(l)+.8,24,y(l)+.8,MUTED,.56)
    prev = set()
    for i,(p,period,b) in enumerate(pictures):
        x0 = 26+i*100
        xc = x0+18*step
        box(x0-.5,y(-42)-.5,36*step+1,79*step+1,GHOST)
        for l,r in sorted(prev-b):
            box(x0+r*step,y(l),step-.19,step-.19,"#E7B299")
        for l,r in sorted(b):
            box(x0+r*step,y(l),step-.17,step-.17,INK if (l,r) in prev else TEAL)
        for r in (12,24):
            line(x0+r*step,y(-42)-3,x0+r*step,y(-42)-.2,MUTED,.62)
        text(xc,199,"3 x W" if not i else f"{p}",9.2,INK,True,"center")
        text(xc,18,lang(f"{len(b):,}   /   {period}",f"{len(b):,}   /   {period}"),8.2,INK,True,"center")
        prev = b
    for x,name,c in ((0,lang("new black","新增黑格"),TEAL),(84,lang("still black","仍为黑格"),INK),
                     (168,lang("erased","擦除"),"#E7B299")):
        box(x,2,7,7,c)
        text(x+11,2.4,name,7.8,MUTED)
    text(505,2.4,lang("Black count / least axial period below each panel",
                       "下方数字依次为黑格数与最小轴向周期"),7.9,MUTED,False,"right")
    g.c.save()


def rates():
    recs = [verify(i) for i in TYPES]
    start("cascade-rates",506,181)
    text(0,167,lang("Fixed lengths","固定窗口长度"),10.2,INK,True)
    text(263,167,lang("Lengths proportional to k","窗口长度与 k 成比例"),10.2,INK,True)
    line(251,24,251,174,GREY,.65)
    for j in range(2):
        left = 28+258*j
        X = lambda t:left+198*((t-5)/40 if j==0 else t/140)
        Y = lambda value:27+124*value/1200
        for n in (0,300,600,900,1200):
            line(left,Y(n),left+198,Y(n),GREY,.48)
            text(left-4,Y(n)-2.55,f"{n:,}",7.1,MUTED,False,"right")
        for t in ((5,15,25,35,45) if not j else (0,35,70,104,140)):
            text(X(t),15,str(t),7.4,MUTED,False,"center")
            line(X(t),25,X(t),27,MUTED,.54)
        for col,name,rec in zip(COLORS,"ABCDE",recs):
            if j == 0:
                pts = [(X(t),Y(rec.change(t)/18)) for t in range(5,46)]
            else:
                pts = [(X(t),Y(rec.step/18-3*max(0,104-t))) for t in (0,104,140)]
            path(pts,col,1.35)
            node(*pts[-1],1.65,col)
            text(pts[-1][0]+5,pts[-1][1]-2.85,name,8.35,col,True)
    text(128,1.2,lang("window length r","窗口长度 r"),8.2,MUTED,False,"center")
    text(383,1.2,lang("limiting ratio of r to k","r 与 k 的极限比"),8.2,MUTED,False,"center")
    g.c.save()


def intervals():
    """First-line positions in the standard frame are -4 through 6."""
    def endpoints(p):
        return sorted(min(s*(l-a) for l in range(-4,7))
                      for q,s,a,c in SUPPLY[p] if q==104)
    pair = endpoints(1780)
    triple = endpoints(2752)
    gap = pair[1]-pair[0]
    offsets = [x-triple[1] for x in triple]
    check(gap==12 and offsets==[-16,0,16])
    start("cascade-intervals",506,133)
    x = lambda t:119+8.6*(t+16)
    def bar(t,h,col):
        box(x(t),h,x(t+11)-x(t),13,col)
        for j in range(1,11):
            line(x(t+j),h,x(t+j),h+13,WHITE,.55)
    def span(u,v,h,label):
        line(x(u),h+1,x(v),h+1,MUTED,.62)
        for t in (u,v):
            line(x(t),h-2,x(t),h+3,MUTED,.62)
        box(x((u+v)/2)-10,h-3.4,20,8.8,WHITE)
        text(x((u+v)/2),h-1.7,str(label),8.2,INK,True,"center")
    text(1,118,lang("1780 needs a pair","1780 需要一对"),9,TEAL,True)
    text(1,102,lang("two footprints","两条标准足迹"),8,MUTED)
    text(1,79,lang("2752 needs three","2752 需要三条"),9,BLUE,True)
    text(1,63,lang("a fixed middle","中间一条已固定"),8,MUTED)
    text(1,40,lang("Either partner","两种伙伴位置"),9,RUST,True)
    text(1,24,lang("seven lines overlap","均重叠七条线"),8,MUTED)
    for t in (0,gap):
        bar(t,101,TEAL)
    span(0,gap,121,gap)
    for t in offsets:
        bar(t,62,BLUE)
    for i in range(2):
        span(offsets[i],offsets[i+1],82,16)
    for t in offsets:
        bar(t,23,GREY)
    bar(0,23,BLUE)
    for t in (-gap,gap):
        bar(t,23,PINK)
    for t in (-gap,16):
        box(x(t),23,x(t+7)-x(t),13,RUST)
        for j in range(1,7):
            line(x(t+j),23,x(t+j),36,WHITE,.55)
    for t in (-16,-gap,0,gap,16):
        line(x(t),18,x(t),21,MUTED,.62)
        text(x(t),7,str(t),7.9,MUTED,False,"center")
    text(505,7,lang("relative line","相对线号"),7.9,MUTED,False,"right")
    g.c.save()


def switch():
    start("cascade-switch",506,172)
    line(254,21,254,163,GREY,.58)
    for j in range(2):
        base = 1 if not j else 266
        lo,hi,cap = (29,36,800) if not j else (177,185,75)
        x = lambda r:base+31+201*(r-lo)/(hi-lo)
        y = lambda v:88+55*v/cap
        def diff(r):
            v = values(r)
            return (3*v[5212]-2*max(v[5664],v[1624])) if not j else v[1624]-v[5664]
        title = lang("A   Allocating six standard passages","A   六次标准穿越如何分配")
        if j:
            title = lang("B   The two three-leaf optima","B   两种三叶最优树的比较")
        text(base,160,title,9.6,INK,True)
        text(base,146,("3B - 2C" if not j else lang("score of 1624 minus score of 5664","1624 的得分减去 5664 的得分")),8.3,MUTED)
        for tick in ((-600,-300,0,300,600) if not j else (-60,-30,0,30,60)):
            line(x(lo)-3,y(tick),x(hi)+2,y(tick),GREY if tick else MUTED,.44 if tick else .75)
            text(x(lo)-6,y(tick)-2.7,str(tick),7.5,MUTED,False,"right")
        pts = [(x(r),y(diff(r))) for r in range(lo,hi+1)]
        path(pts,INK,.92)
        for r in range(lo,hi+1):
            d = diff(r)
            color = TEAL if d>0 else RUST if d<0 else INK
            node(x(r),y(d),2.65,color)
            text(x(r),20,str(r),7.5,MUTED,False,"center")
            if r in (32,33,181):
                t,k = (-4,10) if d<0 else (0,-16)
                text(x(r)+t,y(d)+k,("+" if d>0 else "")+str(d),8.6,color,True,"center")
        text(x((lo+hi)/2),4,lang("window length r","窗口长度 r"),8.5,MUTED,False,"center")
    g.c.save()


if __name__ == "__main__":
    for g.OUT in (HERE,CN):
        if g.OUT == CN and 'CN' not in pdfmetrics.getRegisteredFontNames():
            continue
        route()
        tree()
        fields()
        rates()
        intervals()
        switch()

