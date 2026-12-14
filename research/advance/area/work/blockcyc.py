from shortblocks import *
from fractions import Fraction
from collections import Counter
V={k:[]for k in L}
def find(num=12):
 s='DB'
 board={};numWords=Counter();best=Fraction(0);sol=[]
 def extend(pose,w):
    x,y,h=pose;updates=[]
    for b in w:
        point=x,y
        old=board.get(point)
        if old==b:
            undo(updates)
            return None,None
        board[point]=b;updates.append((point,old))
        h=(h+1-2*int(b))%4
        dx,dy=DIRECTIONS[h];x+=dx;y+=dy
    return (x,y,h),updates
 def undo(u):
    for point,old in reversed(u):
        if old is None:del board[point]
        else:board[point]=old
 start,_=extend((0,0,0),M+expand(s))
 def search(p,pose):
    nonlocal best
    numWords[len(p)]+=1
    val=Fraction(p.count('DB'),p.count('B'))
    if pose[-1]==0 and p[-1]!='D' and val>best:
        w=expand(p)
        if replay(M+w*6):
            sol.append((p,val,replay(w)[0]));print('new',sol[-1],flush=True);best=val
    if len(p)>=num:return
    for a in 'CDBA':
        q,u=extend(pose,L[a])
        if q is None:continue
        search(p+a,q)
        undo(u)
 search(s,start)
 print(numWords,best,flush=True)
if __name__=='__main__':find(16)
