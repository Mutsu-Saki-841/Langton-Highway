"""Exact maxima for 14-legal finite samples with an initial mass bound.

All selected witnesses are verified to come from eventually standard
trajectories. Use --build to reselect a compressed witness table.
"""
from __future__ import annotations
from collections import defaultdict
from pathlib import Path
import argparse
import csv
import io
from finite import (W, beta, certify, check, collision, count, first,
                    generate, good, margin_profile, phase, walk)

HERE = Path(__file__).resolve().parent
FILE = HERE / 'mass-menu.csv'
RANGE = range(21,127)
END = '10010000111101000010110'


def proof_long():
    # Every legal predecessor of the first exception has a unique phase.
    extra = sorted({w+b for w in good(20) for b in '01' if w[1:]+b in good(20)} - good(21))
    check(len(extra)==2 and extra[1]==END[:21], "two exceptions")
    check([(W+W).index(w[:20]) for w in extra]==[56,41], "exception phases")
    check(collision(phase(56)[-88:]+extra[0]) is not None, "blocked long ending")
    options = [extra[1]]
    for _ in (0,1):
        children = [w+b for w in options for b in '01' if (w+b)[-14:] in good(14)]
        check(len(children)==1, "unique continuation")
        options = children
    check(options==[END], "two-symbol suffix")
    check(min(len(first(phase(i))) for i in range(104))==11, "first complete W")
    a, d, u = walk(phase(41))
    h = lambda z:int(z.real+z.imag)
    check((d,u,max(h(z) for z,b in a))==(2+2j,1j,5), "preceding height")
    events = walk(END)[0]
    for j,site in ((20,4j),(21,-1+4j)):
        check(events[j]==(site,1) and h(site)>1 and all(x!=site for x,b in events[:j]),
              "new black input")
    # The two uniform families start at phase 37. The four initial zeroes
    # of that rotation return the ant to the starting position and heading.
    s = phase(37)
    head = first(s)
    check(len(head)==11 and s[:4]=='0000' and phase(41)==s[4:]+s[:4], "alignment")
    check(certify('',s,head)[0]==0 and walk(s)[1:]==(d,u) and
          max(h(z) for z,b in walk(s)[0])==5, "unperturbed standard word")
    for m, tip, k, offset, minimum in ((12,{4j},21,32421,-54),
                                      (13,{4j,-1+4j},23,552,-4)):
        n = 14
        ink = head | {n*d+z for z in tip}
        wanted = s*n+s[:4]+END[:k]
        check(first(wanted)==ink and len(ink)==m, "tip cells")
        w = generate(ink,n*104+offset)
        check(w.startswith(wanted) and certify(w,W,ink)[0]==len(w), "infinite continuation")
        turn = w[n*104:]
        log, p, facing = walk(turn)
        tail, q, facing1 = walk(W,p,facing)
        check(facing1==facing and h(q-p)>=0, "eventual direction")
        check(min(h(z) for z,b in log+tail)==minimum and 5-4*(n+1)<minimum,
              "earlier blocks cannot interfere")
        check(margin_profile(wanted)==(1,n*104+4,k-21), "one long exception")
        print("Initial mass",m,"all n>=14, E=104 n +",offset,
              "terminal fall bound",minimum)


def families(m,r):
    return 0 if m<12 else 1 if m==12 else min(3,r-20)


def finite_pool():
    words = sorted(good(20))
    pool = {}
    for w in words:
        info = margin_profile(w)
        if info and info[1]<=103:
            candidate = len(first(w)),w
            if info not in pool or candidate<pool[info]:
                pool[info]=candidate
        if len(w)<126:
            for b in '01':
                v = w+b
                if v[-14:] in good(14) and collision(v) is None:
                    words.append(v)
    # Every physical word with the same margins and exception count has
    # exactly the same vector of values. Retain a least-mass representative.
    print("Different finite profiles with L<=103", len(pool))
    by_mass = defaultdict(list)
    for (c,l,t),(m,w) in sorted(pool.items()):
        values = tuple(count(c,l,t,r) for r in RANGE)
        by_mass[m].append((values,(m,c,l,t,w)))
    return by_mass


def envelope(pool, build=False):
    current = [0]*len(RANGE)
    levels = []
    chosen = []
    for m in range(28):
        current = [max(v,families(m,r)) for v,r in zip(current,RANGE)]
        before = tuple(current)
        for values, _ in pool[m]:
            current = list(map(max,current,values))
        levels.append(tuple(current))
        if build:
            need = {i for i,v in enumerate(current) if before[i]<v}
            while need:
                score, entry, values = max((sum(values[i]==current[i] for i in need),
                                             entry,values) for values,entry in pool[m])
                check(score>0, "witness compression")
                chosen.append(entry)
                need = {i for i in need if current[i]!=values[i]}
    check(levels[-1]==tuple(map(beta,RANGE)), "saturation by mass 27")
    for m in range(28):
        check(all(levels[m][r-21]==families(m,r) for r in range(123,127)),
              "long mass cutoff")
    return levels, chosen


def onset(w):
    ink = first(w)
    t = generate(ink,100000)
    start = t.find(W+W)
    while start>=0:
        try:
            e = certify(t[:start],W,ink)[0]
            return e, start-e
        except ValueError:
            start = t.find(W+W,start+1)
    raise RuntimeError(("search guard",w))


def store(chosen):
    file = io.StringIO()
    out = csv.writer(file,lineterminator='\n')
    out.writerow(('mass','exceptions','left','right','E','to_phase_zero','word'))
    for m,c,l,t,w in chosen:
        e,delta = onset(w)
        out.writerow((m,c,l,t,e,delta,w))
    FILE.write_text(file.getvalue(),encoding='ascii',newline='')


def load():
    pool = defaultdict(list)
    for item in csv.DictReader(FILE.read_text(encoding='ascii').splitlines()):
        m,c,l,t,e,delta = (int(item[key]) for key in
                          ('mass','exceptions','left','right','E','to_phase_zero'))
        w = item['word']
        check(margin_profile(w)==(c,l,t) and all(w[i:i+14] in good(14)
              for i in range(len(w)-13)), "sample profile")
        ink = first(w)
        z = generate(ink,e+delta)
        check(len(ink)==m and z.startswith(w) and certify(z,W,ink)[0]==e, "certified tail")
        vals = tuple(sum(w[j:j+r] not in good(r) for j in range(len(w)-r+1))
                     for r in RANGE)
        pool[m].append((vals,w))
    return pool


def answer(m,r):
    if m<0 or r<=0:
        raise ValueError("nonnegative mass and positive window length required")
    if r<=20:
        return 0
    if r>=123:
        return families(m,r)
    ans = families(m,r)
    for item in csv.DictReader(FILE.read_text(encoding='ascii').splitlines()):
        if int(item['mass'])<=m:
            ans = max(ans,count(*(int(item[k]) for k in ('exceptions','left','right')),r))
    return ans


def verify(build):
    proof_long()
    all_values, chosen = envelope(finite_pool(),build)
    if build:
        store(chosen)
    menu = load()
    compressed, _ = envelope(menu)
    check(compressed==all_values, "mass-window table mismatch")
    check(all(answer(m,r)==all_values[m][r-21] for m in range(28) for r in RANGE),
          "query mismatch")
    print("Certified finite representatives",sum(map(len,menu.values())))
    print("Peak for each initial mass limit from 0 to 27", [max(q) for q in all_values])
    print("PASS all initial mass limits and window lengths.")


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build', action='store_true')
    p.add_argument('--at', nargs=2, type=int, metavar=('M','R'))
    args = p.parse_args()
    if args.at:
        print(answer(*args.at))
    else:
        verify(args.build)
