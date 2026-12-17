"""Check a folded outgoing ray beside the *finite* end of an old W ray.

The old pattern's start is arbitrary. Carry an integer interval of possible
starts and split it only when probing a site in the old strip. No reliance
on a preselected period alignment or an infinite old ray.
"""
from collections import defaultdict
from functools import lru_cache
import sys
W='10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110'
STEP=[(0,1),(1,0),(0,-1),(-1,0)]
GOOD={(W*2)[i:i+8] for i in range(104)}
PHASES=[14,27,32,60,61,62,75]
def check(ok,why):
    if not ok:raise ValueError(why)
def step(x,y,h,b):
    h=(h+1-2*b)%4
    dx,dy=STEP[h]
    return x+dx,y+dy,h
def prepare():
    pos=[];rx=ry=rh=0;table=defaultdict(list)
    for i,ch in enumerate(W):
        pos.append((rx,ry,rh))
        t=ry%2
        table[rx+ry,t].append((i+104*((t-ry)//2),int(ch)))
        rx,ry,rh=step(rx,ry,rh,int(ch))
    check((rx,ry,rh)==(-2,2,0),'period drift')
    out={}
    for k,v in table.items():
        seq=sorted(v)
        check([b for _,b in seq]==[i%2 for i in range(len(seq))],'alternation')
        t,b=seq[-1];out[k]=(t,1-b)
    check(len(out)==22,'visited classes')
    choices=[];board={}
    for j in range(-728,104):
        q,i=divmod(j,104)
        a,b,h=pos[i];x,y=a-2*q,b+2*q
        bit=int(W[i])
        if j>=0:
            code=(W+W[:i])[-7:]
            if (x,y) not in board:
                check(bit==0,'no new black')
                if code+'1' in GOOD:choices.append((i,(x,y,h),code,board.copy()))
        check(board.get((x,y),bit)==bit,'ray')
        board[x,y]=1-bit
    check([r[0] for r in choices]==PHASES,'admissible phases')
    return out,choices
def test(shift,parity,allowance,table,choices,verbose=False,phase=None):
    # In the incoming frame the outgoing phase-zero position Z satisfies
    # Z_x+Z_y=shift-4, Z_y=parity mod 2. Its actual y translation is absorbed
    # in the free integer start of the incoming trace.
    @lru_cache(None)
    def last(x,y):
        yy=parity-y
        k=(shift-4-x-y,yy%2)
        if k not in table:return None
        t,b=table[k]
        return t+104*(yy//2),b
    stats=[0,0,0,0,0] # entered, max depth, low f, high f, endpoint splits
    for i,p,code,board in choices:
        x,y,h=p
        check(last(x,y) is None,'initial change lies off old strip')
        # The upper and lower endpoints None are +infinity and -infinity.
        # Each declaration is a NEW black read if the site was never visited.
        work=[(*step(x,y,h,1),code[1:]+'1',1,{(x,y):0},None,None,'1')]
        stats[0]+=1
        while work:
            x,y,h,buf,spent,known,lo,hi,word=work.pop()
            stats[0]+=1
            n=len(word);stats[1]=max(stats[1],n)
            stats[2]=min(stats[2],y-x)
            stats[3]=max(stats[3],y-x)
            check(n<400 and y-x>=-20, ('unresolved',shift,parity,i,n,x,y,spent,lo,hi,word))
            colour=known.get((x,y),board.get((x,y)))
            options=[]
            if colour is not None: options=[(colour,0,lo,hi)]
            else:
                a=last(x,y)
                if a is None: options=[(0,0,lo,hi),(1,1,lo,hi)]
                else:
                    t,b=a
                    cut=t if phase is None else t-(t-phase)%104
                    if lo is None or lo<=cut:
                        options.append((b,0,lo,cut if hi is None else min(hi,cut)))
                    if hi is None or hi>cut:
                        lower=cut+(1 if phase is None else 104)
                        if lo is not None:lower=max(lo,lower)
                        options.extend([(0,0,lower,hi),(1,1,lower,hi)])
                    stats[4]+=len(options)==3
            for b,c,l,r in options:
                nxt=buf+str(b)
                if nxt in GOOD and spent+c<=allowance:
                    work.append((*step(x,y,h,b),nxt[1:],spent+c,known|{(x,y):1-b},l,r,word+str(b)))
    if verbose:print(shift,parity,*stats,flush=True)
    return stats
if __name__=='__main__':
    table,choices=prepare()
    budget=int(sys.argv[1]) if len(sys.argv)>1 else 20
    # Optional: deliberately use the maximum residual at all shifts, even
    # where the actual reversal costs more.
    ext=int(sys.argv[2]) if len(sys.argv)>2 else 22
    signed = '--both' in sys.argv
    shifts = [i*d for d in range(12,ext+1,2) for i in ((-1,1) if signed else (-1,))]
    phase=64 if '--start64' in sys.argv else None
    def maximum(d,b):
        if '--mixed' in sys.argv and (d,b)!=(-12,1):return budget-16
        return budget-15
    if '--mixed' in sys.argv:
        print('Subtract another unit, except at (-12,1). Start phase:',phase)
    print('budget',budget,'remaining',budget-15, 'all even |shift|=12..',ext, 'both signs' if signed else 'negative')
    print('shift parity nodes max-depth min-f max-f splits')
    rows=[test(d,b,maximum(d,b),table,choices,True,phase) for d in shifts for b in range(2)]
    print('ok',sum(a[0] for a in rows),max(a[1] for a in rows),min(a[2] for a in rows),max(a[3] for a in rows))
