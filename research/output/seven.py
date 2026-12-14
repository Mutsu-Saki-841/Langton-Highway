"""A connected seven-cell patch delays Langton's ant by 220 steps per shift.

Run python seven.py [n] with Python 3.10 or later. This file has no local
dependencies. The finite checks below give the hypotheses for this induction.

Let h = -x-y. The ant starts below 22, all initial ink is at h >= 26, and
the strip 22 <= h < 26 is white. The ordered crossing lists at 22 and 26
are identical up to translation by (-2,-2). Splice the log on h < 26 to a
translated copy of the log on h >= 22. The initial ink is shifted and there
are now two white strips. Each crossing resumes the waiting side at its
next recorded arrival. The order of reads within each side is unchanged,
so its local colours are exactly the recorded ones. The equal histories
preserve every window of up to ten reads, including those spanning a seam.

The same crossing lists occur again, so insertion iterates. The last
mismatch and all later reads stay in h < 22 and hence are unchanged. This
proves that the claimed onset is the earliest possible.
Each extra strip adds its own departures and its own bad windows, charged
at their last read. Its final 24 black sites are untouched thereafter.

This checks the example. Excluding smaller connected examples is a
separate finite calculation in the accompanying research manuscript.
"""
import sys

W = ('1011000011011000011000011010000101111000010010000111'
     '1010000100001111010000101100111100110000110010110110')
S = {(1,0), (2,0), (0,1), (1,1), (2,1), (0,2), (0,3)}
DIR = ((0,1), (1,0), (0,-1), (-1,0))


def check(ok, explanation):
    if not ok:
        raise ValueError(explanation)


def verify():
    reached = {(1,0)}
    for _ in range(6):
        reached |= {(x+a,y+b) for x,y in reached for a,b in DIR} & S
    check(len(S)==7 and reached==S, 'connected shape')
    ink = {(x-42,y-15) for x,y in S}
    check(min(-x-y for x,y in ink)>=26, 'strip is initially white')
    check(len(W)==104 and (W+W).find(W,1)==104, 'primitive word')
    s = 22880
    x = y = heading = 0
    bits, pose = [], []
    for t in range(s+104):
        if t==s:
            before = ink.copy()
        pose.append((x,y,heading))
        b = int((x,y) in ink)
        bits.append('01'[b])
        ink.symmetric_difference_update({(x,y)})
        heading = (heading+1-2*b)%4
        dx,dy = DIR[heading]
        x,y = x+dx,y+dy
    word = ''.join(bits)
    a,b,d = pose[s]
    check(word[s:]==W and (x,y,heading)==(a-2,b+2,d), 'translating reference tile')

    # At every site of every future tile the initial fields must agree after
    # translation. Only the finite symmetric difference can violate this.
    diff = before ^ {(u+2,v-2) for u,v in ink}
    for a,b,_ in pose[s:]:
        check(not any(u+v==a+b and u<=a and (a-u)%2==0 for u,v in diff),
              'interference on a future read ray')
    # Identical translated flips preserve that equality. The next tile uses
    # a subset of the forward rays, giving the same hypothesis forever.
    e = s
    while e and word[e-1]==word[e+103]:
        e -= 1
    check(e==22875 and max(-x-y for x,y,d in pose[e-1:])<22, 'last mismatch and tail')
    # The tail displacement (-2,+2) preserves h.
    crossings = {22:[],26:[]}
    strip = set()
    for t in range(e-1):
        x,y,_ = pose[t]
        a,b,d = pose[t+1]
        if 22<=-x-y<26:
            strip.add(t)
        cut = max(-x-y,-a-b)
        if cut in crossings:
            # The cut level and heading determine the missing coordinate.
            crossings[cut].append((a-b,d,word[max(0,t-8):t+1]))
    check(crossings[22]==crossings[26] and len(crossings[22])==60, 'crossings')
    check(len(strip)==220, 'strip length')
    check(sum(22<=-x-y<26 for x,y in ink)==24, 'frozen black sites')
    for r,base,gain in ((5,466,1),(10,10308,47)):
        good = {(W+W)[j:j+r] for j in range(104)}
        bad = {t for t in range(r-1,len(word)) if word[t+1-r:t+1] not in good}
        check((len(bad),len(bad & strip))==(base,gain), 'window totals')
        if r==5:
            check({word[t-4:t+1] for t in bad}=={'01010'}, 'five-letter word')
    print('PASS. 60 paired crossings, 220 strip reads and 24 frozen black sites.')


if __name__=='__main__':
    n = int(sys.argv[1]) if len(sys.argv)==2 else 0
    check(len(sys.argv)<=2 and n>=0, 'usage: python seven.py [nonnegative integer]')
    verify()
    print(f'anchor=({-42-2*n},{-15-2*n})')
    print(f'E={22875+220*n} N5={466+n} N10={10308+47*n}')
