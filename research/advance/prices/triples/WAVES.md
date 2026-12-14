# Five limiting rates and a one-cell displacement

Start at the origin facing north, on the integer lattice with east and
north positive. Read white as 0, turn right on 0 and left on 1, flip the
square and move one step. Time starts at 0. The standard cyclic reading
word \(W\) of length 104 is given literally in
[three.py](../three.py). Write \(E\) for the earliest time at which the
readings permanently agree with a phase of \(W\). Let \(N_r\) count
all starting times at which the next \(r\) readings are absent from
\(W^\infty\). In every construction below the initial support has
exactly three black cells, all visited, and \(E<\infty\).

## 1. A single sequence with five rates at every length

For integers \(k\ge0\) put
\[
 A_k=(-411-2k,-384-2k),\qquad B_k=(-410-2k,-386-2k),\qquad
 S_k=\{A_k,B_k,(-20,-13)\}.
\]

**Theorem 1.** The entry time and, for every fixed \(r\ge5\), the
total \(N_r(S_k)\) are eventually affine on the classes of \(k\bmod18\).
Each function has **least eventual quasiperiod 18** and exactly five
accumulation values after division by \(k\). Here are their increments
as \(k\) increases by 18. The final column of numbers in the table
holds for every fixed \(r\ge45\) after a length-dependent threshold.

| \(k\bmod18\) | \(E\) | \(N_5\) | \(N_6\) | \(N_{10}\) | \(N_{r\ge45}\) | primitive nonstandard periods in order |
|---|---:|---:|---:|---:|---:|---|
| 3, 9, 15 | 10956 | 96 | 489 | 2754 | 5340 | 1780 |
| 1, 2, 4, 5, 6, 7, 10, 11, 12, 14 | 12160 | 140 | 633 | 3444 | 6544 | 1780, 1204 |
| 13, 16 | 15192 | 240 | 991 | 5133 | 9576 | 1780, 1204, 3032 |
| 0, 8 | 16708 | 289 | 1180 | 5998 | 11092 | 1780, 1204, 3032, 1516 |
| 17 | 20856 | 413 | 1684 | 8356 | 15240 | 1780, 1204, 3032, 5664 |

For a fixed column the five limits are its entries divided by 18.
The corresponding classes have densities \(3/18,10/18,2/18,2/18,1/18\).
At the entry-time level the adjacent differences include
\[
 E(S_{18q+17})-E(S_{18q+16})=46152+5664q,\qquad
 E(S_{18q+18})-E(S_{18q+17})=-40578-4148q.
\]

The result also permits varying lengths. Suppose \(r_k\to\infty\) and
\(r_k/k\to\lambda\in[0,\infty]\). If \(e_i\) denotes the entry increment
in class \(i\), then on that class
\[
 \lim \frac{N_{r_k}(S_k)}{k}
 = \frac{e_i}{18}-3(104-\lambda)_+ .
\]
Here \(x_+=\max(0,x)\), with a zero correction at \(+\infty\).
For the support radius \(R_k=411+2k\), assuming instead
\(r_k/R_k\to\lambda'\) and still \(r_k\to\infty\), the normalized limit
with denominator \(R_k\) is \(e_i/36-3(52-\lambda')_+\).

## 2. One move near the origin changes every total

Set \(T_k=\{A_k,B_k,(-21,-13)\}\). This moves a single marked site
one unit west while keeping the same support radius and mass.

**Theorem 2.** The longest common prefix of the two infinite reading
words has length exactly \(55998+208k\). The entry for \(T_k\) has phase
zero and
\[
 E(T_k)=65891+208k .
\]
At every \(r\ge1\),
\[
 N_r(T_k)=N_r(T_0)+
 \sum_{L\in\{20412,18733\}}\min\bigl(104k,(r-1-L)_+\bigr).
\]
Thus every fixed-length total for \(T_k\) stabilizes. At lengths 5
through 10 the constant values are \(630,2561,4995,8102,10741,12781\).

Simultaneously for **all** \(r\ge5\) and \(k\ge0\),
\[
 N_r(S_k)-N_r(T_k)
 \ \ge\ N_5(S_k)-630
 \ \ge\ 1376+96\lfloor k/18\rfloor .
\]
The first inequality is strict for \(r>5\), and at \(k=18q+3\) the
second is an equality. In particular the minimum separation over all
\(k\) in the \(q\)-th block of 18 and all lengths \(r\ge5\) is exactly
\(1376+96q\). The common prefix ends just 9,893 steps before \(T_k\)
enters the standard tail. Under the [two-cell classification](../../pair/PAIR.md),
three is the least mass for such unbounded separation, since already
the projected five-letter totals at masses at most two are bounded.

## 3. Twenty primitive nonstandard words

[The data](waves.dat) contain 31 base traces and 18 distinct ordered
lists of nonstandard periods, counting only the designated crossings.
For each listed period \(p\) there are arbitrarily long consecutive
runs of complete copies of a primitive \(p\)-word, with heading restored
and a nonzero displacement after each copy. One family has arbitrarily
long runs of four different such words in succession with fixed-length
connecting pieces. The words of any given listed length agree up to
cyclic shift. This is an existence list. The runs are finite in each
individual trace and always precede a permanent standard tail.

Write \(h\) for the magnitude of the height displacement of a primitive
repeat as defined below, \(b_r\) for its count of bad cyclic starts,
and \(L\) for its longest cyclic match with \(W\). The table follows
by comparing the periods read in the base traces with the cyclic
factors of \(W\).

| \(p\) | \(h\) | \(b_5\) | \(b_6\) | \(b_{10}\) | \(b_{46}\) | \(b_{66}\) | \(L\) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 532 | 24 | 8 | 43 | 238 | 532 | 532 | 44 |
| 1204 | 72 | 44 | 144 | 690 | 1204 | 1204 | 44 |
| 1516 | 72 | 49 | 189 | 865 | 1516 | 1516 | 34 |
| 1624 | 48 | 46 | 184 | 907 | 1624 | 1624 | 30 |
| 1780 | 24 | 32 | 163 | 918 | 1780 | 1780 | 44 |
| 2324 | 72 | 63 | 240 | 1220 | 2286 | 2324 | 65 |
| 2508 | 72 | 66 | 254 | 1293 | 2470 | 2508 | 65 |
| 2524 | 72 | 67 | 255 | 1299 | 2486 | 2524 | 65 |
| 3032 | 72 | 100 | 358 | 1689 | 3032 | 3032 | 44 |
| 3276 | 72 | 84 | 323 | 1685 | 3238 | 3276 | 65 |
| 3596 | 48 | 98 | 363 | 1779 | 3349 | 3407 | 254 |
| 4144 | 72 | 97 | 397 | 2074 | 4144 | 4144 | 45 |
| 5060 | 48 | 127 | 479 | 2392 | 4786 | 4861 | 264 |
| 5212 | 144 | 172 | 628 | 3001 | 5181 | 5203 | 74 |
| 5428 | 144 | 175 | 645 | 3092 | 5397 | 5419 | 74 |
| 5432 | 144 | 179 | 661 | 3130 | 5401 | 5423 | 74 |
| 5492 | 144 | 182 | 665 | 3156 | 5461 | 5483 | 74 |
| 5664 | 72 | 173 | 693 | 3223 | 5664 | 5664 | 44 |
| 13692 | 144 | 428 | 1610 | 7617 | 13630 | 13674 | 74 |
| 21456 | 240 | 639 | 2397 | 11689 | 21210 | 21402 | 99 |

See [CASCADE.md](CASCADE.md) for a separate, all-three-sites-moving
example combining the 1,780- and 2,324-step words. The last data row
comes from the independent [long-wave construction](../../prescribe/cascade-cross/longwave.py).
It has entry increment 64,216, including a 21,456-step return
after four standard crossings and ten 1,780-step repeats per extension.
[PASSAGES.md](PASSAGES.md) proves which earlier passes are necessary
within the aligned periodic model and why none of these twenty words
can repeat forever from a finite board.

## 4. Proof by a finite certificate and repeated translation

### Geometry and the infinite tail

A zero-based row consists of the following integers, with \(m\) groups
of four at the right.

~~~text
x1 y1 x2 y2 x3 y3 E angle c w phase m [a b P p]...
~~~

Rotate \(d=(-2,-2)\) clockwise through the given number of quarter turns.
Let \(H(z)=d\cdot z/2\), \(D=(w/4)d\) and \(H(D)=w\).
Low means \(H<c\), high means \(H\ge c+w\). The first two markers
are high and the third is low. Each group specifies a crossing
\([a,b)\), with repeat length \(P\) and primitive period \(p\mid P\).
The standard case has \(p=104\), \(P=26w\).

The finite verification simulates through time \(E+103\). It checks
agreement from \(E\) with the given phase and a disagreement just before
\(E\). For permanence let \(F\) be the displacement of these last 104
steps. The heading returns, and the boards at \(E\) and at \(E+104\)
translated back by \(F\) agree on every set
\(\{z+jF:j\ge0\}\) for \(z\) read in that period. This suffices by
induction since the first period flips the same sites in the compared
runs and the translated future is a subset of the tested rays.
Equality on all rays can be tested on the finite symmetric difference
of the two boards. Since \(F=(\pm2,\pm2)\), the determinant against
\(F\) and the parity of the first coordinate identify a whole
translate class, and the scalar product against \(F\) orders the class.
The 104 length-20 factors of \(W\) are distinct. Hence the preceding
disagreement excludes an earlier entry in any phase.

The crossings have length at least \(2P\), with \(P\ge265\) in
[the data](waves.dat). At a primitive step the head direction is
restored and the displacement is \(pD/P\) on the first, third and
subsequent odd crossings, and \(-pD/P\) on the even ones. This holds
at every pair of indices separated by \(p\) in the crossing. The first
and last full \(P\)-repeats lie on the starting and finishing sides,
respectively. Connecting paths, including the prefix and the remainder
through \(E+26w-1\), stay on the required side. Later standard reads
may recross the strip.

For \(q\ge0\) translate the two high markers and high connecting paths
by \(qD\). Leave low markers and low connecting paths fixed. Lengthen
each crossing by \(qP\) using the same periodic word. Displacements
and headings ensure the paths join. At the end continue the standard
tail from its new position. To verify every reading, fold a cell \(y\)
back by
\[
 j=\min\bigl(q,\max(0,\lfloor(H(y)-c)/w\rfloor)\bigr),\qquad
 \pi(y)=y-jD.
\]
Outside the middle strip each old cell has a single prescribed copy.
Initially \(y\) has the color of \(\pi(y)\). The chronological list
of proposed readings at \(y\) equals the original list at \(\pi(y)\).
In an ascending crossing use indices relative to its start and
subtract \(jP\) from each new index at \(y\), in a descending crossing
subtract \((q-j)P\). Inverse addition takes every original occurrence
to its copy. For the forward map, \(j>0\) implies \(H(\pi(y))\ge c\)
and \(j<q\) implies \(H(\pi(y))<c+w\). Extending an ascending
crossing by periodicity outside its original interval gives only low
cells before its start and only high cells after its end, by the first
and last full repeats. The two inequalities therefore exclude an
out-of-range index. The descending case exchanges the two sides. The
maps preserve order, even when several crossings revisit a given cell.
For a permanent tail pointing back across the strip, use the same
argument with only a starting boundary and \(P=26w\). For a tail with
zero or outward height displacement its entire path stays on the
starting side. Thus alternation of the readings at each cell proves
the proposed history by induction. In particular all original markers
remain visited.

The permanent word and the preceding conflicting letter are unchanged
relative to the new entry. Hence \(E(q)=E(0)+q\sum P\), summing over
all designated finite crossings.

### Counting all window lengths

Let \(C=1+\max L\) over the nonstandard crossings in the row, using
the preceding table. All rows have \(20\le C\le265\). For \(r<C\)
the new total is \(N_r(0)+qg_r\), where
\[
 g_r=\sum_{\text{nonstandard crossings}}(P/p)b_r .
\]
Indeed a new full repeat can be inserted at an internal boundary with
at least a full repeat on either side. The new starts then contribute
their cyclic count, while previously existing windows retain their
readings. All standard contributions vanish.

For \(r\ge C\) let \(L_j\) be the maximal finite standard match lengths
of the designated standard crossings and let \(\mathcal F\) contain
the lengths of all other maximal finite standard matches of length at
least 20, with multiplicities. Then
\[
 N_r(q)=E(q)-\sum_j(L_j+qP_j-r+1)_+
                  -\sum_{\ell\in\mathcal F}(\ell-r+1)_+ .
\]
Indeed every good length-\(r\) start before entry lies in a unique
maximal finite match by length-20 phase uniqueness. Good windows of
length \(C\) cannot traverse a seam within a nonstandard crossing,
nor can they start in its inserted block. An insertion in a standard
crossing extends just the chosen match. Any phase-consistent match
crossing the seam at length at least \(C\) shares 20 consecutive
letters with the chosen match, because the seam is at least \(C\)
from the old ends. This gives uniqueness. The permanently standard
suffix contributes no bad starts. In particular the eventual increment
for every fixed \(r\ge C\) is \(\sum_{\text{nonstandard}}P=g_r\).

### Specialization to \(S_k\)

Write \(k=18q+i\). Row \(i\) for \(0\le i<18\) has seed \(S_i\),
\(D=(-36,-36)\), and exactly three growing standard crossings with
\(P=1872\). The first nonstandard crossing has \(P=3\cdot1780\),
all following ones have \(P=p\), and \(C=45\). The formulas therefore
give the table and the variable-length limit by division by \(k\).
Only finitely many fixed matches occur among the 18 rows. Each of
the three growing match lengths is \(104k+O(1)\).

The five increments are strictly increasing for each \(5\le r\le45\)
by direct cyclic comparison. At larger fixed \(r\) the increments are
those for 45. Thus the unique maximal limiting rate belongs to the
single residue 17. If any positive integer \(a\) were an eventual
quasiperiod, the restriction to each progression modulo \(a\) would
be a polynomial of degree at most one since the function grows at
most linearly. Its quotient by \(k\) would have a single limit there.
The progression containing 17 visits residue 17 modulo 18 infinitely
often and also visits \(17+a\bmod18\) infinitely often. The latter
must be 17, proving \(18\mid a\). The same argument applies to entry
time itself.

### Specialization to \(T_k\)

At \(k=0\) use \(H=-x-y\), \(c=300\), \(w=4\), \(D=(-2,-2)\).
The maximal standard intervals are chosen as \([9977,30389)\) and
\([37265,55998)\) with \(P=104\). The first 104 steps of the ascent
and everything before them stay low. The last 104 of the ascent
through the first 104 of the descent stay high. The last 104 of the
descent through the first permanent period stay low. The final drift
is \((2,2)\). The preceding folding proof applies with only these
standard intervals. The long-window formula now holds from \(r=20\),
and shorter windows retain their counts. Subtracting the case \(k=0\)
gives the stated expression for \(T_k\).

The first reads of \(A_0,B_0\) on this trace occur at 30,389 and
30,396. Neither low candidate has been read before time 55,998, when
the head is at \((-21,-13)\) facing north. Both candidate sites are
strictly low, so the first such reading moves to \(55998+208k\),
and the first high reads move forward by \(104k\). Up to the low
reading the two initial conditions are indistinguishable. At that
time \(T_k\) reads black and \(S_k\) reads white, stepping east to
its own low marker at the very next time.

Finally set \(d_i=N_5(S_i)-630\) and \(g_{i,r}\) equal to the eventual
increment for row \(i\). All 18 cases satisfy \(d_i\ge1376\) and
\(g_{i,5}\ge96\), with both equalities at \(i=3\).
For \(6\le r\le44\) the finite minimum of
\(N_r(S_i)-N_r(T_0)-d_i\) is 5,130 and \(g_{i,r}>g_{i,5}\).
For \(r\ge45\), monotonicity of \(N_r\) in \(r\) gives the lower bound
\(N_{45}(S_k)-E(T_k)\) on the difference. After subtracting the
five-letter difference this bound has intercept
\(N_{45}(S_i)-65891-208i-d_i\ge27458\) and slope
\(g_{i,45}-3744-g_{i,5}\ge1500\) in \(q\). These checks prove the
uniform inequality including arbitrarily large windows.

## 5. Reproduction

Use Python 3.10+ with the standard library from this directory. The
only sibling dependency is [three.py](../three.py). The 31 base rows
have total entry time 6,839,722. The extra replay option simulates
one full additional translation of each base row and checks short
prices, all cutoffs and the moving match endpoints. Each finite replay
works with integer-valued complex coordinates far below \(2^{53}\).
Large query parameters are handled by integer arithmetic on the
verified base cases.

~~~sh
python -B restore.py
python -B waves.py --replay
python -B neighbor.py
~~~

[restore.py](restore.py) derives all 170 passage intervals from the
short seed tables in [the paper](../../paper/cascade.tex), with no
stored interval endpoints as input to the reconstruction. The option
--print emits the reconstructed rows. [FOREST.md](FOREST.md) gives the
separate check that the normalized increments at lengths 5 through 26
recover the nonstandard multiplicities of all 31 rows.

Examples of the two query modes follow. The first compares \(S_{18}\)
with \(T_{18}\) at length 46. The second queries row 27 after two
translations at length 66.

~~~text
python -B neighbor.py 18 46
{"S": {"k": 18, "row": 0, "q": 1, "r": 46, "n": 166738, "entry": 230330, "phase": 103, "sites": [[-447, -420], [-446, -422], [-20, -13]]}, "T": {"k": 18, "r": 46, "n": 26431, "entry": 69635, "phase": 0, "sites": [[-447, -420], [-446, -422], [-21, -13]]}, "lcp": 59742, "radius": 447, "difference": 140307}
python -B waves.py --row 27 2 66
{"q": 2, "r": 66, "n": 153747, "entry": 221800, "phase": 0, "sites": [[-459, -432], [-433, -429], [21, -12]]}
~~~

