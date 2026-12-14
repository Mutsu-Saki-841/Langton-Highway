"""Original diagrams for the window-nine word and resource papers.
Run with python -B and ReportLab. Shared drawing functions are local.
"""
import importlib.util
from pathlib import Path
from math import atan2, cos, pi, sin

base = Path(__file__).resolve().with_name("figures-nine.py")
spec = importlib.util.spec_from_file_location("nine_base", base)
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
start, label, path, line = d.start, d.label, d.path, d.line
direction, node, circle, box = d.direction, d.node, d.circle, d.box
INK, BLUE, TEAL, RUST, GREY = d.INK, d.BLUE, d.TEAL, d.RUST, d.GREY
MUTED, PALE, GHOST, WHITE, GOLD = d.MUTED, d.PALE, d.GHOST, d.WHITE, d.GOLD


def probability():
    lo, hi = 1., 1.1
    for _ in range(60):
        x = (lo+hi)*.5
        if x**-18+x**-28 > 1:
            lo = x
        else:
            hi = x
    return hi**-18


def renewal():
    start("renewal", 182)
    label(1, 168, "A   One hub, two loops", 10, INK, True)
    label(266, 168, "B   Sampling tokens and sampling bits", 9.8, INK, True)
    line(253, 5, 253, 178)
    hub = (113, 85)
    for length, radius, sign, tag, colour in ((18,43,1,"B",TEAL), (28,54,-1,"C",BLUE)):
        mid = (hub[0]-sign*radius,hub[1])
        pts = [(mid[0]+sign*radius*cos(2*pi*j/length),
                mid[1]+radius*sin(2*pi*j/length)) for j in range(length+1)]
        for j, (a,b) in enumerate(zip(pts,pts[1:])):
            col=colour if j < length-8 else RUST
            path([a,b],col,1.6)
            if j in (length//4, 3*length//4):
                direction(a,b,col,.64,3.7)
        for j,z in enumerate(pts[1:-1],1):
            node(*z, 1.92, INK, 1.06 if j%2 else 0)
        label(mid[0],mid[1]+2,tag,12,colour,True,"center")
        label(mid[0],mid[1]-12,str(length)+" edges",8.5,INK,False,"center")
    node(*hub, 3.8, INK)
    line(17, 14, 38, 14, RUST, 2)
    label(45, 11, "Final eight edges spell the marker",8.25,MUTED)
    p=probability()
    h=18*p/(18*p+28*(1-p))
    for y,title,fraction in ((118,"At a new token",p),(57,"At a stationary bit",h)):
        label(267,y+10,title,8.9,INK,True)
        width=230
        for x0, span, col, token in ((0,fraction,TEAL,"B"),(fraction,1-fraction,BLUE,"C")):
            box(267+width*x0,y-17,width*span,19,col)
            label(267+width*(x0+span/2),y-11,f"{token}   {100*span:.1f}%",8.9,WHITE,True,"center")
    label(267,11,"Mean token length  %.3f bits"%(18*p+28*(1-p)),8.25,MUTED)
    d.c.save()


def clocks():
    start("clocks", 204)
    label(1, 190, "A   Cartesian anchors", 10, INK, True)
    label(193, 190, "B   Time and transverse position", 10, INK, True)
    line(170, 7, 170, 198)
    walkers=[(0,0,"CBCBBCCB",TEAL), (1,3,"BBCBC",BLUE), (2,6,"CBBCBB",RUST)]
    xy = lambda t,z:(42+4.75*z,33+4.75*(4*t-z))
    tz = lambda t,z:(222+32*t,32+13*z)
    for i in range(9):
        a,b=-1.5,11.5
        # Limit the diagonal rulings to the plotting rectangle.
        limit_lo=max(a,4*i-30)
        limit_hi=min(b,4*i+3)
        path([xy(i,limit_lo),xy(i,limit_hi)],GREY,.7)
        if i%2==0:
            x,y=xy(i,limit_hi)
            label(x+5,y-2.7,f"t = {i}",7.9,MUTED)
        path([tz(i,0),tz(i,10)],GREY,.6)
        label(tz(i,0)[0],18,i,8,MUTED,False,"center")
    for z in range(0,11,2):
        path([tz(0,z),tz(8,z)],GREY,.6)
        label(214,tz(0,z)[1]-2.6,z,8,MUTED,False,"right")
    occupied=set()
    for t,z,word,col in walkers:
        a=[(t,z)]
        for tok in word:
            t+=1
            z+=tok=="B"
            a.append((t,z))
        assert occupied.isdisjoint(a)
        occupied.update(a)
        for func in (xy,tz):
            pts=[func(*p) for p in a]
            path(pts,col,1.75)
            for u in pts[1:]:
                node(*u,2,col)
            node(*pts[0],3,col,1.55)
    label(8,5,"Time lines  x + y = 4t",8.3,MUTED)
    label(193,170,"z",8.6,INK,True)
    label(487,29,"t",8.6,INK,True)
    label(348,4,"Integer time",8.2,MUTED,False,"center")
    d.c.save()


def tubes():
    start("tubes",220)
    line(240, 7, 240, 216)
    label(1,207,"A   Sixteen expanding arms",9.8,INK,True)
    label(253,207,"B   Two endpoint adjustments",9.8,INK,True)
    P=lambda x,y:(151+4.94*x,58+4.94*y)
    x,y=0,0
    pts=[P(x,y)]
    for i in range(16):
        dx,dy=[(0,1),(-1,0),(0,-1),(1,0)][i%4]
        x+=dx*(17+i); y+=dy*(17+i)
        pts.append(P(x,y))
    assert (x,y)==(8,-8)
    for j,(a,b) in enumerate(zip(pts,pts[1:])):
        path([a,b],TEAL,1.38)
        if j<4 or j>=12:
            direction(a,b,TEAL,.48,3.7)
        node(*b,1.8,RUST)
    node(*pts[0],3.1,INK,1.4)
    path([P(8,-8),P(8,27)],BLUE,1.8)
    d.arrow(P(8,25),P(8,27),BLUE,4.9,1.6)
    label(199,180,"exit",8.7,BLUE,True)
    label(4,3,"Successive lengths from 17w to 32w",8.3,MUTED)
    p=probability()
    origin=(324,38)
    target=(426,78)
    corner=(origin[0],target[1]+(target[0]-origin[0])*(1-p/2))
    circle(*target,24,d.LINE,.8)
    path([origin,target],GREY,.85,[2,2])
    for i,(a,b,col) in enumerate(((origin,corner,BLUE),(corner,target,TEAL))):
        path([a,b],col,1.75)
        direction(a,b,col,.55,4.8)
    node(*origin,2.9,INK)
    node(*corner,2.7,BLUE)
    node(*target,3.3,RUST)
    label(324,23,"Uncorrected",8.4,INK,False,"center")
    label(318,106,"Adjust",8.4,BLUE,True,"right")
    label(318,94,"duration",8.4,BLUE,True,"right")
    label(371,151,"Adjust",8.4,TEAL,True)
    label(371,139,"B count",8.4,TEAL,True)
    label(458,77,"Target",8.5,RUST,True)
    label(405,40,"Error bound",8.1,MUTED)
    path([(426,54),(426,50)],d.LINE,.75)
    label(253,3,"Only a bounded endpoint error is carried forward.",8.3,MUTED)
    d.c.save()


def folded():
    start("fold", 189)
    for n in (1,2):
        line(168*n,27,168*n,185)
    for i,(title,delta,dy) in enumerate((("A   Two clearances",0,0),
                                         ("B   Lower crossing",2,0),
                                         ("C   Upper crossing",0,2))):
        off=168*i
        label(off+4,175,title,9.6,INK,True)
        p=lambda x,y: (off+19+10.7*x,38+10.7*y)
        paths=[(TEAL,[(0,0),(0,5),(5+delta,5),(5+delta,10),(10+delta,10)]),
               (BLUE,[(4/128,-3/128),(6,-3/128),(6,9+dy),(11,9+dy)])]
        for col,pts in paths:
            line_pts=[p(*a) for a in pts]
            path(line_pts,col,1.8)
            for a,b in zip(line_pts,line_pts[1:]):
                direction(a,b,col,.56,4.1)
            node(*line_pts[-1],2.65,col)
        node(*p(0,0),3.3,INK,1.5)
        if i:
            z=p(6,5 if i==1 else 10)
            node(*z,4.4,RUST,2.3)
        else:
            for a,b in (((5,5),(6,5)),((8,9),(8,10))):
                path([p(*a),p(*b)],RUST,.95,[2,1])
            label(off+73,80,"g",8.4,RUST,True)
            label(off+111,138,"g",8.4,RUST,True)
    for x,col,txt in ((5,TEAL,"Older arm, traced backwards"),(203,BLUE,"New arm"),(339,RUST,"Forbidden common anchor")):
        line(x,11,x+15,11,col,2)
        label(x+21,8,txt,8.25,MUTED)
    d.c.save()


def stages():
    start("stages",140)
    for i in range(1,4):
        line(126*i, 25, 126*i, 137)
    for j in range(4):
        old, new = j//2, j%2
        off=126*j
        label(off+62,126,f"x = {old}     y = {new}",9.2,INK,True,"center")
        point=lambda x,y:(off+27+23*x,55+23*y)
        for x in range(4):
            path([point(x,-1),point(x,2)], GREY,.58)
        for y in range(-1,3):
            path([point(0,y),point(3,y)], GREY,.58)
        for col,pts in [(TEAL,[(0,0),(2,0) if old else (0,2),(2,2)]),
                        (BLUE,[(1,-1),(1,1) if new else (3,-1),(3,1)])]:
            coords=[point(*z) for z in pts]
            path(coords,col,2.1)
            for a,b in zip(coords,coords[1:]):
                direction(a,b,col,.39 if j==3 else .55,4.3)
            node(*coords[0],3.4,col,1.65)
            node(*coords[-1],2.8,col)
        if old*new:
            node(*point(1,0),4.45,RUST,2.2)
    label(3,6,"Old",8.6,TEAL,True)
    label(25,6,"and",8.6,MUTED)
    label(47,6,"new",8.6,BLUE,True)
    label(72,6,"stages advance by the same two coordinate increments.",8.5,MUTED)
    label(440,6,"Collision",8.55,RUST,True,"center")
    d.c.save()


if __name__ == "__main__":
    for draw in (renewal,clocks,tubes,folded,stages):
        draw()
