"""Local certificates for an outward excursion along a road and a parallel
return. No use of the earlier enumeration of one-, two-, or three-site
instances. Offsets give one possible exit time and need not be minimal.
"""
import io,contextlib
from collections import Counter
from hashlib import sha256
from junction import D,rot,plus,times,sub,trace,need,norm,read_steps,seeds,W
import monotone

PAD=144
SPAN=320
OFFSET=(-37,-37)
zero=(13,14,27,89)
cl= {15:13539,45:12235,46:10909,47:10953,57:11013,72:51063}
back={0:8083-104,15:9250,45:9042-208,46:9142-104,47:9142-104,57:9142-208,61:33975-832}

def step(p,h,w):
    (x,y,a),v=trace(w)
    return plus(p,rot((x,y),h)),(h+a)%4,max([norm(q) for q in v]+[abs(x)+abs(y)])

def disk(seq,p,h):
    radius=norm(p)
    for word in seq:
        (x,y,a),v=trace(word)
        radius=max(radius,max((norm(plus(p,rot(q,h))) for q in v),default=0))
        p,h=plus(p,rot((x,y),h)),(h+a)%4
    return max(radius,norm(p))

def marker(i):
    x,y,_=trace(W[:i])[0]
    return x,y
def reverse():
    p=times(-PAD,D)
    ink=seeds(p,0)|{marker(72)}
    need(len(ink)==14)
    q,h,w,_=read_steps(p,0,104*PAD,ink)
    need(q==(0,0) and not h and w==W*PAD)
    v,d,u,s=read_steps(q,h,51118,ink)
    need(v==OFFSET and d==2 and u[:72]==W[:72] and u[72]=='1' and W[72]=='0')
    need(max(map(norm,s|{v}))==86)
    o,z,r,_=read_steps(v,d,104*PAD,ink)
    need(z==2 and r==W*PAD and o==plus(p,OFFSET))
    # Only the 13 original requirements and one extra black.
    need(set(monotone.verify(w+u+r)[2])==
         set(monotone.verify(W*5)[2])|{PAD*104+72})
    return u

def make(f,g,u,kind,i,span=SPAN,show=True):
    # Incoming heading 0. A is a through road with a turn off its
    # return. B starts at a bend or at F and reflects at the end.
    before=kind=='B'
    origin=before and not i
    old=(0,0) if origin else times(-PAD,D)
    base=f if origin else (g[i][0] if before else '')
    init=set() if origin else seeds(old,0)
    leading='' if origin else W*PAD
    if before and i:init.add(marker(i))
    a,h,base_rad=step((0,0),0,base)
    need(base_rad<=72)
    tip=plus(a,rot(times(span,D),h))
    init.add(plus(tip,rot(marker(72),h)))
    target=plus(a,rot(OFFSET,h))
    if before:
        # Last 32 return cycles are part of the checked exit word.
        b=32
        delay=back.get(i,0)
    else:
        b=0
        delay=cl[i] if i in cl else len(g[i][0])
        init.add(plus(target,rot(marker(i),2)))
    prefix=leading+base+W*span+u+W*(span-b)
    ink=set(init)
    y,d,w,_=read_steps(old,0,len(prefix),ink)
    need(w==prefix and d==(h+2)%4 and y==plus(target,rot(times(b,D),h)),kind,i,'approach')
    q,heading,v,s=read_steps(y,d,104*b+delay,ink)
    bound=max(map(norm,s|{q}))
    need(bound<=284,'corner radius')
    if before and i==0:need(h==3 and heading==0)
    elif before and i==61:need(h==0 and heading==1)
    elif before:need(h in (1,3) and heading==(h+2)%4)
    else:need(heading==(1 if i in cl else 3))
    p,last,tail,sites=read_steps(q,heading,104*PAD,ink)
    need(tail==W*PAD and last==heading and p==plus(q,rot(times(PAD,D),heading)))
    first=set(monotone.verify(prefix+v+tail)[2])
    expected=set() if origin else set(monotone.verify(W*5)[2])
    if before and i:expected.add(len(leading)+i)
    expected.add(len(leading)+len(base)+span*104+72)
    if not before:expected.add(len(prefix)+i)
    need(first==expected and len(init)==len(first))
    # W rays outside the sample cannot meet an earlier compact word.
    need(max(norm(a),norm(target),norm(q))<=150)
    need(4*PAD-150-15>284 and 4*(span-PAD)-150-86>284)
    if show:print(kind,i,h,heading,b,len(v),*q,bound,sha256(v.encode()).hexdigest())
    return heading,v
def main():
    with contextlib.redirect_stdout(io.StringIO()):f,g=monotone.words()
    u=reverse()
    print('U',len(u),*OFFSET,sha256(u.encode()).hexdigest())
    left=[i for i,(_,h) in g.items() if h<0]
    right=[i for i,(_,h) in g.items() if h>0]
    need(set(left)|{72}==set(cl))
    for i in zero:
        p,h,r=step((0,0),0,g[i][0])
        need(p in (D,times(2,D)) and h==0 and r<=15)
    counts=Counter()
    for label,pool in [('A',left+right+[72]),('B',[0]+left+right+[61])]:
        for i in pool:
            head,v=make(f,g,u,label,i)
            if not i:counts['F']+=1
            else:counts['forward' if label=='A' or i==61 else 'back',head]+=1
    print('through and back weights',dict(counts))
    need(counts=={('forward',1):7,('forward',3):7,('back',1):5,('back',3):7,'F':1})
    print('OK')

if __name__=='__main__':main()
