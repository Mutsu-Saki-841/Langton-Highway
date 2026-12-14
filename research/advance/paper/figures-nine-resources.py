"""Vector diagrams for nine-resources.tex. Needs Python 3.10+ and ReportLab."""
import importlib.util
from pathlib import Path

base = Path(__file__).resolve().with_name("figures-nine-words.py")
spec = importlib.util.spec_from_file_location("nine_words_base", base)
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
start, label, path, line = d.start, d.label, d.path, d.line
direction, node, circle, box = d.direction, d.node, d.circle, d.box
INK, BLUE, TEAL, RUST, GREY = d.INK, d.BLUE, d.TEAL, d.RUST, d.GREY
MUTED, PALE, GHOST, WHITE, GOLD = d.MUTED, d.PALE, d.GHOST, d.WHITE, d.GOLD
from grammar import trace
from spiral import B, C


def arrowpath(pts, colour=TEAL, width=1.45, size=3.5):
    path(pts, colour, width)
    for a, b in zip(pts, pts[1:]):
        if max(abs(a[0]-b[0]), abs(a[1]-b[1])) > 24:
            direction(a, b, colour, .5, size)


def reversals():
    start("reversals", 177)
    line(238, 5, 238, 172)
    label(1, 162, "A   Reversals in the oblique grid", 9.8, INK, True)
    label(249, 162, "B   Maximal limiting pairs", 9.8, INK, True)
    # Scale the oblique coordinates by 1/256. End shifts below line width.
    z = lambda x, y: (91+x*2.83, 86+y*2.83)
    pt = z(0, 0)
    ends = []
    for j in range(1, 7):
        a = (17+j)*(-1)**(j+1)
        end = z(a if j != 1 else 0, a)
        arrowpath([pt, (end[0], pt[1]), end])
        ends.append(end)
        pt = end
    line(pt[0], pt[1], 175, pt[1], BLUE, 1.5)
    line(175, pt[1], 214, pt[1], BLUE, 1.5, [2,3])
    d.d.arrow((204, pt[1]), (214, pt[1]), BLUE, 4.5)
    for end in ends:
        node(*end, 2.1, RUST)
    node(*z(0,0), 3.2, INK, 1.5)
    label(99, 81, "start", 8.5, MUTED)
    label(177, 30, "last B leg", 8.3, BLUE)
    label(5, 5, "Six reversals, with a prolonged exit", 8.3, MUTED)
    px = lambda x: 273+217*(x-.101)/.09
    py = lambda y: 25+123*(y-.49)/.075
    for m in (.11,.13,.15,.17,.19):
        line(px(m), 25, px(m), 149, GREY, .55)
        label(px(m), 13, "%.2f"%m, 8, MUTED, align="center")
    for v in (.50,.52,.54,.56):
        line(273, py(v), 490, py(v), GREY, .55)
        label(268, py(v)-2.8, "%.2f"%v, 8, MUTED, align="right")
    label(472, 34, "m / n", 8, INK, True)
    label(276, 147, "v / n", 8, INK, True)
    vals = [(1/9,5/9),(5/28,.5)]
    a,b = [(px(m),py(v)) for m,v in vals]
    path([a,b], TEAL, 1.9)
    for x,y in (a,b):
        node(x,y,2.9,TEAL,1.3)
    label(a[0]+8,a[1]-1,"B only",8.4,TEAL,True)
    label(b[0]-7,b[1]-4,"C only",8.4,TEAL,True,"right")
    p=d.probability()
    m=(5-3*p)/(28-10*p)
    v=(14-4*p)/(28-10*p)
    node(px(m),py(v),3.4,RUST)
    label(px(m)+7,py(v)+3,"typical pair",8.6,RUST,True)
    label(349,64,"14m + 17v = 11n",8.1,MUTED,align="right")
    d.d.c.save()


def cross():
    start("cross", 155)
    line(253, 4, 253, 151)
    for col, (a,b) in enumerate(((0,32),(32,0))):
        ox=col*254
        label(ox+1,141, ("A   Initial difference = -32","B   Initial difference = +32")[col],9.6,INK,True)
        xy=lambda t,z: (ox+26+t*2.06, 23+z)
        for t in (0,34,102):
            x,y=xy(t,0)
            line(x,y,x,126,GREY,.65)
            label(x,y-12,str(t),8.5,MUTED,align="center")
        for z in (0,50,100):
            x,y=xy(0,z)
            line(x,y,xy(102,0)[0],y,GREY,.65)
            label(x-4,y-2.6,str(z),8.3,MUTED,align="right")
        u=[xy(0,a),xy(34,a+34),xy(102,a+34)]
        v=[xy(0,b),xy(34,b),xy(102,b+68)]
        path(u,TEAL,1.9)
        path(v,BLUE,1.9)
        for pt in u:
            node(*pt,2.1,TEAL)
        for pt in v:
            node(*pt,2.1,BLUE)
        tests=((32,32),(36,34)) if not col else ((100,66),)
        for t,z in tests:
            node(*xy(t,z),3.7,RUST,1.8)
        label(ox+44,110,"first arm",8.6,TEAL,True)
        label(ox+44,99,"second arm",8.6,BLUE,True)
        label(ox+158,9,"steps",8.2,MUTED)
    d.d.c.save()


def reads(word, pose):
    return [(x,y,b) for _,x,y,_,b in trace(word, pose) if b is not None]


def savings():
    start("savings",174)
    line(252,25,252,170)
    label(1,159,"A   Opposite B arms",9.9,INK,True)
    label(265,159,"B   Parallel C arms",9.9,INK,True)
    for k,(token,extras) in enumerate(((B,((1,3,2),(0,0,2))),(C,((3,3,0),)))):
        o=257*k
        first=reads(token,(0,0,0))
        second=[p for pose in extras for p in reads(token,pose)]
        left=set((x,y) for x,y,b in first)
        right=set((x,y) for x,y,b in second)
        origins=left|right
        minx,maxx=min(x for x,y in origins),max(x for x,y in origins)
        miny,maxy=min(y for x,y in origins),max(y for x,y in origins)
        x0=o+79-7.15*(minx+maxx)
        y0=92-7.15*(miny+maxy)
        for ix in range(minx,maxx+1):
            label(x0+ix*14.3,y0+miny*14.3-17,str(ix),8,MUTED,align="center")
            for iy in range(miny,maxy+1):
                x,y=x0+ix*14.3,y0+iy*14.3
                if ix==minx:
                    label(x-10,y-2.6,str(iy),8,MUTED,align="right")
                pt=(ix,iy)
                if pt in left & right:
                    colour=RUST
                    dark=next(b for a,c,b in second if (a,c)==pt)
                    assert dark==1-next(b for a,c,b in reversed(first) if (a,c)==pt)
                else:
                    colour=TEAL if pt in left else BLUE if pt in right else GHOST
                box(x-6.6,y-6.6,13.2,13.2,colour)
                if colour==RUST:
                    node(x,y,4.1,WHITE)
                    if dark:
                        node(x,y,2.85,INK)
        label(o+148,110,"Savings",9,MUTED,True)
        label(o+148,93,("1 black site","2 black sites")[k],9.4,RUST,True)
        label(o+148,78,("3 visited sites","2 visited sites")[k],9.4,INK,True)
    for x,col,txt in ((1,TEAL,"Earlier only"),(120,BLUE,"Later only"),(234,RUST,"Shared, later white"),(380,RUST,"Shared, later black")):
        box(x,4,10.5,10.5,col)
        if col==RUST:
            node(x+5.25,9.25,3.4,WHITE)
            if x>300:
                node(x+5.25,9.25,2.4,INK)
        label(x+14,6,txt,8.3,MUTED)
    d.d.c.save()


def frame():
    start("box", 191)
    line(244,3,244,187)
    label(1,176,"A   Folding the first B line",9.8,INK,True)
    label(257,176,"B   Returning from the fourth bend",9.7,INK,True)
    # Separation of the two opposite B arms is enlarged.
    old=[(130,91),(130,114),(171,155)]
    new=[(166,160),(112,106),(87,81),(87,53),(55,21)]
    arrowpath(old,TEAL,1.9)
    path([old[-1],(172,161),new[0]],RUST,2)
    arrowpath(new,BLUE,1.9)
    node(*old[0],3.2,INK,1.4)
    node(*new[-1],2.8,INK)
    label(140,87,"start",8.5,MUTED)
    label(180,153,"AA",8.7,RUST,True)
    label(111,139,"B fold",8.5,BLUE,True,align="right")
    label(99,63,"C run",8.5,BLUE)
    label(10,7,"New origin at the end of the approach",8.3,MUTED)
    label(258,7,"The long column leaves above the fold",8.3,MUTED)
    # Half-turned frame. The first vertical and the return are spread apart.
    o=(422,131)
    line(351,130,421,130,GREY,.55,[2,2])
    box(352,51,67,79,GHOST)
    label(361,100,"old fold",8.2,MUTED)
    path([(369,57),(369,61),(364,54),(369,58),(381,71),o],MUTED,.95)
    first=[o,(422,145),(280,145),(280,24),(436,24)]
    arrowpath(first,TEAL,1.8)
    for i,(x,y) in enumerate(first[1:]):
        node(x,y,2.7,RUST)
        dx,dy=((5,5),(-12,3),(-12,-3),(5,-3))[i]
        label(x+dx,y+dy,str(i+1),8.5,RUST,True)
    last=[first[-1],(436,135),(449,145),(449,166)]
    arrowpath(last,BLUE,1.8)
    d.d.arrow(last[-2],last[-1],BLUE,4)
    node(*o,3.1,INK,1.5)
    label(359,119,"origin",8.2,MUTED)
    line(391,121,416,130,MUTED,.7)
    label(459,104,"C line",8.3,BLUE,True)
    line(456,101,440,94,BLUE,.65)
    d.d.c.save()


def cuts():
    start("cuts",178)
    line(249,4,249,175)
    label(1,163,"A   Relative durations 1, 2, 3, 4, 2",9.7,INK,True)
    label(260,163,"B   Four extremal coordinates",9.7,INK,True)
    a,b=d.probability(),4-d.probability()
    ideal=((0,0),(0,1),(-2,1),(-2,-2),(2,-2),(2,0))
    left=[(120+35*x,103+35*y) for x,y in ideal]
    pts=((0,0),(a,b),(a-2*b,b+2*a),(-8,2*a-2*b),(2*b-2*a,-8),(2*b,-2*a))
    right=[(381+10.1*x,100+10.1*y) for x,y in pts]
    x0,y0=right[3][0],right[4][1]
    x1,y1=right[5][0],right[2][1]
    path([(x0,y0),(x0,y1),(x1,y1),(x1,y0),(x0,y0)],GREY,.8,[3,2])
    end=right[5]
    last=(end[0]-66,end[1]+66)
    path([end,last],RUST,1.4)
    direction(end,last,RUST,.56)
    for poly in (left,right):
        arrowpath(poly,TEAL,1.8)
        for i,(x,y) in enumerate(poly):
            node(x,y,2.75,INK if not i else TEAL,1.25 if not i else 0)
    for i,(dx,dy) in enumerate(((8,-3),(5,5),(-11,4),(-11,-4),(5,-4),(5,2))):
        x,y=left[i]
        label(x+dx,y+dy,str(i),8.4,MUTED,True)
    for i,(dx,dy,txt) in enumerate(((7,-1,"0"),(-11,-11,"1"),(-4,6,"top"),(-18,4,"left"),(-22,-12,"bottom"),(6,-3,"right"))):
        x,y=right[i]
        label(x+dx,y+dy,txt,8.5,INK if i<2 else TEAL,True)
    label(433,142,"tail",8.2,RUST,True)
    label(12,7,"Ideal arms in similarity coordinates",8.3,MUTED)
    d.d.c.save()


if __name__ == "__main__":
    reversals()
    savings()
    cross()
    frame()
    cuts()
