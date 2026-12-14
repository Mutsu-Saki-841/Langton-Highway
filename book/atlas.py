"""Rebuild the mathematical plates from the white board. Run in book/."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
W,H=198*mm,276*mm
out=Path(__file__).resolve().parent/'src'
q=set();d=0;x=y=0
path=[]; movement=[(0,1),(1,0),(0,-1),(-1,0)]
states={}
for t in range(9977+104*21+1):
    if t in (128,1024,4096,9977,9977+104*21):states[t]=q.copy()
    path.append((x,y))
    d=(d+1-2*((x,y) in q))%4
    q^={(x,y)}
    dx,dy=movement[d]
    x+=dx;y+=dy
assert path[9977]==(-15,10) and path[-1]==(-57,-32)
navy='#0A2232';chalk='#F7F2E3';aqua='#67C6C6';gold='#FFBE59'
def plate(name,w,h):
    c=Canvas(str(out/(name+'.pdf')),pagesize=(w,h),invariant=1,pageCompression=1)
    c.setTitle("Langton's Ant | "+name)
    c.setAuthor("群星")
    return c
def ink(col):c.setFillColor(HexColor(col))
def line(col,k=.4):c.setStrokeColor(HexColor(col));c.setLineWidth(k)
def label(x,y,s,size=9,col=aqua):
    ink(col);c.setFont('Courier',size);c.drawString(x,y,s)
def grid(x,y,s,x1,y1,x2,y2,col):
    line(col,.23)
    for i in range(x1,x2+1):
        c.line(x+s*i,y+s*y1,x+s*i,y+s*y2)
    for j in range(y1,y2+1):
        c.line(x+s*x1,y+s*j,x+s*x2,y+s*j)
def route(x,y,s,points,col,weight):
    line(col,weight)
    c.setLineJoin(1);c.setLineCap(1)
    p=c.beginPath()
    p.moveTo(x+points[0][0]*s,y+points[0][1]*s)
    for i,j in points[1:]:p.lineTo(x+i*s,y+j*s)
    c.drawPath(p)
c=plate('board',W,H)
ink(navy);c.rect(0,0,W,H,fill=1,stroke=0)
x,y,s=361,346,5.34
grid(x,y,s,-69,-44,40,31,'#1B3849')
for i,j in sorted(states[12161]):
    ink(chalk if i>=-19 else aqua)
    c.rect(x+s*i+.31,y+s*j+.31,s-.62,s-.62,fill=1,stroke=0)
route(x+s/2,y+s/2,s,path[9977:],gold,1.24)
for i,j in [path[-1],path[9977]]:
    px=x+(i+.5)*s;py=y+(j+.5)*s
    ink(gold);line(navy,1.5);c.circle(px,py,4.6,fill=1,stroke=1)
line(gold,.5);c.line(191,176,266,176);c.line(191,176,155,212)
label(191,185,'104 STEPS',10.5,gold)
label(191,163,'(-2, -2)',9)
label(58,485,'t = 12 161',9.8)
line('#4E7582',.6);c.line(58,90,W-58,90)
label(385,59,'DISCRETE DYNAMICS',10.1)
c.save()
for k,(t,board) in enumerate(states.items(),1):
    c=plate('journey'+str(k),436,182)
    xmin,xmax,ymin,ymax=min(i for i,j in board),max(i for i,j in board),min(j for i,j in board),max(j for i,j in board)
    s=min(23,362/(xmax-xmin+1),162/(ymax-ymin+1))
    x=218-(xmin+xmax+1)*s/2;y=91-(ymin+ymax+1)*s/2
    for i,j in sorted(board):
        ink(navy if i>=-19 else '#08777A')
        c.rect(x+s*i+.23,y+s*j+.23,s-.46,s-.46,fill=1,stroke=0)
    route(x+s/2,y+s/2,s,path[max(0,t-104):t+1],'#D1742D',1.2)
    ink('#BD4F15');c.circle(x+(path[t][0]+.5)*s,y+(path[t][1]+.5)*s,2.5,fill=1,stroke=0)
    c.save()

c=plate('cycle',436,117)
points=path[9977:10082]
s=11
x0=218-s*(max(i for i,j in points)+min(i for i,j in points))/2
y0=58-s*(max(j for i,j in points)+min(j for i,j in points))/2
grid(x0,y0,s,-29,-5,-2,20,'#D3DFDF')
route(x0,y0,s,points,navy,1.6)
for i,j in (points[0],points[-1]):
    ink('#CB611C');c.circle(x0+i*s,y0+j*s,3.1,stroke=0,fill=1)
c.save()
