"""Every finite physical word has at most seven zero-cost nonempty suffixes."""
from replay import W,check,step


def white():
    # Choose the initial heading east. After 9,977 steps it is north.
    x=y=0
    h=1
    board={}
    points=[]
    colours=[]
    start=9977
    for t in range(start+12*104+1):
        points.append((x,y,h))
        bit=board.get((x,y),0)
        board[x,y]=1-bit
        colours.append(str(bit))
        x,y,h=step(x,y,h,bit)
    check(''.join(colours[start:start+12*104])==12*W,'word')
    check(points[start]==(10,15,0),'phase')
    # A cut on the exact periodic part. Check that the predicted next
    # period starts beyond all preperiodic positions in the f direction.
    bound=max(y-x for x,y,h in points[:start])
    count=start+8*104
    check(min(y-x for x,y,h in points[count:count+104])>bound,'preperiod')
    # For future copies there is no contact with the preperiod. A site
    # appearing here and earlier appears in the previous two copies at
    # most, since a whole period advances f by 4 and the span is 10.
    phase=points[start:start+104]
    check(points[start+104]==(8,17,0),'displacement')
    check(max(y-x for x,y,h in phase)-min(y-x for x,y,h in phase)==10,'span')
    print('Standard start, heading',start,points[start])
    print('Last preperiod f bound, fresh period f minimum',bound,
          min(y-x for x,y,h in points[count:count+104]))
    print('East maximum through end of first standard period',
          max(x for x,y,h in points[:start+104]))
    return points,colours,start


def check_all():
    points,colours,start=white()
    # k[i] is the shortest nonempty prefix length of an i-suffix that
    # pays for a first black. There is no such length at i=0.
    k=[None]
    cover=start+23+104
    for i in range(1,cover):
        seen=set()
        for n in range(1,24):
            j=i+n-1
            z=points[j][:2]
            if z not in seen and colours[j]=='1':
                k.append(n)
                break
            seen.add(z)
        check(len(k)==i+1,'long zero suffix')
    print('Maximum waiting time outside the origin',max(k[1:]),max(k[start:]))
    # For all longer words the last 22 positions are already in W.
    peaks=[]
    max_n=0
    for b in range(1,cover+1):
        starts=[0]+[i for i in range(max(1,b-22),b) if b-i<k[i]]
        if len(starts)>max_n:
            max_n=len(starts)
            peaks.clear()
        if len(starts)==max_n:
            peaks.append((b,starts))
    print('Maximum, first witness and all maximizing lengths',max_n,peaks[0],
          [b for b,starts in peaks])
    check(max_n==7 and peaks[0][0]==186,'maximum')


if __name__=='__main__':
    check_all()
