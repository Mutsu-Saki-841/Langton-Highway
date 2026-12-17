"""Tests of a next departure near a q<=17 short connection.

The input frame has the candidate next departure E at a phase-zero boundary
with incoming heading north. The previous connection B begins its last W^7
at Z facing south. A reversal D between B and E is far from both of them.
"""
from collections import Counter
from pathlib import Path
import gzip
import sys
from replay import check, W, GOOD, PHASES, step


def heads():
    x,y,h=14,-14,0
    known={}
    first={}
    for j,b in enumerate(8*W):
        if j>=728 and j-728 in PHASES:
            yield j-728,(x,y,h),(8*W)[j-7:j],known.copy(),first.copy()
        first.setdefault((x,y),int(b))
        check(known.get((x,y),int(b))==int(b),"history")
        known[x,y]=1-int(b)
        x,y,h=step(x,y,h,int(b))


def turns(cost,as_a=False):
    for part in range(3):
        f=Path(__file__).resolve().parent/f"q20/leaves-{part}.txt.gz"
        for line in gzip.open(f,'rt'):
            p,h,c,t,s=line.split()
            if int(c)==cost and (int(h)==2)==as_a:
                yield int(p),int(h),W[:int(p)]+s[:-728]


def move_grid(x,y,h,word):
    trail=[]
    for b in word:
        trail.append((x,y,int(b)))
        x,y,h=step(x,y,h,int(b))
    return x,y,h,trail


def old_grid(h,body):
    """Build B at Z=(0,0); only use the box [-60,60] x [-140,140] in d,f."""
    heading=(2-h)%4
    k=80
    x,y,u,trace=move_grid(0,0,heading,W*k+body)
    check(u==2,"B outgoing")
    middle=trace[104*k:]
    a,b=trace[104*k][:2]
    start=((a-x)+(b-y),(b-y)-(a-x))
    check(max(max(abs(i+j-x-y),abs(j-i-y+x)) for i,j,_ in middle)<=35,"body radius")
    _,_,_,tail=move_grid(x,y,u,W*k)
    board={}
    for i,j,z in trace+tail:
        xy=i-x,j-y
        check(board.get(xy,z)==z,"old geometry")
        board[xy]=1-z
    return board,start


def project(template,d,g):
    check((d+g)%2==0,'orientation parity')
    a,b=(d-g)//2,(d+g)//2
    return {(i+a,j+b):z for (i,j),z in template.items() if -20<=j-i+g<=40 and -36<=i+j+d<=36}


def probe(phase,p,code,known,first,old,allow):
    x,y,h=p
    for xy,b in first.items():
        if xy in old and old[xy]!=b:
            return 0,0
    if old.get((x,y),1)!=1 or ((x,y) not in old and allow==0):
        return 0,0
    todo=[(*step(x,y,h,1),code[1:]+'1',{(x,y):0},1,int((x,y) not in old))]
    depth=0
    nodes=1
    while todo:
        x,y,h,code,overlay,n,c=todo.pop()
        depth=max(depth,n)
        nodes+=1
        check(n<300 and -20<=y-x<=40 and -36<=x+y<=36,("unresolved",phase,n,x,y))
        colour=overlay.get((x,y),known.get((x,y),old.get((x,y))))
        for b in (0,1):
            if colour is not None and colour!=b:
                continue
            cost=c+int(colour is None and b)
            if cost<=allow and code+str(b) in GOOD:
                todo.append((*step(x,y,h,b),code[1:]+str(b),overlay|{(x,y):1-b},n+1,cost))
    return depth,nodes


def check_all(q,shift,allow,as_a=False):
    variants=list(heads())
    count=nodes=depth=sheets=0
    summary=Counter()
    straight=set()
    for p,h,body in turns(q,as_a):
        template,(delta_d,delta_f)=old_grid(h,body)
        if h==0:
            straight.add(-delta_d)
        else:
            check(h in (1,3) or as_a and h==2,"non-reversal")
        # Current band centre is -2. The previous, reversed, band has
        # centre -2-shift and the phase-zero origin is 2 rows lower.
        d=-4-shift
        check(abs(d)<=28,'old transverse coordinate')
        all_cases=[]
        for g in range(-96,97,2):
            count+=1
            old=project(template,d,g)
            all_cases.append(old)
            for variant in variants:
                dep,nn=probe(*variant,old,allow)
                nodes+=nn
                depth=max(depth,dep)
                summary[dep]+=1
        check(all_cases[0]==all_cases[2] and all_cases[1]==all_cases[3] and
              all_cases[-1]==all_cases[-3] and all_cases[-2]==all_cases[-4],"far offsets")
        sheets+=1
    check(sheets==(1 if as_a else {11:1,13:10,14:33,15:52,16:162,17:461}[q]),"turn count")
    check(straight==(set() if as_a else {11:{-2},13:{-2,-4,6},14:{-4,6,8},15:{-6,6,8,10},
                 16:{-6,0,2,4,6,8,10,12},17:{-8,-6,-4,0,2,4,6,8,10,12,14}}[q]),"shifts")
    print("A" if as_a else "B",q,shift,allow,sheets,count,depth,nodes,sorted(straight),flush=True)


if __name__=="__main__":
    total=int(sys.argv[1]) if len(sys.argv)>1 else 44
    check(total in (44,45,46,47),"sum bound")
    print("old | q | band spacing | allowance | turns | offsets | longest | nodes | straight shifts")
    for q in [11,13,14,15,16,17]:
        for i in range(total-30-q+1):
            check_all(q,12+2*i,total-30-q-i)
    if total==47:
        check_all(11,-14,0)
        check_all(15,24,1,as_a=True)
    print("No old track", [probe(*v,{},total-41)[0] for v in heads()])
