"""Finite active-budget tests after a long exact P104 block, no legality filter.

Python 3.10+, run python -B near.py. Failure to certify a terminal ray or a
budget violation aborts. Coordinates are rotated so that phase 64 faces north.
"""
from collections import Counter
from pristine import W, SHIFT, add, clean_tail, check
from verify import realise


def setup():
    w, prev, p, h = realise((W[64:]+W[:64])*4)
    base = {p[t] for t in range(116) if prev[t]<0 and w[t]=='1'}
    marked = [(j,p[j]) for j in range(91,195) if prev[j]<0]
    check(len(base)==22 and max(t for t in range(116) if prev[t]<0 and w[t]=='1')==90)
    check(len(marked)==22 and all(w[j]=='0' and q not in base for j,q in marked))
    return base, marked


BASE, MARKS = setup()


def play(seed, cap, limit=101000, need_terminal=False):
    """Stop at the first cap violation, or at a terminal ray certificate.

    A record in fresh gives the first read time and the site of a white
    not in the seed. A different argument may use this site as a new input.
    """
    board = seed.copy()
    p, h = (0,0), 0
    prev, fresh = {}, []
    r = [0]+[-1]*(cap+1)
    pattern = int(W[-64:],2)
    mask = (1<<64)-1
    value = 0
    peak = 0
    for j in range(limit):
        old = prev.get(p,-1)
        prev[p] = j
        bit = p in board
        if bit:
            for k in range(min(cap+1,peak+1),0,-1):
                if r[k-1] > old:
                    r[k] = r[k-1]
                    peak = max(peak,k)
            if peak>cap:
                return ("excess",j+1,fresh,(r[cap+1],peak))
        elif old<0:
            fresh.append((j,p))
        r[0] = j+1
        value = (2*value+bit) & mask
        board.symmetric_difference_update([p])
        h = (h+(-1 if bit else 1))%4
        p = add(p,SHIFT[h])
        if value==pattern and clean_tail(board,p,h) and need_terminal:
            return ("terminal",j+1,fresh,(p,h,peak))
    raise RuntimeError(("unresolved",seed,cap))


def proof24():
    pairs = Counter()
    survivors = []
    bound = 0
    for j,q in MARKS:
        status,t,white,(i,peak) = play(BASE|{q},23,1000)
        check(status=="excess" and peak==24 and t>j)
        options = [(n,z) for n,z in white if n>j]
        print("first",j,q,"peak at [",i,t,")",len(options),"second positions")
        bound = max(bound,t)
        for n,z in options:
            result,end,_,data = play(BASE|{q,z},24,3000,True)
            pairs[result]+=1
            if result=="terminal":
                survivors.append((j,n,q,z,end,data))
    for s in survivors:
        print("terminal",s)
    print("bound",bound,"second candidates",sum(pairs.values()),dict(pairs))
    check(bound==480 and pairs==Counter({"excess":793,"terminal":10}))


if __name__ == "__main__":
    proof24()
