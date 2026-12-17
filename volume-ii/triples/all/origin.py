"""Check each residual root against the dimension and coordinates of its parent.

This supplements, and does not replace, re-execution of the main partitions.
All arithmetic is integral. Projection ignores the new (last) movable site.
"""
from pathlib import Path
import hashlib, struct
from itertools import combinations
from work import need


def vec(a,m):
    u=2 if a>0 else -2
    v=u if abs(a)==1 else -u
    return (u if m&1 else 0,v if m&1 else 0,u if m&2 else 0,v if m&2 else 0)


def cone(row,d,xy):
    """Require the parent sites to be a nonnegative integral translate."""
    z=tuple(x-y for x,y in zip(xy,row[:4],strict=True))
    moves=[vec(*row[4+3*j:6+3*j]) for j in range(d)]
    if not d: steps=[]
    elif d==1:
        u=moves[0]
        i=next(k for k in range(4) if u[k])
        steps=[z[i]//u[i]]
    else:
        u,v=moves
        for i,j in combinations(range(4),2):
            den=u[i]*v[j]-u[j]*v[i]
            if den:
                steps=[(z[i]*v[j]-z[j]*v[i])//den,(z[j]*u[i]-z[i]*u[j])//den]
                break
        else: raise ValueError(('dependent shifts',row))
    need(all(n>=0 for n in steps) and
         all(t==sum(n*w[i] for n,w in zip(steps,moves,strict=True)) for i,t in enumerate(z)),
         'parent cone',row,d,xy,steps)


def check(path,kind,d,tab,width,roots):
    seen=set()
    rows=[tuple(map(int,l.split()[1:])) for l in path.read_text(encoding='ascii').splitlines() if l.startswith('U ')]
    for raw,(s,gap) in zip(rows,roots,strict=True):
        g=raw[0]
        need(0<=g<len(tab)//width and raw not in seen,'duplicate or out of bounds',kind,path,raw)
        seen.add(raw)
        row=struct.unpack_from('<10h' if width==20 else '<14h',tab,width*g)
        if kind in ('outer','inner'):need(raw[5:9]==row[:4],'sweep representative',kind,path,raw,row)
        cone(row,d,s[:4])
        axes=[row[4+3*j:6+3*j] for j in range(d)]
        for a,m,h in gap:
            need(h==1 and 0<abs(a)<=2 and 0<m<=7 and
                 (m==4 or (a,m&3) in axes),'non-parent displacement',kind,path,raw,row)
        yield row


def load_plans(folder,d,expected,width=20):
    tab=(Path(folder)/f'd{d}.bin').read_bytes()
    need((len(tab),hashlib.sha256(tab).hexdigest())==(width*expected[0],expected[1]),'parent table',d)
    return tab
