"""Two short boundary checks for the transverse delay bound.

The first test has no limit on the number of black imports.
The second uses the 316 independently generated U heads of periods/.
"""
import hashlib
from pathlib import Path

from replay import W,GOOD,step,check,runup


def entry():
    """A signed import ceiling of -3 prevents a level-6 record through t=80."""
    data=runup()
    summary={}
    for p,(x0,y0,h0,past) in data.items():
        for sign in (1,-1):
            if sign*(x0+y0+2)>-3:
                continue
            board={(x0,y0):0}
            counts=[0]*81

            def walk(x,y,h,u,t):
                counts[t]+=1
                height=sign*(x+y+2)
                check(height<6 and y-x>=-80,'record or missing history')
                if t==80:
                    return
                z=x,y
                last=board.get(z)
                old=board.get(z,past.get(z))
                for b in (0,1):
                    if old is not None and b!=old:
                        continue
                    if old is None and b and height>-3:
                        continue
                    w=u+str(b)
                    if w in GOOD:
                        board[z]=1-b
                        walk(*step(x,y,h,b),w[1:],t+1)
                if last is None:
                    board.pop(z,None)
                else:
                    board[z]=last

            walk(*step(x0,y0,h0,1),W[p-6:p]+'1',1)
            summary[p,sign]=sum(counts)
            print('phase, sign, states, states at t=80',p,sign,sum(counts),counts[80])
    check(summary=={(14,-1):193875,(27,-1):3,(61,1):491850,(75,1):200983},'entry')


def physical(phrase):
    """Only upper half-plane first visits, revisits and the height ceiling."""
    x=y=h=0
    board={}
    for c in phrase:
        b=int(c)
        if x+y>1 or board.get((x,y),0 if x+y>=0 else b)!=b:
            return False
        board[x,y]=1-b
        x,y,h=step(x,y,h,b)
    return True


def exit_delay():
    path=Path(__file__).resolve().parents[1]/'periods'/'heads-certified.txt'
    text=path.read_text(encoding='ascii')
    check(hashlib.sha256(text.encode('ascii')).hexdigest()==
          '636bd0debf9f9fe42e84faabfac7b6ccb7338daf60fd35340333303e8fe81653','heads')
    heads=text.splitlines()
    U='00001000011110100001'
    check(len(heads)==316 and all(len(s)==62 and s.startswith(U) for s in heads),'U heads')
    for sign,h0,bound in ((-1,0,24),(1,2,40)):
        z=[]
        x=y=0
        h=h0
        for c in W:
            z.append((x+y,h))
            x,y,h=step(x,y,h,int(c))
        check(x+y==0 and h==h0,'outgoing')
        peak=max(d for d,g in z)
        phases={}
        for j in range(bound+1):
            for k,(d,g) in enumerate(z):
                phases.setdefault((j,g,(2*W)[k:k+62-j]),[]).append((k,d))
        found=[]
        for i,s in enumerate(heads):
            x=y=h=0
            for j in range(bound+1):
                for k,d in phases.get((j,h,s[j:]),[]):
                    if x+y-d+peak>1:
                        continue
                    if physical(s[:j]+(5*W)[k:k+416]):
                        found.append((j,i,k))
                x,y,h=step(x,y,h,int(s[j]))
        print('sign, first possible (delay, head, phase)',sign,min(found))
        check(min(found)[0]==bound,'exit')


if __name__=='__main__':
    entry()
    exit_delay()
