# Five exact rows of the short-window minimum table

Use the definitions of \(\mu_r(n), N_r, E\), the basic permanent-tail
certificate and the delayed-first-change lemma in [SMALL.md](SMALL.md).
Here \(0\le n\le210\). The result for \(6\le r\le10\) is independent
of both the entry-spectrum census and the global two-site classification.

**Theorem.** Each row of [rectangle.txt](rectangle.txt) is

\[
n,\quad\mu_6(n),\quad\mu_7(n),\quad\mu_8(n),\quad\mu_9(n),\quad\mu_{10}(n).
\]

For a compact summary, the first 21 targets have these values.

~~~text
 n     0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20
 r=6   5  5  4  3  3  2  3  3  3  3  3  2  1  2  2  2  2  1  2  1  2
 r=7   5  6  6  5  5  3  4  4  2  4  3  3  3  2  3  3  3  3  2  2  2
 r=8   5  7  6  6  6  5  5  4  3  4  4  2  4  3  3  3  3  3  3  3  3
 r=9  11 11 10  5  7  7  6  6  6  7  5  4  5  5  3  5  2  4  4  4  3
 r=10 11 13 11 10 10  9 10  9  5  7  6  7  6  6  6  5  5  4  5  5  5
~~~

Over \(51\le n\le210\) the only minima exceeding two are the following.
All four equal three. The coordinates below are Cartesian, with the
initial pose at the origin facing north.

| \(r\) | \(n\) | A minimum initial set | \(E\) | Entry phase |
|---|---:|---|---:|---:|
| 10 | 52 | (−2,−3), (−1,−4), (−1,−2) | 185 | 0 |
| 10 | 54 | (−2,−2), (−1,−1), (1,3) | 164 | 0 |
| 10 | 100 | (−3,2), (1,−2), (2,1) | 285 | 0 |
| 10 | 170 | (−4,3), (1,0), (4,−1) | 572 | 99 |

[lookup.py](lookup.py) returns a minimum witness in the entire rectangle.
The same query also returns a minimum for \(r=5\) by the separate complete
[one- and two-site bins](../price-bins.txt.gz), together with the blank
case \(N_5=199\) and the explicit three-cell witness at zero.

~~~text
python -B lookup.py 10 170
{"r": 10, "n": 170, "sites": [[-4, 3], [1, 0], [4, -1]], "entry": 572, "mass": 3, "phase": 99}
python -B lookup.py 6 5
{"r": 6, "n": 5, "sites": [[-2, 1], [-1, 0]], "entry": 197, "mass": 2, "phase": 102}
~~~

## Proof

Each selected witness and its earliest infinite tail are checked by
[verify.py](verify.py) as described in [SMALL.md](SMALL.md). It remains
to rule out every lower mass. The program [rectangle.py](rectangle.py)
uses the upper selections solely to choose which lower bounds to test.

### Blank and one-site sets

On blank, 211 completed length-6 failures have occurred after 2,745
reads. This excludes the blank for all five rows, since \(N_r\ge N_6\).
A single black cell that could change the result must be read before
those 2,745 reads finish. Up to the first such read the path agrees
with blank. It suffices to place that cell at each of 503 distinct sites.
In 368 cases the length-6 count already exceeds 210 by a directly
observed time, at latest after 3,042 reads. The other 135 have a
certified permanent tail with \(E\le2902\). Their exact profiles are
checked against every proposed minimum. The longest simulation used for
discovery here is 3,500 reads. Failure to decide any seed is an error.

### Larger exclusion caps

For each length \(r\), group together all targets assigned mass \(m+1\)
in the witness table, for \(m\ge2\). Let \(b\) be their maximum. Any
cheaper example must be represented by a length-900 prefix with at most
\(m\) black first reads and at most \(b\) completed length-\(r\) failures.
Use the two independent enumerators from [SMALL.md](SMALL.md), here
with horizon 900. The numbers below count both endpoints and all
intermediate prefixes in each search tree.

| \(r\) | Exclusion caps \(m\), with corresponding maximum targets \(b\) in parentheses | Leaves | One spare |
|---|---|---:|---:|
| 6 | 2 (10), 3 (2), 4 (1) | 2 | 0 |
| 7 | 2 (17), 3 (9), 4 (4), 5 (2) | 14 | 1 |
| 8 | 2 (29), 3 (21), 4 (6), 5 (4), 6 (1) | 55 | 2 |
| 9 | 2 (48), 3 (30), 4 (15), 5 (8), 6 (9), 9 (2), 10 (1) | 98 | 4 |
| 10 | 2 (170), 3 (44), 4 (20), 5 (14), 6 (11), 8 (7), 9 (6), 10 (2), 12 (1) | 1,091 | 16 |

Both enumerators traverse 95,102,617 prefix nodes over 28 trees and
produce identical sets of 1,260 leaves. For 363 leaves the cap is
exceeded by time 1,317 along the only continuation. All others have
certified base entries \(E\le1171\) and their exact prices avoid the
target set of their group. This settles every fully assigned leaf. No
leaf has two or more free cells. There are 23 with just one free.

### Delayed changes with an exact infinite price

For each of those 23 base words the complete price is known by time
900 and at least 104 standard readings have already occurred. Consider
one extra black cell first reached at a later time. As in the
delayed-first-change lemma take times \(900\le t<1004\), retaining only
white readings at cells absent in the preceding 104 steps. In this
calculation all 22 representatives per leaf are actual first visits.
Let \(d\) be the base drift and \(D\) the fixed discrepancy set of the
lemma. Add the extra cell and use at most 500 changed reads to do one
of the following checks.

1. Stop when the price is greater than \(b\). Verify that the read cells
   \(F\) from the change up to that stop satisfy
   \(D\cap\bigcup_{k\ge1}(F+kd)=\varnothing\).
2. Prove a new permanent period starting at \(e\ge t\), with the same
   drift \(d\). Check exactly the same disjointness for the read cells
   from \(t\) through \(e+103\). Every subsequent cell lies in a
   nonnegative translate of this set by \(d\). The test therefore holds
   for the entire future.

In either case the observed segment transfers to every possible delayed
change with the same phase. The preceding \(r-1\) letters are identical
and standard, and all previous base failures remain intact. Thus the
lower bound on price in the first case and the exact price in the
second case transfer as well. In particular the second case allows
the new price to be within budget and different from every requested
value. This is necessary when proving a minimum for an exact total.

Among 506 changes, 479 exceed the cap, with at most 427 reads from
impact. The other 27 have certified infinite tails. For the four
ten-letter targets above the low-price delayed results at cap two are

~~~text
70 74 84 88 107 114 121 122 126 128 132 136 140 144 148 152 156 159 166 169
~~~

Repeated prices are shown only once. The last value 169 illustrates
why an over-budget test alone would leave some branches open. None of
these outcomes hits a requested target. This completes the proof.

## Reproduction

~~~sh
python -B verify.py
c++ -O3 -std=c++17 bound.cpp -o bound
c++ -O3 -std=c++17 independent.cpp -o independent
python -B rectangle.py --binary ./bound --second ./independent
~~~

To compare the five-letter row against the external bins, add `--five`.
The default verification requires no external data. Without any binary
the saved leaves are only replayed. A full reproduction log is in
[checks.txt](checks.txt).

[short-leaves.txt](short-leaves.txt) has three record types. The letter
`S` precedes \(x,y,e,p\) and, when settled, the prices at lengths 6
through 10. The letter `L` precedes \(r,m,i,c,q\), the \(q\) black
first-read sites in chronological order, and \(e,p,N_r\). Here \(i\)
indexes a leaf from zero within its group and \(c\) is the internal
price at 900. A `D` record has \(r,m,i,t,x,y,e,p,N_r\) for a possible
changed trajectory using that leaf and a first impact at \(t\).
A negative \(e\) in any type is the negative prefix length at the first
certified excess and has \(p=-1\). In that case the price field, when
present, is the count reached at that stop. All nonnegative entries
and phases refer to earliest permanent tails.

