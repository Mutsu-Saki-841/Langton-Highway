# Essential extra cells with exact spacing two

A cell is called essential here when it is initially black and eventually
read. Deleting it changes the trace at its first read. It can still be
irrelevant to a particular statistic. We use the same \(136\)-letter
word \(J\) as [sparse.py](../../reconstruction/sparse.py) and
[exact.py](../exact.py). The short finite test below permits a spacing
of just **two** standard slots. It determines the allowed spacings for
this substitution and gives all its window prices.

**Theorem.** Given any finite initial seed with permanent standard entry
\(E\), one can append any prescribed number of new essential black cells
without changing either \(N_5\) or \(N_6\). Which of the original black
cells were essential stays unchanged. In particular, for either length
\(r=5,6\) and any \(n\ge0\) the possible exact masses with every cell
essential are precisely the integers \(m\ge\mu_r(n)\) of
[TRIPLES.md](TRIPLES.md).

## Placement

Let \(p\) be the entry phase and \(A=E+(-p\bmod104)\). Move the local
origin to the position at time \(A\), and rotate the axes so that the
head points north there. These coordinates are only for specifying
the added initial cells. The initial ant and all old cells stay fixed.
Write \(H(x,y)=-x+y\), \(d=(-2,2)\). The unaltered tail from that
pose repeats \(W\) with displacement \(d\). Both \(W\) and \(J\) have
that displacement, return the heading to north, and read only sites in
\(0\le H\le10\) relative to their own starting positions.

Let \(S\) denote the original initially black sites in the local
coordinates. Choose an integer \(a\) satisfying

\[
4(a-2)>\max\bigl(\{A\}\cup\{H(z):z\in S\}\bigr).
\]

At slots \(a\le j_1<\cdots<j_k\), \(k\ge1\), put a black cell at
\(j_i d+(-7,0)\) on the **initial** board. Propose \(J\) at each
marked slot, \(W\) elsewhere, starting the slot count at zero at
time \(A\).

## Necessity and sufficiency for the proposed trace

The part before \(A\) reads only cells with \(H\le A\). All original
black cells and this entire part of the trace lie below the starting
height of slot \(a-2\). Every new marker has height \(4j+7\), and every
earlier slot ends its footprint at height at most \(4j+6\). Later
markers, even in the very next slot, lie above the current footprint.
Thus no reading before the first replacement changes, and no old
initial black cell can be read during or after it on either path.

For a slot \(j\ge j_1\) only the preceding two footprints can affect
its read cells, since \(4(j-3)+10<4j\). In coordinates based at
slot \(j-2\), start with the three possible markers prescribed by the
three slots. Toggle exactly the cells visited by the proposed first
two words, using their letters to determine the turns. For the third
word check the physical color at every step. This is a conditional
test on the two footprints, without assuming the first two words can
themselves start from an empty past.

| Test of third slot | Ordered triples |
|---|---|
| passes | \(WWW,\ WWJ,\ WJW,\ JWW,\ JWJ,\ JJW\) |
| fails | \(WJJ,\ JJJ\) |

The eight tests in [slots.py](slots.py) also verify both poses,
the height bounds, and the first visit of each marker at offset 89
of its word \(J\). Induction now proves the proposed infinite trace
exactly when consecutive marked indices differ by at least two.
This necessity concerns these specified words and positions. Other
traces with adjacent markers are outside the assertion.

A direct comparison gives \(J[0:89]=W[0:89]\),
\(J[89]\ne W[89]\), \(J[125:]=W[93:]\) and \(J[124]\ne W[92]\).
The cyclic length-20 factors of \(W\) distinguish its phases. The
last altered word therefore gives the exact new entry and phase

\[
E'=A+104j_k+32(k-1)+125,\qquad p'=93.
\]

For a minimum seed all its initially black cells have been read or
will be read, since otherwise one could delete a cell. Applying the
construction with \(k=m-\mu_r(n)\) gives the theorem once the prices
below are checked. When \(k=0\) use the unchanged minimum seed.

## All window prices

For \(1\le r\le44\) the increase is \(k\) times the number of bad
length-\(r\) starts wholly inside \(WJW\). There is at least one full
\(W\) between replacements. Each changed window intersects exactly
one \(J\), and the intervening standard windows contribute zero.
The increases per new cell for \(r=5,\ldots,10\) are respectively

\[
0,\ 0,\ 4,\ 8,\ 11,\ 14 .
\]

For \(r\ge45\), put

\[
L_0=A-E+104j_1+89,\qquad
L_i=104(j_{i+1}-j_i)-4\quad(1\le i<k).
\]

Then

\[
N'_r-N_r=36k+\sum_{i=0}^{k-1}\min(L_i,r-1).
\]

Indeed the good length-45 starts inside \(WJW\) are precisely
\(0,\ldots,193-45\) and \(229,\ldots,344-45\), checked by direct
enumeration. The matched intervals are individually consistent
with one phase by the displayed letter equalities and the intervening
copies of \(W\). From the old entry onwards the finite matches of
length at least 45 are therefore exactly the intervals of lengths
\(L_i\), followed by the permanent ray at \(E'\). Starts before \(E\)
are unaffected at every order. A match starting there and reaching
20 letters into the old tail would, by phase uniqueness, have made
the old entry earlier. The earliest alteration is well beyond those
20 letters. Subtract \(\sum_i(L_i-r+1)_+\) from
\(E'-E=36k+\sum_iL_i\) to get the formula.

In particular \(L_i\ge204\) for all \(i\). Every length from 45 to
205 has the same linear price \(k(r+35)\) regardless of placements.
At length 206 a gap of two slots already costs one less than a gap
of three. With fixed last slot \(b\) and \(k\ge1\), there are
\(\binom{b-a-k+1}{k-1}\) choices when \(b\ge a+2(k-1)\), by
subtracting an extra compulsory gap at each step. All have the same
entry and all totals up to 205. Fixing the first index and permuting
the gaps preserves **every** total, since the formula uses only their
multiset. Distinct permutations give distinct initial sets.

## Verification and query

Run from this directory. The first command also compares the formula
with five direct replays for every length from 5 through 104. The
second gives a mass-four seed with exactly five six-letter defects.

~~~text
python -B slots.py
Passing last-slot tests WWW WWJ WJW JWW JWJ JJW
Increments at lengths 5 through 10 0 0 4 8 11 14
PASS
python -B slots.py 5 4
{"r": 6, "n": 5, "mass": 4, "sites": [[-2, 1], [-1, 0], [106, 110], [110, 114]], "entry": 5972, "phase": 93}
~~~

The six-letter query `add_mass(n,m)` uses [six.py](six.py), whose
long moving roots have their phase-zero pose translated by \(qD\).
Thus even a very large target does not require a long simulation to
find the anchor. The general function `extend` uses any already
certified phase-zero pose with the absolute original seed, specified
time and heading, and a nonempty list of legal indices.

