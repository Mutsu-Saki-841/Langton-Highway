"""Compute the sparse numerator of the one-parameter part of the q=22 series.

Pass --emit to write the table to stdout. With no option verify the text
of the archived table. The two-parameter series is accounted for in double.md.
"""
from pathlib import Path
import sys
import gzip
from collections import Counter
from reverse_limit import W, check

ROOT = Path(__file__).resolve().parent
C_LENGTH = 4200


def histogram():
    rows = Counter()
    for n in range(3):
        src = ROOT / "q22" / f"leaves-{n}.txt.gz"
        with gzip.open(src, "rt", encoding="ascii") as f:
            for line in f:
                p, h, q, t, w = line.split()
                p = int(p)
                check(len(w) == int(t) and w.endswith(W*7), "seam")
                prefix = W[-20:] + W[:p] + w[:-728]
                i = len(prefix)
                while i and prefix[i-1] == W[(i-1-len(prefix)) % 104]:
                    i -= 1
                check(i > 0, "left context")
                rows[int(q), C_LENGTH+i-20] += 1
    check(sum(rows.values()) == 222978, "total")
    check(sum(m for (q,e),m in rows.items() if q<=21) == 76835, "prior total")
    return rows


def count(table, limit, budget):
    if budget < 22:
        return 0
    result = int(limit >= 0)
    for (q,e), m in table.items():
        if budget >= q+22 and limit >= e:
            result += m*(1+(limit-e)//104)
    if budget >= 44 and limit >= 4949:
        n = (limit-4949)//104
        result += (n+1)*(n+2)//2
    return result


def main():
    table = histogram()
    csv = "q,E0,multiplicity\n"+"".join(
        f"{q},{e},{n}\n" for (q,e),n in sorted(table.items()))
    if "--emit" in sys.argv:
        sys.stdout.buffer.write(csv.encode("ascii"))
        return
    check(csv == (ROOT/"E-series.csv").read_text(encoding="ascii"), "archived series")
    print("one-parameter numerator entries:",len(table))
    print("min E0, max E0:",min(e for q,e in table),max(e for q,e in table))
    print("cutoff     at most 33     at most 43     at most 44")
    for n in (0,4206,4207,4948,4949,5053,10**4,10**6):
        print(f"{n:7d}", *(f"{count(table,n,m):14d}" for m in (33,43,44)))


if __name__ == "__main__":
    main()
