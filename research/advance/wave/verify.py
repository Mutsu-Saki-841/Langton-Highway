"""Independent simulations of selected members, covering all window sizes.

The expected values are obtained from the main certificate. The comparison
uses north as the complex unit i, a first-contact tail test, and 104 longest
common prefixes per start. It does not partition the word into matches.
"""
from collections import Counter, defaultdict
from pathlib import Path
import runpy

PROOF = runpy.run_path(str(Path(__file__).with_name("wave.py")))
W = PROOF["W"]
count = PROOF["count"]


def real_prefix(j):
    delta = complex(-20,-20)*j
    tape = {delta+complex(x,y) for x,y in [(-399,-372),(-600,-579),(-200,-217)]}
    z,heading = 0j,1j
    seq = []
    for _ in range(192508+6912*j):
        black = z in tape
        tape.symmetric_difference_update({z})
        seq.append("1" if black else "0")
        heading *= 1j if black else -1j
        z += heading
    assert (z,heading) == (complex(-156,-212)+delta,-1j)
    assert seq[-1] != W[-1]
    return "".join(seq), {q-z for q in tape}


def ray(q):
    n = int(q.real)//2
    return q-n*(2-2j),n


def infinite_tail(tape):
    """For each cell, sort all subsequent visits by their physical times."""
    v = 2-2j
    classes = defaultdict(list)
    z,d = 0j,-1j
    for i,c in enumerate(W):
        key,n = ray(z)
        classes[key].append((-n,i,c))
        d *= 1j if c=="1" else -1j
        z += d
    assert (z,d) == (v,-1j)
    needed = set()
    for key,items in classes.items():
        items.sort()
        assert items[0][2] == "0"
        assert all(a[2] != b[2] for a,b in zip(items,items[1:]))
        for n in range(-items[-1][0],-items[0][0]):
            first = next(c for q,i,c in items if n+q >= 0)
            if first == "1":
                needed.add(key+n*v)
    reached = {z for z in tape for key,n in (ray(z),)
               if key in classes and n >= -classes[key][-1][0]}
    assert reached == needed


def all_lengths(prefix,j):
    # At entry, phase 0 agrees forever. Every other rotation has a finite
    # common prefix. The sentinel cannot survive the first backward step.
    row = [len(prefix)+104]
    for p in range(1,104):
        row.append(next(i for i in range(104) if W[i] != W[(i+p)%104]))
    nextpos = {c:[(i,(i+1)%104) for i,x in enumerate(W) if x==c] for c in "01"}
    hist = Counter()
    for bit in reversed(prefix):
        after,row = row,[0]*104
        for i,q in nextpos[bit]:
            row[i] = 1+after[q]
        hist[max(row)] += 1
    assert max(hist) == 30128+1040*j
    number = 0
    for r in range(1,max(hist)+2):
        number += hist[r-1]
        assert number == count(j,r), (j,r,number,count(j,r))
    assert number == len(prefix) == count(j,10**120)
    return len(hist)


def predicted(base,j):
    pos = 0
    parts = []
    for a,b,p,_ in PROOF["PARTS"]:
        parts.extend((base[pos:a],base[a:a+p]*j,base[a:b]))
        pos = b
    return "".join(parts)+base[pos:]


def main():
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    for j in (0,1,2,5,13,37):
        w,board = real_prefix(j)
        if j == 0:
            base = w
        assert w == predicted(base,j)
        assert w[167037+4160*j:167037+4160*j+5] == "01010"
        infinite_tail(board)
        size = all_lengths(w,j)
        print("j",j,"E",len(w),"N5",count(j,5),"N10",count(j,10),
              "longest finite match",30128+1040*j,"histogram bins",size)
    j = 10**120
    assert count(j,5) == 2748+63*j
    assert count(j,104) == 112012+5*104+2752*j
    assert count(j,10150) == 112012+5*10150+2752*j
    edge = 30128+1040*j
    assert count(j,edge) == 192508+6912*j-1
    assert count(j,edge+1) == 192508+6912*j
    print("PASS. Direct physical replay, infinite ray tests, exact onset and every length.")


if __name__ == "__main__":
    main()
