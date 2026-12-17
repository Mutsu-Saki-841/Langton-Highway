"""Independent raw-gap verification, grouping two turns. No 8-word condition."""
import sys

def check(bounds):
    board={(0,-1):0}
    checked=0
    for k,bound in enumerate(bounds[1:],1):
        checked=0
        def visit(x,y,up,n,m):
            nonlocal checked
            checked+=1
            if x+y==2*m+2:
                if up!=1:raise ArithmeticError('record direction')
                m+=1
                if m==k:raise ArithmeticError('early record')
            if n+(2*m+2-x-y)+bounds[k-1-m]>=bound:return
            old=board.get((x,y))
            for turn in ((old,) if old is not None else ((0,) if x+y>=0 else (0,1))):
                # From north white turns east, black west. From south reverse both.
                u=up if turn==0 else -up
                board[x,y]=1-turn
                pos=(x+u,y)
                seen=board.get(pos)
                for b in ((seen,) if seen is not None else ((0,) if x+y+u>=0 else (0,1))):
                    v=-u if b==0 else u
                    board[pos]=1-b
                    visit(x+u,y+v,v,n+2,m)
                if seen is None:del board[pos]
                else:board[pos]=seen
            if old is None:del board[x,y]
            else:board[x,y]=old
        visit(0,0,1,0,0)
        if board!={(0,-1):0}:raise ArithmeticError('restoration')
        print(k,bound,checked,flush=True)

if __name__=='__main__':
    check([0,10,38,68,120 if '--full' in sys.argv else 114])
