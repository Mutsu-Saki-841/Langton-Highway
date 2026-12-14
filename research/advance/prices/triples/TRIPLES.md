# Three cells and exact totals at six window lengths

## Statement

Use the reading and time conventions of [SMALL.md](../small/SMALL.md).
The initial head is at the origin facing north. A white read gives a
right turn and a black read a left turn, followed by flipping the cell and
moving. \(W\) is the standard 104-letter cyclic word. Entry \(E\) means the
earliest start of a permanent phase of \(W\). The whole infinite trace has
\(N_r\) starting positions at which the length-\(r\) word is absent from
\(W^\infty\). We minimize initial mass subject to \(E<\infty\) and
**exactly** \(N_r=n\). Denote the answer by \(\mu_r(n)\).

**Theorem.** For every \(5\le r\le10\) and every integer \(n\ge0\)
the minimum is attained. The following rules determine it exactly.

1. On blank, the six totals are \(199,885,1718,2850,3794,4542\).
   At the corresponding total the minimum is zero.
2. Otherwise take one if the target occurs in the complete one-cell
   projection at this length, then two if it occurs in the two-cell
   projection. These finite sets are the rows of
   [price-bins.txt.gz](../price-bins.txt.gz) grouped by mass and length.
3. Take the mass in the following table at the exceptional small
   targets. At every remaining target take **three**.

| Length | Targets with minimum above three, grouped by minimum |
|---|---|
| 5 | none |
| 6 | \(4\mapsto\{2\}\), \(5\mapsto\{0,1\}\) |
| 7 | \(4\mapsto\{6,7,9\}\), \(5\mapsto\{0,3,4\}\), \(6\mapsto\{1,2\}\) |
| 8 | \(4\mapsto\{7,9,10,12,21\}\), \(5\mapsto\{0,5,6\}\), \(6\mapsto\{2,3,4\}\), \(7\mapsto\{1\}\) |
| 9 | \(4\mapsto\{11,17,18,19,24,30\}\), \(5\mapsto\{3,10,12,13,15\}\), \(6\mapsto\{6,7,8\}\), \(7\mapsto\{4,5,9\}\), \(10\mapsto\{2\}\), \(11\mapsto\{0,1\}\) |
| 10 | \(4\mapsto\{17,22,24,25,26,29,39,40,44\}\), \(5\mapsto\{8,15,16,18,19,20\}\), \(6\mapsto\{10,12,13,14\}\), \(7\mapsto\{9,11\}\), \(9\mapsto\{5,7\}\), \(10\mapsto\{3,4,6\}\), \(11\mapsto\{0,2\}\), \(13\mapsto\{1\}\) |

In particular the least target from which all larger integers are
attainable at cap three is respectively \(0,3,10,22,31,45\).
Here are the numbers of targets with true minimum one and two, and the
largest totals at those masses.

| \(r\) | Number at one | Number at two | Maximum at one | Maximum at two |
|---|---:|---:|---:|---:|
| 5 | 568 | 3,595 | 2,850 | 7,501 |
| 6 | 1,011 | 12,912 | 11,371 | 29,901 |
| 7 | 1,182 | 23,160 | 21,896 | 57,247 |
| 8 | 1,275 | 35,217 | 35,423 | 92,461 |
| 9 | 1,317 | 45,053 | 46,989 | 122,604 |
| 10 | 1,330 | 52,428 | 56,163 | 146,154 |

Only the upper construction for unbounded targets is new to this
calculation. The lower bounds use the
[all-coordinate partition](../../pair/PAIR.md), its
[independent coverage check](../../pair-audit/COVER.md), the
[price projection](../audit.py) and the
[small rectangular table](../small/RECTANGLE.md). Three-cell
unboundedness alone already follows from
[imfinn's three-cell family](../../wave/README.md), whose nonstandard
period has length 2,752. Here a different period, of length 1,780,
supports exact totals across entire residue systems. At length 5 there
is also the simpler slope-one construction in [three.py](../three.py).

Every minimum witness has all its black cells visited, since an unvisited
one could be removed. If inessential cells are allowed one can increase
the mass arbitrarily by adding cells outside the visited set. For lengths
5 and 6 [SLOTS.md](SLOTS.md) gives a stronger operation making every
extra cell essential.

## A common bank of 918 roots

A root is a triple of sites, its certified entry and three ordered
periodic intervals. Write
\(d\) for a clockwise quarter-turn rotation of \((-2,-2)\), allowing
0 through 3 turns. Put

\[
H(z)=d\cdot z/2,\qquad D=6d,\qquad H(D)=24 .
\]

For an integer \(c>0\) define low and high by \(H<c\) and
\(H\ge c+24\), respectively. Two initial black sites are high and
one is low. The finite trace runs through three distinguished intervals
in the following order.

| Piece | Word | Repeat length | Displacement |
|---|---|---:|---|
| First ascent | a phase of \(W\) | 624 | \(D\) |
| Descent | a phase of \(W\) | 624 | \(-D\) |
| Second ascent | a phase of [the wave](wave.txt) | 1,780 | \(D\) |

The repeat for a standard piece is six standard periods. Each indicated
piece contains at least two repeats. The first and last full repeats lie
on the starting and finishing sides. Between the pieces, including the
prefix before the first ascent, the read cells stay on the required side.
After the wave, the rest up to entry and the first 624 permanent-tail
reads stay high. The tail can later return to the low side. This is
permitted and costs no new failures.

The 163 six-letter roots in [six.txt](six.txt) all use \(c=214\) and
\(d=(-2,-2)\). A larger search over rotations and different histories
before the first ascent supplies [short.txt](short.txt). Its 918 rows
give a common construction for all six lengths. The 163-root table
alone already proves the full length-6 theorem.

### Inserting equally many repeats

For \(q\ge0\) translate the first two sites by \(qD\) and leave the
third fixed. Lengthen each distinguished piece by \(q\) repeats.
Translate high connecting paths by \(qD\), keeping low connecting paths
fixed. The endpoints and directions agree by the repeat displacements.

To check the read bits, fold a cell \(y\) back to the original board
by putting

\[
j(y)=\min\bigl(q,\max(0,\lfloor(H(y)-c)/24\rfloor)\bigr),
\qquad \pi(y)=y-j(y)D .
\]

Outside the central strip an original cell has only its prescribed
low or high copy. Every cell initially has the color of \(\pi(y)\).
For each fixed \(y\) the chronological list of its proposed readings
is precisely the original list at \(\pi(y)\).

Here are the details for a crossing with original length \(l\) and
repeat length \(p\). Use indices relative to the start of the crossing,
and extend its periodic positions and headings to all integer indices
with displacement \(D\) or \(-D\). On an ascent the new indices at
\(y\) correspond to old indices at \(\pi(y)\) by subtracting \(jp\).
On a descent subtract \((q-j)p\). The inverse addition sends each
original index to the lengthened segment. To see that the subtraction
loses no index, observe that \(j>0\) forces \(H(\pi(y))\ge c\) and
\(j<q\) forces \(H(\pi(y))<c+24\). An ascent extended backwards lies
low before index zero and extended forwards lies high from index \(l\).
The inequalities thus rule out an index below zero or at least \(l\).
On a descent the two exterior sides exchange roles. The index maps
preserve order. For an infinite final standard ray directed across the
strip, the same argument uses just its starting boundary. If it points
away or has zero height drift it stays on its starting side by the
first full repeat. This proves the assertion about the chronological
lists. Initial agreement and alternation at every visit now prove the
whole proposed path by induction.

Consequently the entry phase is fixed and

\[
E(q)=E(0)+3028q .
\]

The disagreement immediately before entry persists, so this is the
first permanent entry. For \(5\le r\le45\) insertion well inside a
periodic piece contributes the number of cyclic bad starts in one
repeat. This follows by inserting at an internal seam with a full repeat
on either side. The two standard contributions vanish. The wave is
primitive, and the six increments at lengths 5 through 10 are
\(32,163,346,554,747,918\), checked directly against \(W\).

### Coverage and optimal bank size for this increment

For each length and residue take the least root price \(a_j\) in
that class modulo the wave increment \(p_r\). Every target in that
class from \(a_j\) on is attained by \(q=(n-a_j)/p_r\). Thus
\(\max_j a_j-p_r+1\) starts the consecutive range of that bank. The
verifier checks every residue. The resulting starts are properties of
the bank, distinct from the sharp mass-three cutoffs.

| \(r\) | \(p_r\) | Consecutive range from these roots | First missing two-site value above 210 |
|---|---:|---:|---:|
| 5 | 32 | 833 | 2,951 |
| 6 | 163 | 4,329 | 9,104 |
| 7 | 346 | 10,012 | 15,732 |
| 8 | 554 | 17,203 | 21,336 |
| 9 | 747 | 26,979 | 23,786 |
| 10 | 918 | 33,051 | 26,094 |

For every integer \(n\) from 211 to the start of the consecutive range,
[verify_short.py](verify_short.py) checks membership in the two-site
projection or \(n\ge a_{n\bmod p_r}\). This matters at 9 and 10, where
some classes work earlier than the consecutive range. There are zero
gaps. Together with the small table this proves all upper bounds.
Every construction using only these single-progressions of stride 918
at length 10 needs at least 918 roots to cover every sufficiently large
integer. The common bank attains this count. This minimality statement
concerns that fixed step size.

### All longer windows of a root

The wave has no cyclic good window of length 45. List the finite maximal
phase-consistent matches of \(W\) of length at least 45. The two selected
standard crossings are such matches. Only their lengths increase, by
\(624q\) each. Indeed, inserting well inside one of them leaves both
endpoints fixed relative to their adjacent words. The 104 cyclic
length-20 factors are distinct, so there is a unique phase throughout
any matching region containing 20 common letters. No other maximal
match can enter the interior insertion seam. In the wave the seam is
separated from all good length-45 starts. Hence for \(r\ge45\),

\[
N_r(q)=E(0)+3028q
 -\sum_{i=1}^{2}(L_i+624q-r+1)_+
 -\sum_{\ell\in\mathcal L}(\ell-r+1)_+ ,
\]

where \(L_i\) are the two crossing lengths and \(\mathcal L\) lists all
other finite matches with multiplicity. The optional
[extra crossings](REBUILD.md) obey the same formula with one more
growing summand and another \(624q\) in the entry time per additional
finite standard crossing.

## Verification and queries

The initial seed always uses Cartesian coordinates with east and north
positive. The first reading is time zero. In each row of
[short.txt](short.txt), the 21 integers are

~~~text
x1 y1 x2 y2 x3 y3 E s1 t1 s2 t2 u v c angle phase N6 N7 N8 N9 N10
~~~

The distinguished intervals are \([s_1,t_1),[s_2,t_2),[u,v)\).
The angle is in clockwise quarter turns and phase means the reading at
entry is \(W[\mathrm{phase}]\). Each row number starting at zero is the
residue of \(N_{10}\) modulo 918. The five-letter projection is recorded
as 32 pairs of starting value and row number in [short.py](short.py)
and checked against the complete replay. The corresponding query
returns a minimum seed for any target.

~~~text
python -B short.py 10 26094
{"r": 10, "n": 26094, "sites": [[278, -287], [282, -293], [2, 9]], "entry": 79739, "mass": 3, "phase": 0}
python -B short.py 7 15732
{"r": 7, "n": 15732, "sites": [[506, -509], [506, -505], [1, 13]], "entry": 133439, "mass": 3, "phase": 0}
~~~

The minimum-mass query uses the already verified finite tables in
[small](../small/SMALL.md) at \(n\le210\) and the price bins as needed
for one or two cells. At larger targets than the two-site maximum
[short.py](short.py) and [short.txt](short.txt) alone suffice.

Run the following from this directory with Python 3.10+ and C++17.

~~~sh
c++ -std=c++17 -O3 audit.cpp -o audit
python -B verify_short.py ./audit --pairs
python -B literal.py
~~~

The first verification checks the 918 roots in diagonal coordinates,
with a direct scan of the cyclic length-20 factors and their suffixes.
The flag `--pairs` also directly replays the blank, one- and two-cell
positive witnesses. The independent exhaustiveness statement about
their projected prices still comes from the two-site classification.
[literal.py](literal.py) checks the 918 trajectories again by Cartesian
quarter turns and literal factor comparisons. The selected rows have
total entry time 72,437,199. Both tail proofs use the one-period
translated-board induction in [SMALL.md](../small/SMALL.md).
The diagonal checker follows every forward ray of a read site, while
the Cartesian checker groups the rays by determinant and parity.

[REBUILD.md](REBUILD.md) describes search, supplementary certificates,
data formats and independent replays. [CASCADE.md](CASCADE.md) provides
a Chinese guide and an example with all three marks moving.
[WAVES.md](WAVES.md)
gives 20 different nonstandard periods, a sequence with five limiting
rates for every fixed length at least five, and a uniform separation
of all these totals by moving one initial mark a single step.
[PASSAGES.md](PASSAGES.md) gives the minimum histories of the twenty
words in the model of aligned periodic passages.
[FOREST.md](FOREST.md) covers all histories under the 23 specified rules,
including signed and alternating tests and recovery of passage counts.
The combined [paper](../../paper/cascade.tex) separates the trajectory
results from the strip model. No claim here requires a general convergence
theorem for Langton's ant.

