"""Small independent replays for the examples in the nine-bit proof.

This script checks finite seams and selected complete prefixes. The Lean
proof covers all periods, offsets, masses and infinite continuations.
"""
from __future__ import annotations
import argparse
from make_language import DIR, W

P = ("00001100001101000010000111101000010111100001000010010000101100001100001")
J = W[:14]
F = {(-2,1),(-1,-3),(-1,0),(0,-3),(2,-3)}
B = {(3,1),(3,5),(3,6),(3,7),(4,1),(4,2),(4,3),(4,6),(5,1),(5,4),(5,5)}
INK = {(-6,0),(-5,0),(-5,1),(-4,0),(-4,2),(-3,-1),(-3,2),(-2,-1),(-2,1),
       (-1,1),(0,0),(0,1),(0,2)}
NORTH = (0,0,0)


def family(n):
    return F | {(x+2*n,y+2*n-3) for x,y in B}


def run(cells, word, head=NORTH):
    tape = set(cells)
    x,y,d = head
    path = []
    for i,b in enumerate(word):
        q = x,y
        path.append(q)
        assert int(q in tape) == int(b), (q,i,b)
        tape.symmetric_difference_update({q})
        d = (d+1-2*int(b)) % 4
        dx,dy = DIR[d]
        x,y = x+dx,y+dy
    return tape,(x,y,d),path


def road(q):
    x,y = q
    return x<=0 and (y>=0 or (y==-1 and -3<=x<=-2))


def normalize(point, head):
    x,y,d = head
    u,v = point[0]-x,point[1]-y
    return ((u,v),(-v,u),(-u,-v),(v,-u))[d]


def aligned(cells, head):
    frame = {normalize(q,head) for q in cells}
    return set(filter(road, frame)) == INK


def check_blocks():
    assert len(P) == 71 and len(F) == 5 and len(B) == 11 and len(INK) == 13
    assert max(x for x,_ in F)<min(x for x,_ in B)
    after,head,visits = run(INK,W)
    assert all(map(road,visits)) and max(y for _,y in visits) == 4
    assert head == (-2,2,0) and aligned(after,head)
    after,head,visits = run(F,P)
    assert max(x for x,_ in visits) == 2
    assert head == (0,-3,1) and aligned(after,head)
    packet = {(-y,x) for x,y in B}
    assert min(y for _,y in packet)==3
    after,head,visits = run(INK|packet,J)
    assert all(map(road,visits))
    assert head == (-1,3,0) and aligned(after,head)
    print("Road transfers: P, W, J checked. Extra packet floor 3, W ceiling 4.")


def bad(s,t,r):
    assert len(t)>=r-1
    good = {(W+W)[i:i+r] for i in range(104)}
    return [i for i in range(len(s)) if (s+t)[i:i+r] not in good]


def check_windows():
    for u,v,sites in [("00",W,[0]),(P,W,[41,49,54]),(P,J,[41,49,54]),
                      (W,W,[]),(W,J,[]),(J,W,[6])]:
        assert bad(u,v,8) == []
        assert bad(u,v,9) == sites
    assert W[-1] == "0" and P[-1] == "1"
    assert J[-7:] == W[-7:] and J[-8] != W[-8]
    print("All 8/9 seams and the first permanent standard positions checked.")


def check_special():
    short = {(1-x,-1-y) for x,y in INK}
    tape,head,_ = run(short,"00")
    assert len(short)==13 and aligned(tape,head)
    print("13 cells, E=1, defective nine-start 0:",sorted(short))
    print("5 cells, E=71, defective nine-starts 41,49,54:",sorted(F))
    for k in (0,1,4,17):
        ext = INK | {(1,i+2) for i in range(k)}
        tape,head,_ = run(ext,W[:4])
        assert len(tape)==11+k and head==(-2,0,2)
        sites = {normalize(p,head) for p in tape}
        tape,head,_ = run(sites,W[4:])
        assert aligned(tape,head)
    print("Standard starts at phase 4 checked at masses 11,12,15,28.")


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n",type=int,default=0,
                        help="print positions of the 16-cell example for this n")
    args = parser.parse_args()
    if args.n<0:
        parser.error("n must be nonnegative")
    check_blocks()
    check_windows()
    check_special()
    for n in (0,1,2,7,16,65):
        sites = family(n)
        assert len(sites) == 16
        tape,head,_ = run(sites,P+W*n+J)
        assert aligned(tape,head)
    print("Full family prefixes replayed at n=0,1,2,7,16,65.")
    n = args.n
    print(f"16 cells, n={n}, E={78+104*n}, defective nine-starts 41,49,54,{77+104*n}:")
    print(sorted(family(n)))
    print("PASS. Finite checks only. See NineEntryDelay for the all-n proof.")


if __name__ == "__main__":
    main()
