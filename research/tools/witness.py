"""Small independent checker for the positive families. Python 3.10+, stdlib.

This file never imports or executes the exhaustive C++ program. See Sections
2 and 3 of the paper for the two inductions justified by the finite tests.
"""
from csv import DictReader
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
W = bytes(map(int, '10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110'))
P = len(W)
GOOD = {(W+W)[i:i+10] for i in range(P)}
V = ((0,1),(1,0),(0,-1),(-1,0))
MOTIF=bytes((0,1,0,1,0))
SHORT5=(517,290,299,299,285,356,976,339,852,310,312,309,309,498,599,504,299)
LONG5=(3060,2599,3024,2637,2532,2998,2861,3183,2873,3992)


def require(test, reason):
    if not test:
        raise ValueError(reason)


def trace(mask, x, y, n):
    """Store pre-read locations, incoming headings, and colours."""
    ink = {(x+i%4, y+i//4) for i in range(16) if mask & (1<<i)}
    u=v=d=0
    bits=bytearray()
    visits=[]
    for _ in range(n):
        visits.append((u,v,d))
        z=(u,v)
        if z in ink:
            bits.append(1)
            ink.remove(z)
            d=(d-1)%4
        else:
            bits.append(0)
            ink.add(z)
            d=(d+1)%4
        u+=V[d][0]
        v+=V[d][1]
    visits.append((u,v,d))
    return bytes(bits),visits,ink


def verify(mask,x,y,E,S,D,dx,dy,c=0,delay=0,extra=0,cross=0,k=0,F=None):
    bits,pos,ink = trace(mask,x,y,S+P)
    require(bits[S:]==W and 0<=S-E<P, 'phase')
    u,v,d=pos[S]
    require(pos[-1]==(u+dx,v+dy,d) and abs(dx)==abs(dy)==2, 'motion')
    require(bits[E:S]==bits[E+P:S+P], 'onset too early')
    require(E==0 or bits[E-1]!=bits[E-1+P], 'onset not minimal')
    bad={i for i in range(9,len(bits)) if bits[i-9:i+1] not in GOOD}
    require(len(bad)==D,'overlapping nonfactors')
    motif={i for i in range(4,len(bits)) if bits[i-4:i+1]==MOTIF}
    require(F is None or len(motif)==F,'five-bit motif count')
    # Undo the last tile. Compare the translated old ink with the new
    # ink on all future read rays, testing just their finite difference.
    old=ink.copy()
    start=set()
    for a,b,_ in pos[S:-1]:
        old.symmetric_difference_update({(a,b)})
        start.add((a,b))
    diff=ink ^ {(a+dx,b+dy) for a,b in old}
    for a,b in start:
        for r,t in diff:
            if (r-a)*dy==(t-b)*dx and (t-b)*dy>0 and (t-b)%2==0:
                raise ValueError('future interference')
    if not c:
        return
    # For all of the positive families the whole tail, including the
    # last mismatch, stays in one exterior. Thus no post-E crossings arise.
    w=4*k
    require(c>0 and all(-x-y-i%4-i//4>=c+w for i in range(16)
                        if mask>>i&1),'seed in inserted strip')
    tail=[-a-b for a,b,_ in pos[E-1:]]
    require((max(tail)<c and dx+dy>=0) or
            (min(tail)>=c+w and dx+dy<=0),'tail returns to strip')
    logs={c:[],c+w:[]}
    count=defects=fives=0
    for i,(a,b,_) in enumerate(pos[:E-1]):
        j=-a-b
        if c<=j<c+w:
            count+=1
            defects+=i in bad
            fives+=i in motif
        s,t,heading=pos[i+1]
        level=max(j,-s-t)
        if level in logs:
            logs[level].append((s-t,heading,bits[max(0,i-8):i+1]))
    require(logs[c]==logs[c+w] and len(logs[c])==cross, 'crossing sequences')
    require((count,defects)==(delay,extra),'strip increments')
    require(fives=={1:1,10:63}[k],'shortest motif increment')


def main():
    require(P==104 and (W+W).find(W,1)==P and len(GOOD)==84,'standard word')
    require(MOTIF not in W+W,'motif missing from highway')
    verify(0,0,0,9977,9977,4542,-2,-2,F=199)
    # The small connected witness, in its shorter Lean normalization.
    verify(0x1176,-42,-15,22875,22880,10308,-2,2,22,220,47,60,1,F=466)
    # The one singleton outside the ten pumped residue classes.
    verify(0x4238,-160,-131,149312,149312,64484,2,-2,F=3183)
    masks=set()
    deep=set()
    short=0
    with (HERE/'data'/'exceptional-branches.csv').open(encoding='ascii') as f:
        for row in DictReader(f):
            mask,x,y,E,S,D,dx,dy,c,delay,extra,cross,k = [
                int(row[col]) for col in 'mask bx by E S D dx dy c delay extra cross k'.split()]
            require(row['group']=='4x4' and int(row['all'])==delay,'domain')
            n=(-146-x)//2
            f=LONG5[n%10]+63*(n//10) if mask==0x4238 else SHORT5[short]
            verify(mask,x,y,E,S,D,dx,dy,c,delay,extra,cross,k,F=f)
            masks.add(mask)
            if mask==0x4238:
                require(x-y==-29 and x%2==0 and
                        (k,delay,extra)==(10,6912,1324),'long wave')
                deep.add((-146-x)//2)
            else:
                require((k,delay,extra)==(1,220,47),'short wave')
                short+=1
    require(len(masks)==18 and short==17 and deep==set(range(10))-{7}|{17},'branch list')
    print('PASS: blank orbit, connected seven-cell family, 17 short branches,')
    print('      ten long branches and the isolated n=7 case.')
    print('This checks witnesses, not exhaustion of the other placements.')


if __name__=='__main__':
    main()
