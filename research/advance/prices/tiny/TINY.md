# All exact small targets at every width

Place the head at the origin facing north. At time zero and each later time
it reads a cell, turns right on white (0) or left on black (1), flips the
cell and advances. An initial black set is any finite subset of
\(\mathbb Z^2\). Use the 104-letter word \(W\) in
[tiny_lookup.py](tiny_lookup.py), and index its phases from 0. A good word
is a cyclic factor of \(W\), allowing arbitrarily many laps.

Let \(N_r\) count **starting positions** of bad length-\(r\) windows in the
entire forward reading. Let \(E\) be the least time from which the reading
agrees forever with one phase of \(W\). We study

\[
 \mu_r(n)=\min_{E<\infty,\ N_r=n} |S|,\qquad
 \lambda(n)=\min_{E=n}|S|,
\]

where \(S\) is the initial black set. In particular we keep an explicit
finite-entry requirement even at short widths. At \(r\ge21\), finiteness
of \(N_r\) already implies finite entry, since all cyclic 20-letter factors
are distinct.

## Result and use

For \(0\le n\le210\) and every \(r\ge5\), [tiny-table.txt](tiny-table.txt)
gives the exact minimum. A row is

\[
 n,\ \mu_5(n),\ \mu_6(n),\ \ldots,\ \mu_{n+21}(n).
\]

The last value applies to every greater width. The result proved here
independently of the neighboring searches is the entire middle region
\(11\le r\le n+20\), including \(\lambda(n)=\mu_{n+20}(n)\).
There are 24,265 such pairs. Their mass distribution is

| Minimum | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pairs | 54 | 1608 | 8652 | 7967 | 3838 | 460 | 469 | 347 | 210 | 306 | 219 | 81 | 54 |

The short-width lower bounds use [SMALL.md](../small/SMALL.md) and
[RECTANGLE.md](../small/RECTANGLE.md). All upper witnesses, including
these short widths, are replayed here. The far end follows from the
elementary phase argument below. A separate refinement in
[DIAGONAL.md](DIAGONAL.md) locates the sharp transition for actual
readings and for minimum masses. It gives \(\mu_r(n)=\lambda(n)\) at
\(r\ge n+12\) for **every** nonnegative \(n\), while
\(\mu_{13}(2)=11<13=\lambda(2)\).

From this directory, the following commands need only Python 3.10+ and
its standard library.

~~~sh
python -B tiny_lookup.py 13 2
python -B tiny_check.py --outer
python -B diagonal.py --prefix
~~~

In Python, `tiny_lookup.witness(r,n)` returns a dictionary with
`r,n,sites,entry,mass,phase`, matching the neighboring interface.
`tiny_lookup.minimum(r,n)` returns just the mass. The query uses only
[tiny-runs.txt](tiny-runs.txt) and [tiny-seeds.txt](tiny-seeds.txt).
Each seed line contains \(E,p,m\) and \(m\) coordinate pairs. Each run
line contains \(n\) followed by pairs of a starting width and a
zero-based seed index. A pair applies up to the next start, and the final
pair applies forever. For instance, the first command returns an
11-cell witness, together with the actual permanent-entry time and phase.

For a **complete** recalculation, also rebuild both independent implementations
of the finite prefix search with a C++17 compiler. For Windows specify the
executable paths with the `.exe` suffix. The `--outer` flag compares
against the published short rows and worst-case prices. It needs the
neighboring folders.

~~~sh
c++ -O3 -std=c++17 profile.cpp -o profile
c++ -O3 -std=c++17 literal.cpp -o literal
python -B tiny_check.py --run ./profile --audit ./literal --jobs 4 --outer
~~~

Without `--run` the checker replays all upper witnesses and the archived
continuations. This mode alone does not verify that the saved prefix
list is exhaustive. The dual run checks equality of every terminal list,
every node count and the entire [leaf archive](tiny-leaves.txt).
[checks.txt](checks.txt) records the dual run and the diagonal checks.
These are reproducible finite calculations in ordinary arithmetic.
They are outside the Lean proof closures.

## 1. Permanent tails and prices

Suppose the head at time \(e\) reads a full period of \(W\) from phase
\(p\). It returns to the same heading and translates by
\(d=(\pm2,\pm2)\). Let \(B_t\) be the black set before reading at
time \(t\), let \(P_e\) be the set of the 104 read positions, and form

\[
 \Delta_e=B_{e+104}\ \triangle\ (B_e+d).
\]

Require \(\Delta_e\cap(P_e+jd)=\varnothing\) for every integer \(j\ge1\).
The condition has an exact finite test. Two points are on the same
\(d\mathbb Z\)-orbit precisely when \(x d_y-y d_x\) and \(x\bmod 2\)
agree. Along that orbit the dot product with \(d\) increases by 8 each
step. Store the largest dot product of a discrepancy on each orbit.

After \(i\) copies, the discrepancy from the initial board shifted by \(id\)
is contained in the union of \(\Delta_e+hd\) over \(0\le h<i\).
The hypothesis keeps these sets away from the next copy. The same
reads therefore occur and the same flips cancel in the comparison.
This proves the union statement inductively as well as permanent entry.
A mismatch between the bit at \(e-1\) and \(W_{p-1}\) when \(e>0\)
ensures minimality, by the unique 20-letter phases. A finite run is used
only to propose the candidate. The test on the discrepancy proves its
entire future.

For each start \(i<e\) the checker finds the first length at which the
reading fails to match \(W\), by testing actual byte strings. Its
cumulative histogram gives every \(N_r\) through width 230. Beyond
entry all starts are good. Any good start \(i<E\) has \(i+r\le E+19\),
since sharing 20 bits with the permanent suffix would force its phase
and contradict minimality at \(E-1\). Taking the last such start forces at least
\(r-20\) bad starts immediately before \(E\). At the equality endpoint \(r=n+20\)
one needs the physical check below.

More precisely the elementary argument alone yields \(N_r=n\)
if and only if \(E=n\) for \(r\ge n+21\). To also include \(n+20\)
observe that the sole equality case would have a length-19 overlap
between distinct phases, differing just before and just after the
overlap. The phase pairs, indexed by the first bit after it, are
\((61,76),(76,61)\). With the shortest possible left length 20,
replaying the prescribed path forces a repeated cell to have the wrong
color within 81 right-hand bits in both cases. This is checked by
`diagonal.py --local`. It is a small part of the sharper physical
criterion in [DIAGONAL.md](DIAGONAL.md). Consequently the middle table
also recovers \(\lambda(n)\) directly.

The 1,562 distinct archived seeds serve 7,021 width intervals.
Of these seeds 1,009 serve the middle region. The checker verifies
earliest entry, all prices in each declared interval, the terminal
condition \(E=n\) on its infinite interval, and the use of every
listed cell. Its conclusions do not require trust in how candidates
were discovered.

## 2. A lower search over all positions

Write \(D_r(t)\) here for the number of starts \(i<t\) whose **observed**
prefix of length \(\min(r,t-i)\) is already bad, using \(t\) observed
bits. A failed prefix cannot become good on extension.
Hence \(D_r(t)\) is nondecreasing in both arguments and is at most the
final \(N_r\). In particular a failed partial window counts at once.

Denote the proposed middle price at \((n,r)\) by \(v(n,r)\).
For each \(m=1,\ldots,12\), consider all pairs with \(v(n,r)=m+1\).
For every represented width retain the largest such target \(b_r\),
then in order of increasing width retain only strict records of \(b_r\).
A removed inequality \(D_r(t)\le b_r\) implies a retained one of
no greater width and no smaller bound. A cheaper witness for any pair
in this group must therefore have at every time

\[
             \exists r\text{ retained}\quad D_r(t)\le b_r .
\]

This disjunction can be looser than the original target set.
Every unresolved leaf is later checked against the **actual** pairs.
An all-white board exceeds 210 forced width-11 failures after 499
reads, which excludes mass zero throughout the middle region.

At an unvisited position branch on white or black, spending one unit
of mass for a first black. At a visited position the previous read fixes
the opposite bit. The coordinate path and every read are then determined
at each branch. Every initial set of at most \(m\) black cells is traced
by one such path, regardless of how far away its cells lie. Stop when
all retained inequalities fail, or after \(H=1200\) reads. There is no
bounding box assumption.

### Two finite implementations

In [profile.cpp](profile.cpp) let \(q\) be the largest retained width.
The automaton state is the longest good suffix up to length \(q\).
If its length changes from \(h\) to \(h'\) after an appended read,
the newly failed count is

\[
  \delta_r=\max\{0,\min(r,h+1)-h'\}.
\]

The previously unfinished possible starts give suffixes of lengths
1 through \(\min(r,h+1)\) after the new bit. Exactly those longer
than \(h'\) fail. The automaton therefore needs only the longest
previous good suffix and the new bit. The program stores \(D_q\) and
the credits \(b_r+D_q-D_r\). With \(u=\min(q,h+1)\), each credit
increases by \(\min(\delta_q,\max(0,u-r))\). It prunes when \(D_q\)
exceeds the largest credit.

The second search in [literal.cpp](literal.cpp) uses
\((x+y,x-y)\) coordinates, signed last reads and the opposite
first-visit order. It visits the outstanding suffixes in decreasing
length until a good suffix is found, at which point all shorter ones
are good too. A first failure at length \(j\) is charged at the first
retained width at least \(j\), so prefix sums recover the bounds.
A suffix through length 20 is looked up as its literal binary word
with a leading marker. Longer ones have at most one possible phase
by their final 20 bits, and are compared in full with that phase.
All retained widths are at most 43, below the 63-bit limit. No
probabilistic equality is used. During 1200 steps the absolute
coordinates in either system are at most 1200, strictly inside both
array margins. The counters of visited nodes are 64-bit.

| Mass cap | Visited nodes | Leaves | Later excess | One cell spare | Delayed reentries |
|---|---:|---:|---:|---:|---:|
| 1 | 50,325 | 8 | 0 | 0 | 0 |
| 2 | 1,551,225 | 366 | 74 | 3 | 5 |
| 3 | 5,774,055 | 161 | 26 | 3 | 2 |
| 4 | 25,262,462 | 62 | 2 | 3 | 0 |
| 5 | 33,638,259 | 36 | 0 | 4 | 0 |
| 6 | 43,444,196 | 11 | 2 | 1 | 0 |
| 7 | 78,310,381 | 11 | 0 | 1 | 0 |
| 8 | 84,282,668 | 0 | 0 | 0 | 0 |
| 9 | 130,532,713 | 9 | 0 | 0 | 0 |
| 10 | 142,129,440 | 16 | 0 | 2 | 0 |
| 11 | 2,481,063 | 11 | 0 | 1 | 0 |
| 12 | 360,500 | 24 | 2 | 5 | 0 |
| **Total** | **547,817,287** | **715** | **106** | **23** | **7** |

## 3. Closing the unbounded remainder

Each saved leaf records the first-black positions in chronological
order. [tiny_check.py](tiny_check.py) replays the 1200 reads and all
retained tests with literal byte comparisons. Every leaf has used all
its budget or has exactly one cell left. First continue with no more
first blacks. In 106 cases, all without a spare, all bounds fail by
read 1472. The other 609 reach a permanent tail verified as in Section 1.
The checker computes all prices and excludes every proposed improvement.

For a leaf with a spare, an unused black site can affect the reading
only on a first visit at some time \(t\ge H\) along this base trajectory.
In every such leaf \(E+230\le H\). Test one representative of each
phase in \(H\le u<H+104\). If its read is black, or its site already
occurs in the preceding 104 positions, no first impact is possible at
any \(t=u+104j\). Indeed all original black sites have already been
visited, and both the bit and the preceding periodic geometry repeat.
The remaining 22 representatives per leaf are each verified to be
genuine first visits. Only these can require separate treatment.

Add a single black at the representative site. Before time \(u\) the
readings agree with the base trajectory. Of the \(23\cdot22=506\)
changed paths, 499 exceed every cap within 300 further reads. The
remaining seven have a certified permanent tail with the same drift
as the base, beginning at some \(a\ge u\). The checker again tests
all actual target pairs on these seven.

To justify arbitrary delays, form the base-board discrepancy at \(u\)
as in Section 1. For each of the 506 changed paths require that discrepancy
to miss all **positive** translates of the changed footprint from \(u\)
to the exclusion boundary, or through \(a+104\) in a reentry case.
The latter check also covers the whole future since the new drift
equals the old one. At a possible first impact \(t=u+104j\) the
pre-impact board differs from the translated one at \(u\) only on
the union of \(\Delta_u+hd\) with \(0\le h<j\). Toggling the one extra
site in both boards leaves this difference unchanged. The miss test
therefore copies the entire required changed path.

All starts before \(E\) are already settled. Between \(E\) and the
impact the inserted periods contribute only good internal windows.
The last \(r-1\) bits before the impact are identical for every delay,
so the crossing windows have identical prices as well. The same
argument applies to the observed prefixes in the excess test.
An additional black site never visited gives the base reading itself.
This closes every branch without imposing a deadline on the final
first hit.

The archive has `G m nodes leaves r1 b1 ...` for retained tests,
`L m index used x1 y1 ... e p` for the base leaves, and
`D m index u x y e p` for representative impacts. Negative \(e\)
means the first exclusion boundary was \(-e\), with placeholder
\(p=-1\). Nonnegative \(e\) gives the verified earliest entry and phase.
