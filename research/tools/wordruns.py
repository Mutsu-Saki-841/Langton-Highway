"""Count long matching windows using powers of excursion words.

This module uses only the finite trajectory, the matched crossing log and
the 104-bit reference word. Instance sizes can be arbitrarily large integers.
See QUERY.md for the derivation.
"""
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from witness import P, W, require

WIDTH = 20
PHASE = {(W+W)[i:i+WIDTH]:i for i in range(P)}
require(len(PHASE) == P,'20-letter phases must be distinct')


def powers(word,links,n):
    """Yield (block, number of copies) in the exact chronological order."""
    if not n:
        yield word,1
        return
    require(links and n>0,'no matching crossing log')
    jumps = {}
    for j,(lo,hi) in enumerate(links):
        if j%2:
            jumps[lo] = (-1,hi)
        else:
            jumps[hi] = (1,lo)
    stops = sorted(jumps) + [len(word)]
    seen = {}
    chunks,indices = [],[]
    t = i = 0
    while t < len(word):
        if t in seen:
            # The previous internal path from t to t has net index +1 or -1.
            # Shift this occurrence until its first edge would touch an exterior.
            a = seen[t]
            net = i-indices[a]
            require(abs(net)==1,'unexpected cycle winding')
            span = indices[a:] + [i]
            extra = n-max(span) if net>0 else min(span)
            require(extra>=0,'escaped the array')
            if a:
                yield b''.join(chunks[:a]),1
            yield b''.join(chunks[a:]),extra+1
            i += net*extra
            seen.clear()
            chunks,indices = [],[]
        seen[t] = len(chunks)
        indices.append(i)
        end = stops[bisect_right(stops,t)]
        chunks.append(word[t:end])
        t = end
        if t in jumps:
            d,u = jumps[t]
            if 0 <= i+d <= n:
                i += d
                t = u
            else:
                # Outside the array the root log continues normally. No cycle
                # found before this point may skip over an exterior visit.
                yield b''.join(chunks),1
                seen.clear()
                chunks,indices = [],[]
    require(t==len(word),'incomplete traversal')
    if chunks:
        yield b''.join(chunks),1


def prefix(parts,needed):
    """Clip the powered word to the required number of letters."""
    out = []
    for block,t in parts:
        if not needed:
            break
        require(block and t>0,'empty block')
        count = min(needed//len(block),t)
        if count:
            out.append((block,count))
            needed -= count*len(block)
        if count<t and needed:
            out.append((block[:needed],1))
            needed = 0
    require(not needed,'word ended before the last required phase')
    return out


@dataclass
class Runs:
    length: int           # number of phase tokens, including missing tokens
    first: int | None     # first token
    left: int             # length of the initial phase progression
    last: int | None      # last token
    right: int            # length of the final phase progression
    hist: Counter         # multiset of lengths of all good progressions


def packed(block,tail):
    """Tokens starting in block with at most 19 context letters from the right."""
    both = block+tail
    size = max(0,len(both)-WIDTH+1)
    require(size<=len(block),'tail too long')
    first = prev = None
    hist = Counter()
    left = run = 0
    for j in range(size):
        x = PHASE.get(both[j:j+WIDTH])
        if j==0:
            first = x
        if prev is not None and (prev+1)%P != x:
            hist[run] += 1
            run = 0
        if x is not None:
            run += 1
            if run==j+1:
                left = run
        prev = x
    if run:
        hist[run] += 1
    return Runs(size,first,left,prev,run,hist)


EMPTY = Runs(0,None,0,None,0,Counter())


def join(a,b):
    if not a.length:
        return b
    if not b.length:
        return a
    h = a.hist + b.hist
    left,right = a.left,b.right
    if a.last is not None and (a.last+1)%P == b.first:
        h[a.right] -= 1
        h[b.left] -= 1
        h[a.right+b.left] += 1
        if a.left == a.length:
            left += b.left
        if b.right == b.length:
            right += a.right
    return Runs(a.length+b.length,a.first,left,b.last,right,+h)


def repeat(z,t):
    out = EMPTY
    while t:
        if t%2:
            out = join(out,z)
        t //= 2
        if t:
            z = join(z,z)
    return out


def histogram(word,links,n,E):
    """Progression lengths among starts 0..E-1. Only E+19 letters are needed."""
    parts = list(powers(word,links,n))
    strip = sum((hi-lo if j%2==0 else lo-hi) for j,(lo,hi) in enumerate(links))
    require(sum(len(z)*t for z,t in parts)==len(word)+n*strip,'inserted volume')
    parts = prefix(parts,E+WIDTH-1)
    suffix = b''
    total = EMPTY
    for block,t in reversed(parts):
        total = join(packed(block,suffix),total)
        if t>1:
            # All but the last copy have the same 19 letters of right context.
            require(len(block) >= WIDTH-1,'short cycle')
            total = join(repeat(packed(block,block[:WIDTH-1]),t-1),total)
        suffix = (block+suffix)[:WIDTH-1]
    require(total.length==E and sum(t*f for t,f in total.hist.items())<=E,
            'phase accounting')
    return total.hist


def count(E,hist,r):
    require(r>=WIDTH,'short length')
    return E-sum(mult*max(0,t-(r-WIDTH)) for t,mult in hist.items())
