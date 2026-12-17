"""List the possible first two seed contacts for an eastward record
with >=39 past steps, then rotate the starting direction to north.
The last two contacts will be unrestricted after the second.
"""
import sys
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from first import ahead,backwards,options,need
def heads():
    counts=Counter();pairs=set()
    for j,k in options():
        P,b,_,board=ahead((j,k),k+1)
        n,_,_=backwards(board,39)
        counts[n]+=1
        if n<39:continue
        u,v=P[j]*1j,P[k]*1j
        row=tuple(int(a) for a in (u.real,u.imag,v.real,v.imag))
        need(row not in pairs)
        pairs.add(row)
        yield j,k,*row
    need(counts==Counter({39:44,2:26,6:29}))
if __name__=='__main__':
    for row in heads():print(*row)
