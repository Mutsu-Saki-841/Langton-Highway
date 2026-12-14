"""Standalone direct witnesses for the five-window inverse problem.

Python 3.10+, standard library, no input files. Run from any directory.
Every placement starts from time zero. The large collision is checked
by searching the actual read string for each rotated 786134-bit word.
This verifies the listed witnesses, not any exclusion over other states.
"""


def check(ok,what):
    if not ok:
        raise ArithmeticError(what)


def simulate(mask,bx,by,e):
    black={(bx+j%4,by+j//4) for j in range(16) if mask&(1<<j)}
    word=bytearray()
    cells=set()
    x=y=a=0
    b=1
    for t in range(e+104):
        if t==e:
            x0,y0,a0,b0=x,y,a,b
            old=black.copy()
        pos=x,y
        if t>=e:cells.add(pos)
        if pos in black:
            word.append(1)
            black.remove(pos)
            a,b=-b,a
        else:
            word.append(0)
            black.add(pos)
            a,b=b,-a
        x+=a
        y+=b
    dx,dy=x-x0,y-y0
    check((a,b)==(a0,b0) and abs(dx)==abs(dy)==2,'heading or drift')
    # The infinitely repeated last tile would query the union of the
    # forward rays from 'cells' in direction (dx,dy). On every such ray the
    # board before the tile must equal the translated-back board after it.
    # The determinant fixes a line and horizontal parity fixes the coset.
    start={}
    for x,y in cells:
        key=(x*dy-y*dx,x%2)
        t=x*dx+y*dy
        start[key]=min(start.get(key,t),t)
    for x,y in old.symmetric_difference((x-dx,y-dy) for x,y in black):
        key=(x*dy-y*dx,x%2)
        check(key not in start or x*dx+y*dy<start[key], 'future overlap')
    check(word[e-1]!=word[e+103],'earlier onset')
    return bytes(word[:e]),bytes(word[e:])


def missing(prefix,tile,r):
    # Length E+r-1 includes exactly the E windows beginning before E.
    history=prefix+(tile*((r+102)//104))[:r-1]
    check(len(history)==len(prefix)+r-1, 'unrolled length')
    reference=W*((104+r+102)//104)
    if r<=104:
        good={reference[j:j+r] for j in range(104)}
        return sum(history[i:i+r] not in good for i in range(len(prefix)))
    # A primitive 104-bit period gives 104 distinct words at these lengths.
    # Search all of them directly and retain overlapping occurrences.
    hits=0
    for j in range(104):
        pattern=reference[j:j+r]
        at=history.find(pattern)
        while at>=0:
            hits+=1
            # Test the next overlapping occurrence one full period away
            # by its trailing 104 bits. For r>=208 two equal occurrences
            # less than 104 bits apart would contradict primitivity.
            if r>=208:
                suffix=pattern[-104:]
                while history.startswith(suffix,at+r):
                    hits+=1
                    at+=104
            at=history.find(pattern,at+1)
    return len(prefix)-hits


def verify(mask,x,y,e,b,expected):
    prefix,tile=simulate(mask,x,y,e)
    check(tile in W+W,'wrong highway word')
    values={r:missing(prefix,tile,r) for r in (5,*expected)}
    check(values=={5:b,**expected},(hex(mask),values))
    print(f'PASS 0x{mask:04X} ({x},{y}) E={e}',*(f'N{r}={v}' for r,v in values.items()),
          flush=True)
    return prefix,tile


def never_read(pre,tile,sites):
    # Follow the fixed read word through the onset and the first tile.
    # Every later visited cell lies on a forward translate of one of
    # the tile sites. A collinear site may still be in the wrong coset.
    x=y=a=0
    b=1
    block=[]
    for i,bit in enumerate(pre+tile):
        if i==len(pre):x0,y0=x,y
        check((x,y) not in sites,'extra site was read')
        if i>=len(pre):block.append((x,y))
        a,b=(-b,a) if bit else (b,-a)
        x+=a
        y+=b
    dx,dy=x-x0,y-y0
    check(len(block)==104 and abs(dx)==abs(dy)==2,'forward footprint')
    for u,v in sites:
        for x,y in block:
            q,rem=divmod(u-x,dx)
            check(rem or q<0 or y+q*dy!=v,'eventual read of extra site')
    return dx,dy


def four_tied():
    seeds=((0x4504,-63,-37),(0x8A09,-64,-37),(0x8A18,-64,-37),(0x8A19,-64,-37))
    extra={(-64,-37),(-64,-36)}
    expected=dict(zip(range(6,11),(15252,29552,47722,63421,75761)))
    words=[verify(*seed,139812,3795,expected) for seed in seeds]
    check(len(set(words))==1,'different reads at the four-way tie')
    delta=never_read(*words[0],extra)
    print('PASS. Neither optional black cell is ever read. Drift',delta)


if __name__=='__main__':
    prefix,W=simulate(0,0,0,9977)
    check((W+W).find(W,1)==104 and missing(prefix,W,5)==199,'blank grid')
    # The three obstructions and the immediately succeeding joint optimizer.
    verify(0x0458,7,-10,15485,284,{6:1404})
    verify(0xBD9F,-11,6,16148,279,{7:2829,9:6382,10:7701})
    verify(0x9925,12,5,16276,298,{8:4974})
    verify(0x453A,-137,-108,24167,281,{10:7744})
    verify(0x453A,-175,-146,28347,300,{6:1514,7:3129,8:4992,9:6959,10:8637})
    # The only tied simultaneous maximizers under an at-most budget and
    # the extra simultaneous tie that occurs at exact cost 26.
    for a,b,x,y,e,n,scores in [
            (0x5D73,0xDD73,2,6,7407,103,(576,1185,1977,2647,3220)),
            (0x21CA,0x61CA,15,5,2968,26,(182,400,667,924,1151))]:
        expect=dict(zip(range(6,11),scores))
        w=verify(a,x,y,e,n,expect)
        check(w==verify(b,x,y,e,n,expect),'complete read tie')
        never_read(*w,{(x+j%4,y+j//4) for j in range(16) if ((a^b)>>j)&1})
    four_tied()
    # The last ambiguity between equal cost and equal onset.
    verify(0x9387,-21668,-21642,1361055,6622,{})
    verify(0xE8C1,-12190,-12167,1361055,6622,{})
    # An equal-onset pair agrees at a single long window, separates,
    # and finally agrees forever once both profiles have saturated.
    verify(0x1437,-7565,-7539,841471,4001,{299814:748939,299815:748940,299816:748941})
    verify(0xE256,-6690,-6671,841471,4001,{299814:748938,299815:748940,299816:748942})
    # Equal N11, separated by N6.
    verify(0x1CE8,-15573,-15542,1722803,8012,{6:55476,11:457100})
    verify(0x1CFB,-15573,-15542,1722799,8012,{6:55477,11:457100})
    # At the common cost 8605 the two late placements reverse order.
    verify(0x4238,-1936,-1907,758784,8605,{6:34362,104:363088})
    verify(0xB2F3,-92,-75,320197,8605,{6:34715,104:313259})
    # Last cost with an ordinary ray. At these three successive lengths
    # the two contenders pass from a strict win through a tie to a loss.
    verify(0x453A,-15597,-15568,1724767,8011,{314865:1229652,314866:1229653,314867:1229654})
    verify(0x8FB5,-6091,-6068,1231238,8011,{314865:1229650,314866:1229653,314867:1229656})
    # Equal N786134, separated by one unit at the next length.
    verify(0x1176,-15134,-15107,1682995,8012,{786134:1682995,786135:1682995})
    verify(0xEFFC,-15158,-15138,1684099,8012,{786134:1682995,786135:1682996})
