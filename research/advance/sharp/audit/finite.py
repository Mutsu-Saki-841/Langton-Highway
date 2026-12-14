"""Sharp additive term for finite words with LOCALITY's multipliers.

The 14-legal search uses full physical replay at each extension, starting
from the standard 20-bit words. Run words.py as well for the independent
overlap, 93-bit and left-extension checks.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from words import check, collision, good, phase, first, certify, W, walk


def margin_profile(s):
    e = [i for i in range(len(s)-20) if s[i:i+21] not in good(21)]
    if not e:
        return None
    c, left, right = len(e), e[0], len(s)-21-e[-1]
    check(c <= 3 and e == [left + 15*j for j in range(c)], ("exceptions",s,e))
    return c, left, right


def enumerate_words():
    table = defaultdict(dict)
    words = sorted(good(20))
    total = Counter()
    top76 = []
    check(all(collision(w) is None for w in words), "initial physical words")
    for w in words:
        t = len(w)
        total[t] += 1
        info = margin_profile(w)
        if info:
            c, left, right = info
            if left >= 88:
                check(right <= 2 and c == 1, "unbounded left margin")
            else:
                check(t <= 179, "finite enumeration cap")
                table[c].setdefault((left, right), w)
                if direct(w,76) == 50:
                    top76.append(w)
        if t < 181:
            for bit in '01':
                v = w + bit
                if v[-14:] in good(14) and collision(v) is None:
                    words.append(v)
    check(len(words) == 23219 and total[93] == 202 and total[181] == 107,
          "independent counts")
    print("14-legal physical words at lengths 20..181", len(words))
    check(set(table)=={1,2,3}, "numbers of exceptions")
    check(top76 == [table[1][49,55]] and len(first(top76[0])) == 27, "unique at 76")
    return table


def frontier(pairs):
    current = -1
    out = []
    for a,b in sorted(pairs,reverse=True):
        if b>current:
            out.append((a,b))
            current = b
    return out


def count(c, left, right, r):
    # All admissible starts covering one or more of the exceptional 21-words.
    size = left+21+15*(c-1)+right
    starts = set()
    for j in range(left,left+15*c,15):
        starts.update(range(max(0,j+21-r),min(j,size-r)+1))
    return len(starts)


def direct(w,r):
    return sum(w[i:i+r] not in good(r) for i in range(len(w)-r+1))


def beta(r):
    if r<=20: return 0
    if r<=29: return 3*(r-20)
    if r<=35: return r-1
    if r<=43: return 69-r
    if r<=46: return 26
    if r<=70: return r-20
    if r<=76: return 50
    if r<=123: return 126-r
    return 3


def end_boundary():
    # These are physical samples. Each ends exactly on its first bad 14-bit
    # start. Neither the cluster size nor exception offset can be inferred
    # in the absence of a following good window.
    for i in range(1,4):
        t = '000100001111010'*i + '0001001'
        bad = [j for j in range(len(t)-13) if t[j:j+14] not in good(14)]
        check(bad==[len(t)-14] and collision(t) is None, ("terminal cluster",t))
        check(margin_profile(t[:-1]) == (i,0,0), "terminal exception data")
        print("Short final cluster", t, "starts at", bad[0], "preceding exceptions", i)

def generate(ink, n):
    board = ink.copy()
    p,h = 0j,1j
    out = []
    for _ in range(n):
        bit = p in board
        out.append('1' if bit else '0')
        board.symmetric_difference_update((p,))
        h *= 1j if bit else -1j
        p += h
    return ''.join(out)


def long_witness():
    v,b = phase(41),'10010000111101000010110'
    log,step,h = walk(v)
    def heights(events):
        vals = [int(p.real+p.imag) for p, _ in events]
        return min(vals),max(vals)
    check((step,h,heights(log)) == (2+2j,1j,(-4,5)), "V geometry")
    head = first(v)
    check(collision(v*3) is None and len(head)==15 and first(v*2)==head, "V seed")
    for n in (1,2):
        ink = head | {n*step-1+4j, n*step+4j}
        check(len(ink)==17 and first(v*n+b)==ink, "two extra black sites")
        s = generate(ink,104*n+548)
        check(s.startswith(v*n+b), "long witness prefix")
        check(certify(s,W,ink)[0] == 104*n+548, "long witness onset")
        if n==1:
            turn = s[104:]
        else:
            check(s[208:]==turn, "same continuation")
    tail, p, h = walk(turn)
    block, p1, h1 = walk(W,p,h)
    check((p1-p,h1,heights(tail+block)) == (-2+2j,h,(-4,15)), "turn footprint")
    print("V^n b. All n>=1 use 17 black cells and have E=104 n + 548.")


def main():
    end_boundary()
    table = enumerate_words()
    expected = {1:[(87,8),(86,9),(72,28),(54,38),(52,39),(51,40),(50,41),(49,55),(19,71)],
                2:[(69,10),(13,14)], 3:[(13,0),(8,9)]}
    models = []
    for c, pairs in expected.items():
        check(frontier(table[c]) == pairs, ("context maxima",c,frontier(table[c])))
        print(f"{c} exceptions, finite frontier with left < 88", pairs)
        models.extend((c,l,r) for l,r in pairs)
    check(max(l+21+15*(c-1)+u for c,l,u in models) == 125, "longest finite case")
    check(all(margin_profile(phase(41)*n+'10010000111101000010110') == (1,104*n,2)
              for n in (1,2,10)), "unbounded family")
    examples = [(3,8,9,21,43,4,2783,0),(2,69,10,44,45,15,6295,0),
                (1,49,55,46,123,27,4741,99)]
    for c,left,right,lo,hi,m,e,i in examples:
        w = table[c][left,right]
        check(all(direct(w,r)==beta(r) for r in range(lo,hi+1)), "witness range")
        ink = first(w)
        prefix = generate(ink, e)
        check(prefix.startswith(w) and len(ink)==m, "first-read seed")
        check(certify(prefix,phase(i),ink)[0]==e, "finite witness followed by W")
        print("Witness",len(w),"bits, mass",m,"E",e,"r",lo,"through",hi,w)
    long_witness()
    for r in range(21,182):
        # The infinite-left model has exactly min(3,r-20) available starts.
        maximum = max(min(3,r-20),max(count(*entry,r) for entry in models))
        check(maximum==beta(r), ("sharp constant",r,maximum,beta(r)))
    check(max(beta(r) for r in range(21,182))==50, "uniform maximum")
    print("PASS finite additive term. Peak 50 at r=70..76. Constant 3 from r=123.")


if __name__ == "__main__":
    main()
