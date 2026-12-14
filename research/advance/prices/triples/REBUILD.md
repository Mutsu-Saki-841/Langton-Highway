# Verification, discovery and file layout

The mathematical assertions and the slot operation are in
[TRIPLES.md](TRIPLES.md) and [SLOTS.md](SLOTS.md). Finite search
is optional. Certification uses the recorded roots as witnesses and
checks their trajectories from time zero, including infinite tails.
The inherited exclusion problems are separate and have their own
instructions in the cited two-cell and small-target directories.

## Commands

Run in this directory with a C++17 compiler and Python 3.10 or later.
On Windows use the corresponding executable names ending in `.exe`.

~~~sh
c++ -std=c++17 -O3 audit.cpp -o audit
python -B verify_short.py ./audit --pairs
python -B literal.py
python -B slots.py
python -B check.py --profiles --audit ./audit
~~~

The first two Python commands cover the common six-window construction.
The third checks the isolated replacements and some combined replays.
The fourth includes the smaller length-6 construction and the
supplementary banks. With `--wave-only` in place of the last two
options, `check.py` can verify the 163 positive roots without any
price-bin input. [checks.txt](checks.txt) records sizes, arithmetic
checks and byte hashes.

The common construction is queried by `python -B short.py r n`.
Use `python -B six.py n` for the smaller, unrotated length-6 bank.
The two programs can return different witnesses of the same minimum mass.
The length-6 exact-mass extension is `python -B slots.py n m`.

## Verifier protocol

Input to `audit` is a filename or `-` for standard input, followed
optionally by the path to [wave.txt](wave.txt). It emits one line of
integers per successful row on standard output. An error aborts the run.
The message on standard error gives the number of rows, sum of \(E\)
and increments at lengths 5 through 45. Use the exit code and row
count in addition to any output. All indices are zero-based. Coordinates
are east and north, intervals are half-open, and all input rows here
contain small integers.

The base record is

~~~text
x1 y1 x2 y2 x3 y3 E s1 t1 s2 t2 u v c angle
~~~

It has the meaning in [TRIPLES.md](TRIPLES.md). Optional fields are
one of the following.

* Add `phase N6 N7 N8 N9 N10` for [short.txt](short.txt).
* Add `k a1 b1 ... ak bk` for additional finite standard crossings
  after the wave, first down, then up, alternating. After the last
  crossing the final side is determined by this parity. The first 624
  reads from entry must stay on that side. This is the format of
  [cross.txt.gz](cross.txt.gz) after decompression.
* The unrotated 29-column [roots.txt.gz](roots.txt.gz) has a separate
  layout given below. The verifier supplies \(s_1=9977\) and angle zero.

For all of these the output is

~~~text
id E phase R A B C first1 first2 first3 N5 ... N45 count L1 ... Lcount
~~~

The final list is the sorted multiset of lengths at least 45 of finite
maximal standard matches except the designated standard crossings.
For the two high sites let \(A\) be the largest signed coordinate in
the corresponding drift direction and \(B\) the largest opposite signed
coordinate. Let \(C\) be the Chebyshev norm of the low site. Then \(R\)
is the initial radius at \(q=0\) and the translated radius is exactly
\(\max(A+12q,B-12q,C)\). The three first-read times refer to the
untranslated instance. In auxiliary mode an input of six integers
`m E x1 y1 x2 y2` with \(0\le m\le2\) uses just the first \(m\) sites
and returns `id E phase N5 ... N10`.

The checker simulates in coordinates \(u=x+y,\ v=x-y\). It guards the
box \([-4096,4095]^2\) in these coordinates and the time \(E\le
2\,000\,000\). A color bit and three flags retain first-hit data and the
toggle parities since \(E\) and \(E+104\). The boards at both times are
therefore exactly recoverable. If the first standard period reads the
sites \(F\), translates by \(d_0\) and restores the heading, it suffices
to require

\[
B_{E+104}(z+d_0)=B_E(z)
   \quad (z\in F+\mathbb Z_{\ge0}d_0).
\]

Indeed these are all future comparisons needed to repeat one period
and inductively pass to the next. The checker follows the rays until
they leave the finite box. Beyond it both boards are white, and the
rays cannot re-enter. The color word through \(E+624\) is also checked.

To count bad windows, the length of the longest matching suffix through
each time is recovered from a 20-bit lookup and the preceding length.
At most one standard phase has any specified 20-letter factor. A phase
continuation adds one, a different recognized phase starts at length 20,
and shorter matches use the table directly. For length \(r\le45\)
take the number of suffix lengths below \(r\) through time \(E+103\),
then subtract the \(r-1\) incomplete windows. The final suffix length
must be exactly 104, certifying earliest entry. Ends of runs of length
at least 45 give all maximal finite long matches.

## Supplementary banks

[six.txt](six.txt) records

~~~text
N6 phase x1 y1 x2 y2 x3 y3 E t1 s2 t2 u v
~~~

with fixed \(s_1=9977,c=214\), angle zero and nonnegative final
height drift. There is one line per residue modulo 163. The smallest
and largest starting prices are 4,176 and 7,747. This gives every
integer from 7,585 up, overlapping the two-site range through 9,103.

The 10,238 sorted lines of [roots.txt.gz](roots.txt.gz) are

~~~text
x1 y1 x2 y2 x3 y3 E t1 s2 t2 u v c finalHeading
N5 N6 N7 N8 N9 N10 p5 p6 p7 p8 p9 p10 highId lowId delay
~~~

on a single line per root. The \(p_r\) are wave increments. The
heading is measured at a phase-zero pose of the final standard ray,
clockwise from north. The three trailing search labels play no role in
certification. [bridge.dat](bridge.dat) is an additional base record,
with entry 130,965 congruent to 761 modulo 3,028. It comes from labels
\((32850,1,5)\) by translating all three sites by \((-40,-40)\) and
recertifying.

[cross.txt.gz](cross.txt.gz) includes 1,169 examples with one further
finite crossing and 82 with two more. These were located by increasing
the separation of the high and low sites, following returns after the
wave and testing all feasible cuts for the observed long standard
intervals. For each recorded root the verifier checks the entire set
of crossings, the entry and all the other long matches. For example,
row 858 gives \(N_{76}=125259\equiv659\bmod1780\). In general if
there are \(m\) designated standard crossings including the initial
two, then \(E(q)=E(0)+(1780+624m)q\). The changing summands in the
long-window formula in [TRIPLES.md](TRIPLES.md) use all \(m\) lengths.

## Optional search replays

~~~sh
c++ -std=c++17 -O3 discover.cpp -o discover
python -B discover.py ./discover --survey
~~~

Omit `--survey` to start with [high.txt](high.txt) and
[low.txt](low.txt). The survey uses the tables in
[the independent pair audit](../../pair-audit/COVER.md).
From 22 delayed first contacts it considers return children shifted
by \((-200,-200)\), with 61 samples for each selected ray. The 53,079
trials give 66 high pairs admitting the selected east-heading phase-zero
return at \((-115,-106)\). Each high line is
`id time x1 y1 x2 y2`. The low search branches on first visits after
that return for the reference pair
\(\{(-276,-256),(-272,-256)\}\). It records 53 candidates
`id x3 y3 age`, using the time from the return pose until a renewed
nonstandard ascent reaches height 290. All \(66\cdot53\cdot6\)
joins are tried with the high pair moved by \((-2j,-2j)\),
\(j=0,\ldots,5\). Their output reproduces the 10,238-row bank.
Of these 1,040 pass the common cut, final direction and five selected
low labels \(2,46,48,51,52\). Minimizing first \(N_6\) and then \(E\)
per residue, with a lexicographic tie break, reproduces [six.txt](six.txt).
This search uses heuristic time, position and activity filters.
No completeness of the search is asserted.

[select_short.py](select_short.py) records the optional selection
algorithm for the larger, rotated study. It accepts a 36,906-line
base-record candidate file and its `audit` output. Those search inputs
are external to this small certificate. The output is checked against
[short.txt](short.txt). Group the candidates by \(N_{10}\bmod918\)
and choose one per group. At lengths 6 through 9 each residue must
be covered at or before both its first missing two-site value above 210
and the allowed maximum starting value. There are 1,810 such constraints.
The same cutoff test filters the length-10 groups. A seeded greedy
choice left 51 uncovered constraints. After 473 exchanges there were
none. The length-5 projection is checked directly on the selected
bank, as are all other prices and coverage conditions in
[verify_short.py](verify_short.py). Verification requires neither the
search inputs nor the selection algorithm.

