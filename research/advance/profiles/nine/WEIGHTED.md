# A uniform geometric bound for a growing defect budget

We use only the graph, patches and anchors of [NINE §§1 and 3](NINE.md)
in the geometric argument. A stronger form of the finite relation check
allows constants **independent of the defect count**. Each transition
pays for only a bounded total of repeated spatial locations, even if the
gaps between transitions are arbitrarily large.

Let $w$ be any physically readable word of $n$ letters. Let $b$ be
the number of its internal nonstandard nine-windows, and $K$ the sum
of $\#A+2\#D$ over its regular $H$ runs. All constants in this file
are absolute. The letter $B$ denotes the 18-bit straight token.

**Geometric theorem.** The regular anchor paths can be joined into
a polygon with only $O(1+b)$ excess visits to vertices, on a fixed
rational mesh resolving all segment intersections. In particular
\[
                      \boxed{K=O(\sqrt n+1+b).}                       \tag{1}
\]
For two-sided sequences with in total at most $b$ bad nine-starts,
$K=O(1+b)$. The excess-visit estimate is distinct from a pair count.
A point visited $m$ times contributes $m-1$, with no quadratic charge
for all pairs there.

**Counting theorem.** Write $f_b(n)$ for the cardinality of the
length-$n$ part of $\mathcal F_b$, the physical words with at most
$b$ internal bad nine-windows. Let
\[
  \lambda^{-18}+\lambda^{-28}=1,\qquad
  F_n=n^{1/3}(\log n)^{4/3},\qquad
  J_b(n)=b\log(\mathrm e n/b),\qquad J_0(n)=0 .
\]
The symbol $\mathrm e$ here denotes the base of natural logarithms.
Uniformly for integers $0\le b\le n$,
\[
          \boxed{\log f_b(n)= n\log\lambda+\Theta(F_n+J_b(n)).}        \tag{2}
\]
This holds for all sufficiently large $n$ independent of $b$.
For some absolute $c_0>0$ the same conclusion holds throughout
$1\le b\le c_0 n$ for finite-seed pre-entry words with **exact**
$N_9=b$, $E=n$. It holds even under the restriction of no finite
standard length at least 149, or for just the largest single complete
profile fiber. Entire readings can replace pre-entry words.
In particular any sublinear budget has the same entropy as budget zero,
while a linear-size budget increases the logarithmic count by order $n$.

## 1. A stronger switch test

The decomposition in [NINE §1](NINE.md) gives $O(1+b)$ regular runs
and $O(1+b)$ exceptional letters. Indeed at most $141b$ complete
149-windows are lost, each intervening graph path visits each component
at most once, and every discarded end has bounded length. This also
works on a finite word with its last 148 letters discarded. Use the
full runs at first. Number them $1,\dots,m$ in time order.

For every gap $i$ between runs $i,i+1$ form a multiset $\mathcal M_i$.
Include the **true** initial and final sites of both runs and all
sites read at exceptional times in the gap. A repeated occurrence is
allowed, including a copy of a shared endpoint for each adjacent gap.
We have
\[
                        \sum_i|\mathcal M_i|=O(1+b).
\]
For $u<v$ use the gaps $u,\ldots,v-1$. In particular these gaps cover
both outer endpoints of runs $u,v$. For any spatial point $P$ set
\[
        A_{u,v}(P)=\sum_{i=u}^{v-1}\ \sum_{z\in\mathcal M_i}
                             2^{-\|P-z\|_\infty/640}.                \tag{3}
\]
At a fixed point these quantities are exactly additive on adjacent
time intervals. Moving $P$ by at most 128 in maximum norm decreases
them by at most a factor $2^{1/5}$.

Keep the within-run test and the proposed surviving relation $R$ from
[NINE §§3.2–3.3](NINE.md), with 24781 near placements in $R$, and all
far placements allowed. The same-run table is the previously checked
one. Form a new decreasing sequence $G_j$ starting with $G_0$ universal.
In each pass keep $R$. For any other remaining near relation, require
two five-block patches with the stated centers such that every color
discrepancy has a candidate odd switch $m'$ in the following table.
As before, the candidate must have the correct first color at the
site. A column tests every one of the five constituent blocks.

| Kind of switch | Earlier patch to $m'$ | $m'$ to later patch |
|---|---|---|
| Same run as earlier | same-run | $G_{j-1}$ |
| Same run as later | $G_{j-1}$ | same-run |
| Intermediate, first option | $R$ | $G_{j-1}$ |
| Intermediate, second option | $G_{j-1}$ | $R$ |

The intermediate options require $R$ on **only one side** at a time.
For $j=1,\dots,5$ the exact numbers of near survivors and closed
segment intersections are

| $j$ | Near survivors | Intersections |
|---:|---:|---:|
| 0 | 38088 | 796 |
| 1 | 29419 | 31 |
| 2 | 25550 | 3 |
| 3 | 24813 | 0 |
| 4 | 24784 | 0 |
| 5 | 24781 | 0 |

In particular $G_5=R$. These are just finite combinatorial statements
at this stage. The computation is in [weighted.py](weighted.py),
which reuses the rectangle elimination from [audit.py](audit.py).
The independent same-run test needs no change.

## 2. A local lower bound on transition weight

Consider an actual pair of regular blocks in runs $u<v$, and let $P$
be the true starting site of the earlier block. We claim
\[
             \text{relation outside }G_j
                    \quad\Longrightarrow\quad
                       A_{u,v}(P)\ge2^{-j/5},\qquad 1\le j\le5.       \tag{4}
\]
In particular a relation outside $R$ costs at least $1/2$ in (3).

Induct first on $v-u$ and then on $j$. The case of a relation outside
$G_0$ never arises. If a mark in the stated gaps lies within 128 of
$P$, the bound already holds. Otherwise the two actual patches exist
and have physical intervening histories as in [NINE §3.3](NINE.md).
Here all distances are from the **first** center. The other center
is within 11, a two-block shift is at most 16, and each read is within
8 of its own block origin. A switch affecting such a read has its
origin at most another 8 away. Thus every relation used in a test has
first origin within 128 of $P$, with room to check the same-run
interior conditions as well. No exceptional read can occur at a
conflicting site. The internal margin tests also fit, since a missing
end within four blocks of a tested center would itself be near the
first center. These estimates use the literal displacement and
footprint ranges.

A relation already outside $G_{j-1}$ satisfies (4) by induction.
Otherwise it was rejected in pass $j$. For the actual patches there
is a conflicting site with no permitted witness. In the gap between
these patches, take the first block with an odd number of visits to
that site. It must exist and starts its reads there with the earlier
post-color, since all preceding blocks in the gap have even visit
counts there.

* If any tested cross-run pair for this switch is outside $G_{j-1}$,
  use (4) for that pair. Its time interval is contained in $[u,v]$.
  Use the shorter gap induction or, for equality of gaps, the
  preceding pass. At most a factor $2^{1/5}$ is lost in moving its
  first point to $P$. This proves (4).
* Otherwise all cross-run tests in $G_{j-1}$ pass. A switch in the
  first or last run would then pass the corresponding row, since the
  same-run tests are valid. The actual switch must be in a strictly
  intermediate run $h$. Since neither intermediate option passed,
  some pair on each side is outside $R=G_5$. Their gaps are strictly
  shorter and are precisely $[u,h)$ and $[h,v)$ in the gap indexing.
  By induction each supplies weight at least $1/2$ at its own first
  origin. Addition and the same displacement bound give weight at
  least $2^{-1/5}\ge2^{-j/5}$ at $P$.

This proves (4). The argument uses the additive weights of two
different time intervals. It never treats the two witnesses as
occupying independent regions of the plane.

## 3. Summing over space and erasing loops

Inside $H$ discard two tokens at each end to make each retained path
simple by [NINE §3.2](NINE.md). Keep the regular $T,W$ periods as
straight paths. Join these paths by using true unit steps for all
exceptional or discarded bits and the segment from each true endpoint
to or from its own anchor. The added edges have bounded lengths and
number $O(1+b)$.

All endpoints are in the half lattice and there are only finitely many
edge vectors. There is therefore an absolute integer $D$ so that the
mesh $\mathcal Z=D^{-1}\mathbb Z^2$ contains every endpoint and every
intersection of two nonparallel edges. One may take twice a common
multiple of the nonzero absolute determinants of doubled edge vectors.
Subdivide at all mesh points of each segment. Collinear overlaps are
then resolved as coincident elementary edges, and every original edge
has only a bounded number of subdivisions.

For a mesh point $z$ list the regular runs whose retained paths contain
it, once per run. Each such path is simple. For two consecutive runs
$u,v$ in this list, choose blocks in those runs whose closed segments
contain $z$. This relation is outside $R$. Its earlier true origin is
within 4 of $z$ by the anchor ranges. Thus
\[
                         A_{u,v}(z)\ge 2^{-4/640}/2.
\]
The gap sets for consecutive elements of the list are disjoint.
Consequently the number of appearances beyond the first is bounded
by a constant times $A_{1,m}(z)$, read as zero if there are fewer
than two runs. Summing over the mesh gives
\[
 \sum_{z\in\mathcal Z} A_{1,m}(z)
   =\sum_i\sum_{a\in\mathcal M_i}\sum_{z\in\mathcal Z}
                                2^{-\|z-a\|_\infty/640}
   =O(1+b).
\]
The inner sum is finite and uniform by the linear shell count on this
fixed mesh. The added edges contribute only $O(1+b)$ mesh vertices
in all. This proves the excess-visit assertion.

To relate this to turns, repeatedly delete a shortest nonempty subpath
of the subdivided polygon with identical endpoints, identifying the
two endpoint occurrences. Each deletion reduces excess visits by at
least one. The erased loop is a simple polygon or a two-edge reversal.
Indeed there is no repeated vertex in its interior, no intersection
except at mesh vertices, and any immediate backtrack traverses the
same elementary edge twice. Thus the signed turning of each erased
loop is bounded by $2\pi$ by the polygon exterior-angle formula,
also allowing either choice of sign at a reversal. Only a bounded
number of angles differ when replacing one loop by its base point.
The final path has all vertices distinct and is simple, possibly
a point. Its signed turning differs from the original one by $O(1+b)$.

Before these deletions the lifted tangent calculation of
[NINE §4](NINE.md) gives signed turning $\pi K/2+O(1+b)$.
A remaining simple arc of length $O(n+1)$ on a fixed mesh has
signed turning $O(\sqrt{n+1})$ by the secant and radial-shell
argument there. This proves (1).

For a two-sided word the number of regular runs and exceptional
positions is again $O(1+b)$. The two ends are proper, since their
eventual regular paths are simple with discrete vertices. The weight
and excess-visit bounds apply without changes, omitting nonexistent
endpoints. To bound the turns of any given portion, take the arc out
to its first encounters in both directions with a large common circle
as in [DYNAMICS §1.1](DYNAMICS.md). Choose it outside all repeated
mesh vertices, added edges and overlapping elementary edges, and
avoid mesh vertices at the cuts. The simple arc after loop erasure
has those same endpoints and lies inside the disk. Each endpoint
bearing changes by at most $\pi$. Its signed turning is therefore
bounded by $2\pi$. Since the turn count on the chosen portion is at
most that on the enlarged portion up to bounded cut errors, this
proves the two-sided estimate.

## 4. Uniform counting upper bound

First consider words with $K\le C(1+b)$ for a large fixed $C$.
Specify the run cuts and phases, individual exceptional letters and
turn locations, leaving only $B,C$ arms free. The number of pieces
is $O(1+b)$. At most
\[
                 \exp\big(O((1+b)\log(\mathrm e(n+1)/(1+b)))\big)
\]
records suffice. Indeed a choice of $j$ pieces of positive bit lengths
with fixed-alphabet types has at most $\binom{n-1}{j-1}C_1^j$ possibilities.
Use the binomial bound for $j\le C_2(1+b)$, or the full exponential
bound when $1+b$ is comparable to $n$. The straight pieces of fixed
bit lengths give at most $\lambda^n$ choices by [DYNAMICS §2](DYNAMICS.md).
This gives the upper estimate in (2) for these words.

Now take $K>C(1+b)$. Use the simple arc obtained in §3. Its signed
turning is at least $c K$ for large enough $C$, so its two endpoint
bearings give (5) of [GROWTH](GROWTH.md) with an absolute constant.
For clarity we detail how to choose the contributing edges.

* Each loop deletion cuts the ordered surviving list at at most two
  original edges. At the end there are only $O(1+b)$ contiguous
  stretches of the original path, allowing partial edges at their ends.
  Use an angle bound of $\pi$ for each such end and for the added
  connecting edges. Collapse all retained $T,W$ portions to straight
  segments, again $O(1+b)$ in total.
* Among the remaining whole $H$ edges of types $A,D$, the sum of
  bearing bounds is $O(\sqrt K)$, since their starting anchors form
  a set of distinct mesh points of cardinality at most $K$.
  There is no need to account for edges erased inside loops, whose
  **net** turning has already been bounded.
* Hence a bearing sum of order $K$ is required from the whole $B,C$
  edges in the simple arc. They form $O(K+1+b)$ straight arms with
  pairwise distinct vertices across arms, apart from shared adjacent
  endpoints. Where two arms would meet at a new cut, omit one incident
  straight edge. This costs $O(1+b)$ further terms. Original distinct
  straight arms inside an uncut $H$ path are separated by $A,D$ edges.

Apply the dyadic square argument and the eight families of clocks in
[GROWTH §1](GROWTH.md) to these arms. For the clock calculations take
the common lattice origin $(1/2,1/2)$, since all $H$ anchors lie in
this coset even if the bearing center is a different kind of mesh point.
This translation preserves clock spans and the transverse interval has
size $O(r)$. The simultaneous-walk estimate of [GROWTH §2](GROWTH.md)
therefore gives the same absolute probability cost $\exp(-cK^4/n)$.
The records of [GROWTH §3](GROWTH.md) now include the additional
$O(1+b)$ cut indices and any partial edge endpoints. There are still
only $(n+1)^{O(K)}$ records, since $K>C(1+b)$. As in that proof this
bound counts records without conditioning the Bernoulli arrays on
the chosen data. Thus the count at this $K$ is at most
\[
                   \lambda^n\exp(C_3 K\log(n+1)-cK^4/n).
\]
Optimizing and summing proves the remaining upper estimate in (2).
Every pre-entry word of budget $b$ is in $\mathcal F_b$, with at most
104 possible permanent phases. The other upper bounds follow.

## 5. Independent unit-cost choices

There is an extra straight token
\[
                         X=\texttt{111100001001000010}.
\]
The three tokens $B,C,X$ form a freely concatenable prefix code.
They preserve the heading. Their north-facing displacements are
$(1,3),(0,4),(-1,3)$ and respective read heights are
$[0,2],[-1,3],[-1,2]$. Thus copies at distance at least two
cannot touch. The 27 triples are all physical, and in each such
word the nonstandard nine-starts are exactly the offsets 9 from
the beginnings of the copies of $X$. Every internal nine-window is
covered by a single token or a pair. The same rule therefore holds
in every concatenation. All markers are at token ends by the nine
pair checks, so there is no standard length-149 window.

Use the family in [GROWTH §5](GROWTH.md) for budget zero in the finite
case, and the version with $N_9=1,d=0$ for the exact pre-entry case.
In either version insert an extra independent straight array $U_0$
of $m=\lfloor n/200\rfloor$ tokens just before the final filling word
$V$. The insertion reduces the remaining target bit length by at most
$28m$, leaving a positive linear remainder. All its lengths are even,
so the parity deletion stays fixed. Use the same independent
probabilities $p=\lambda^{-18},q=\lambda^{-28}$ and require at least
$pm/2$ copies of $B$. This has probability at least $1/2$ for all
large $n$ by Chebyshev. The filling recurrence for $V$ remains uniform.
Consequently before any replacements there are still at least
$\lambda^n\exp(cF_n)$ different words.

Let $h=\lfloor pn/1000\rfloor$. In each word choose $a$ of the first
$h$ copies of $B$ in $U_0$ and replace them by $X$. This does not
change the bit length. Each replacement adds exactly one bad
nine-start. The array is above the spiral after the exit and the height
of all subsequent straight pieces is unchanged. The new horizontal
drift does not affect their local contacts or their clearance from the
spiral. The terminal joint is unchanged up to translation. All
pre-entry examples still have $d=0$, and are realizable with finite
black seeds. There is no counting ambiguity, since $A,B,C,X$ are
prefix-free together and the fixed-duration $U_0$ can be identified
after parsing the bends and the exit. Replacing its $X$ letters back
by $B$ recovers the original word and the chosen subset.

For the finite bound take $a=\min(b,\lfloor h/2\rfloor)$. The factor
$\binom ha$ supplies $\exp(\Omega(J_b(n)))$ by
$\binom ha\ge(h/a)^a$ when $a\ge1$. In particular for $b>h/2$ it
supplies $\exp(\Omega(n))$, enough for the entire stated range.
For the exact pre-entry bound take $a=b-1$ and restrict to
$1\le b\le c_0 n$ with $c_0$ small, for example $p/4000$.
The same estimate works for $b\ge2$, while $J_1(n)=O(\log n)$ is
absorbed by $F_n$. On the constructed $d=0$ stratum the profile is
a histogram of lengths below 149, giving at most $(n+1)^{149}$
possibilities irrespective of $b$. Polynomial division does not
affect the stated logarithmic order. This completes the proof.

## Verification

Run either

~~~sh
python -B weighted.py
~~~

or, using the original [NINE](NINE.md) executable,

~~~sh
./crossing --tables | python -B weighted.py --verify
~~~

The first command regenerates the original tables in Python. The second
validates the supplied table bits as an untrusted certificate. Both
then compute the five stronger passes of §1 and test the extra token.
The concatenation of the **six** tables $U,G_1,\ldots,G_5$ in the
encoding of [NINE §3.3](NINE.md) has 207368 bits and SHA-256
`137ff2859f700bb612d35bea893a6acc48cad2c9fb8ae10c103a2fb9374753d3`.
The original four-pass cross-run proof is still available independently.

