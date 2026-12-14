# The exact order at window nine

Fix an integer $B\ge1$. Let $P_{9,B}(e)$ count distinct complete profiles
$(N_r)_{r\ge1}$ at first entry $E=e$, subject to $N_9\le B$ and a finite initial black set.
Then
\[
 \boxed{ P_{9,B}(e)=\Theta_B\!\left(e^{B+11/2}\right). }
\]
Both bounds hold for every sufficiently large integer $e$.
In particular this row is **not eventually quasipolynomial**.
The upper bound works for any coloring with the specified standard tail.

Section 7 refines the theorem to a two-sided estimate at each prescribed
shortest long interval and determines all real moments of that length.
It also gives the exact growth order on every stratum with fewer long
intervals, even at prescribed exact budget.
The companion [DYNAMICS](DYNAMICS.md) studies the two-sided language,
its two-turn obstruction, entropy, invariant measures and grammar.
[GRAMMAR](GRAMMAR.md) gives a direct obstruction to context-free
recognition even for factors of two-sided trajectories.
[GROWTH](GROWTH.md) determines the first correction to the entropy
of finite readings, compares the typical turn scales of readings
and profiles, and gives twelve sparse inversion identities.
[STREAM](STREAM.md) proves a memory lower bound even within one
prescribed profile.
[WEIGHTED](WEIGHTED.md) transfers the geometric estimate to growing
budgets, leading to the uniform profile asymptotics in
[UNIFORM](UNIFORM.md). [MASS](MASS.md) counts readings by their
minimal black population and visited area. [BOX](BOX.md) proves
that one profile can realize order $e^6$ different combinations of
six seed and path statistics even with exact $N_9=1$.
[FIBERS](FIBERS.md) gives the sharp tradeoff between the number
of those combinations and the number of minimal seeds required per
combination.

The exponent comes from two scales. There are three independent straight-run
counts and six independent counts involving turns. The latter have size
$O_B(\sqrt e)$. In a profile with all $B$ long standard intervals available,
many turns also force the first interval to be relatively short. The examples
use two successive expanding spirals and a single bad nine-start to pass
to the final axial run.

## Reproduction

In this directory, with Python 3.10+ and a C++17 compiler, run

~~~sh
python -B check.py
python -B reverse.py --compare
c++ -O3 -std=c++17 crossing.cpp -o crossing
./crossing
python -B spiral.py
c++ -O3 -std=c++17 example.cpp -o example
python -B spiral.py --program | ./example
python -B spiral.py --short | ./example --short
~~~

The first four commands give the finite proof checks. The remaining
commands give two optional instances and independent literal replays.
[check.py](check.py) uses [spiral.py](spiral.py) and the standard-library
routines in [locality.py](../../local/locality.py) and
[bounded.py](../../local/bounded.py). It also checks the literal dictionary
in [crossing.cpp](crossing.cpp). The two C++ programs require no libraries
beyond the language standard. All checks use integers or exact rational numbers.
The [recorded run](checks.txt) is for comparison only.

[reverse.py](reverse.py) fixes a terminal pose and reconstructs the graph
by traversing words backwards. It computes the cyclic classes by mutual
reachability and certifies a maximum of 360 acyclic vertices per directed
walk by topological sorting after contraction. Its optional
`--compare` additionally checks the two edge lists for exact equality.

For a second implementation of §3 use [audit.py](audit.py).
These three alternatives respectively regenerate the proof in pure Python,
independently reproduce and compare every table bit, or verify a proposed
certificate without searching for the tables.

~~~sh
python -B audit.py
./crossing --tables | python -B audit.py --compare
./crossing --tables | python -B audit.py --verify
~~~

For the companion notes also run

~~~sh
python -B dynamics.py
python -B grammar.py
python -B growth.py
python -B stream.py
python -B weighted.py
python -B mass.py
python -B box.py
python -B fibers.py
~~~

The weighted pass can reuse the validated original tables for speed.

~~~sh
./crossing --tables | python -B weighted.py --verify
~~~

## 1. Reduction to words

White is 0, turning right. Black is 1, turning left. Flip and advance.
A finite word is physically readable exactly when successive reads at
each visited site alternate. Assign the first read at each site to obtain
a realizing initial coloring. In an infinite construction we also check
that only finitely many first reads are black.

Use the following literals, with the same $W$ as the paper.

~~~
W = 10110000110110000110000110100001011110000100100001111010000100001111010000101100111100110000110010110110
T = 000011011000011000011011
M = 01000010
A = 000111101000010
B = 010000111101000010
C = 1111000010010000111101000010
D = 1100111100110000110010110110101100001101000010
~~~

In token words $B$ is the 18-letter token. A numerical $B$ denotes the budget.
A standard factor is a factor of the periodic word $W^\infty$.
For the reading $w$ and $i<e$, let $L_i$ be the longest initial standard
match of $w[i:]$. All $L_i$ are finite, and
$N_r=\#\{i<e:L_i<r\}$. Thus the profile is exactly the histogram of the $L_i$.

Take the graph of the physical 9-legal words of length 150, with 149-letter
prefix and suffix as vertices. Here 9-legal means that every internal
length-nine factor is standard. The enumeration in §8 gives 157114
vertices and 164283 edges. The only cyclic components are the simple
cycles of $T,W$ and a component $H$ of 34712 vertices. No vertex of $H$
can reach the $W$ cycle.

The positions whose 149-letter windows are standard consist of $d$ finite
runs and a last infinite run starting at $e$. In fact the 149-letter phases
are distinct and each has only its cyclic successor within the cycle.
A run of $s$ starts records one finite standard length $\ell=s+148$.
Its $L_i$ values, in order, are $\ell,\ell-1,\ldots,149$. Consequently
the multiset of finite lengths is recoverable by differencing the
histogram above 148.

Take the last start $i$ of one finite run and the first start $j$ of
the next run. Without a bad nine-start in $[i,j+140]$, the graph path
between the two $W$ vertices could never leave that cycle. Hence there is
a bad nine-start strictly between $i+140$ and $j$, by standardness of both
end windows. These gaps are disjoint, so $d\le B$. If $d=B$, there is
no bad nine-start before or inside the first standard 149-window.

Delete from the vertex sequence the indices whose 149-word contains a
bad nine-start. At most $141B$ indices are deleted. Consecutive remaining
indices give graph paths. Each path visits a component in one interval.
The acyclic vertices account for boundedly many letters, with the
bound allowed to depend on $B$. The first letters of consecutive
vertices in the $W,T$ components give powers of their cycles up to bounded
ends. Use complete copies with the fixed phases above. For $H$ the
first marker $M$ begins within 45 letters. At every vertex beginning
with $M$, the next three complete tokens following $M$ exist and form
one of

~~~
AAB ABA ABB ABC BAA BAB BBA BBB BBC BBD BCA BCB BCC BCD BDB
CAA CAB CBA CBB CBC CBD CCA CCB CCC CCD CDB CDC DBB DBC DCB DCC
~~~

The token words are prefix-free and each ends in $M$. Iteration gives
a token run up to bounded ends. We obtain $O_B(1)$ regular runs of the
three kinds $H,T,W$ plus $O_B(1)$ exceptional letters. The final infinite
$W$ run may be aligned at a bounded phase shift. Every internal
$H$ subword $p$ consisting of whole consecutive tokens has a physical
reading $Mp$.

If $d=B$, the portion through the first finite $W$ run contains no $H$
run. Indeed the legal path leading to its first $W$ vertex cannot come
from $H$. The first finite length $\ell$ therefore supplies a straight
$W$ segment of $\ell/104-O_B(1)$ periods before the first possible $H$
segment.

## 2. Nine elementary statistics

Use coordinates at match lengths 9 through 59. For a cyclic word $w$ in
the next table let $h(w)$ be its match histogram per lap. Expand token
words into bits before scoring. For an $H$ run the relevant token counts
are occurrences of
\[
 (B,\ C,\ CB,\ DB,\ DCB,\ DCC,\ AA,\ CA,\ BA).                 \tag{1}
\]
They determine its match histogram up to a bounded end correction.
Moreover, the corresponding nine weight vectors and $h(T)$ have an
integral inverse on ten selected coordinates.

Here is a short exact check. The nine basis words, in order, are
\[
 B,\ C,\ BC,\quad C^4F B^4\quad(F=D,CDC,CCDCC,CAABB),\quad
 C^4G C^4\quad(G=BBBCAB,BBCBAB).
\]
Let $K$ consist of their cyclic counts (1) as rows, and $V$ of their
cyclic histogram rows. Then $\det K=1$. The matrix of $V$ with $h(T)$
adjoined, restricted to columns
\[
 9,11,12,13,20,21,26,27,28,39,
\]
has determinant $-1$. Put $Q=K^{-1}V$.

Use a directed graph with four-token vertices and five-token edges
allowed by the 31 triples of §1. There are 89 vertices and 253 edges.
For an edge $p$, let $g(p)$ count match lengths for starts in its first
token. The other four tokens have total length at least 60, and checking
every edge puts all these matches between 9 and 59. Let $a(p)$ be the
row of indicators for prefixes in (1). On the edge $v\to u$ the
identity
\[
              g(p)-a(p)Q=z(u)-z(v)                                  \tag{2}
\]
holds for an integer vertex potential with $z(BBBB)=0$. One propagates
this equation from $BBBB$ and checks all edges. Its largest absolute
entry is 2. Telescoping proves the assertion. The last four tokens and
a bounded number of crossing-boundary starts contribute only bounded data,
when retaining the long standard lengths separately. In particular for
two runs with the same first and last four tokens and the same exterior
contexts, differences of their (1) counts give the exact histogram
differences by (2).

## 3. A geometric certificate

This section proves that the total number of intersecting nonadjacent
edge pairs of the regular paths is $O_B(1)$, even if the different runs
can affect the same cells. All intersections include touching.

### 3.1 Anchors and position tests

Use east and north coordinates. Heading $h=0$ is north and an increase
by 1 is a clockwise quarter turn. A pose acts on points by rotation
followed by translation. For each token or period take an anchor
by applying its initial pose to a fixed local point. Join it to the
anchor of the final pose, using the same local point.

| Run | Local anchor | Local displacements of anchors |
|---|---|---|
| $H$ | $(1/2,-5/2)$ | $A:(0,2)$, $B:(1,3)$, $C:(0,4)$, $D:(-4,0)$ |
| $T$ | $(-1/2,-1/2)$ | $(0,-2)$ |
| $W$ | $(-2,0)$ | $(-2,2)$ |

The changes in heading for $A,B,C,D$ are $-1,0,0,2$ modulo four.
Two blocks in chronological order are described by their types
$a,b\in\{A,B,C,D,T,W\}$ and the relative initial pose $g=(x,y,h)$
of the second in the first frame. Necessarily $x+y+h$ is even, since
each bit changes both parities. We work in $\max(|x|,|y|)\le11$ with
all more distant relative placements allowed. The endpoint coordinates
of each edge in its own frame have absolute value at most 4. Thus no
intersection is omitted. There are 38088 near relations and 796 intersecting
relations. All segment tests use doubled integer coordinates.

A patch is a five-block word expressed in the initial frame of its middle
block. For $T,W$ it consists of five copies. For $H$ we allow all words
$p$ from the 31 triples with the **two additional** triples $DBA,DCA$,
subject to physicality of $Mp$. This harmless enlargement gives 270
patches. The color records of a patch itself exclude the preceding marker.
Write $I_p,O_p$ for the first and final colors at each site in the patch.

Suppose the earlier patch $p$ and later patch $t$ are disjoint in time.
For every common site $z$ with $O_p(z)\ne I_t(z)$, an intervening block
must switch that bit. In a gap filled by whole blocks choose the first
block making an odd number of visits to $z$. Its initial bit at $z$ is
$O_p(z)$ and its final bit is $I_t(z)$. To list candidates take each
one-block site with that switch, apply each of four rotations, translate
it onto $z$, and impose pose parity. Different discrepancies are allowed
different witnesses, with no simultaneous compatibility assumed. This
test is necessary. All exclusions below use it only in this direction.

### 3.2 One run

Inside $H$ discard the first and last two blocks for the internal
intersection test. Compute a table $U$ for placements of two remaining
blocks at index difference at least 2. In auxiliary tests write $U_1$
for $U$ enlarged by any immediate adjacency at the pose following the
first block. Initialize $U$ with the placements of first and last blocks
in all physical marked words of 3 through 6 tokens from the enlarged
dictionary, respectively 33, 96, 270 and 686 words.

Add a relation if some two patches realizing its centers pass both tests.

1. Each of the last three blocks of $p$ paired with each of the first
   three blocks of $t$, except the two centers together, satisfies $U_1$.
2. Every color discrepancy has an intervening $H$ switch $m$ as in §3.1.
   The three pairs from the last three blocks of $p$ to $m$, and the
   three from $m$ to the first three blocks of $t$, satisfy $U_1$.

Use synchronous passes until closed. Induction on the temporal difference
justifies this table. For differences at least 6, the patches are disjoint,
all tested differences are smaller, and the tested blocks are still
internal. The numbers excluded among the 16928 near $H,H$ placements are
\[
16459,\ 14700,\ 12351,\ 9456,\ 6931,\ 5108,\ 4237,\ 4061,\ 4044,\ 4040 .
\]
No intersecting relation is in $U$. The immediate-adjacency allowance
belongs only to the auxiliary tests. Two consecutive edges cannot
reverse, by the triple table after the end trimming. Each retained
$H$ path is thus simple. The $T,W$ paths are straight. Use $U_1$ as the
same-run test for $H$, and for each straight periodic run use its positive
integer displacement multiples with heading unchanged.

### 3.3 Distinct runs

Let $\Omega$ be all near placements of any two blocks. A set of near
placements always allows all farther placements. We give a finite test
on a proposed set $R$ of placements possible away from transitions
in any two **distinct** runs.

Start with $F_0=\Omega$. In pass $j=1,\ldots,4$, keep all of $R$.
For a remaining relation in $F_{j-1}\setminus R$, keep it only if some
two center patches $p,t$ allow a switch for every discrepancy. The
candidate $m$ must pass one row of the table below, testing **all five**
blocks on each side. In the first two rows $m$ must belong to the
indicated run type.

| Run containing $m$ | Each $p$ block to $m$ | $m$ to each $t$ block |
|---|---|---|
| same as $p$ | same-run | $F_{j-1}$ |
| same as $t$ | $F_{j-1}$ | same-run |
| strictly intermediate | $R$ | $R$ |

The result after four passes is $F_4$. We need only $F_4\subseteq R$
and that $R$ has no intersection. To choose $R$ run four preliminary
passes with no forced survivors and with the last row omitted. Use the
survivors as $R$. The two computations give the following exact sizes.

| Pass | Preliminary survivors | Full survivors | Intersections in either |
|---|---:|---:|---:|
| 0 | 38088 | 38088 | 796 |
| 1 | 28529 | 28529 | 30 |
| 2 | 25373 | 25373 | 3 |
| 3 | 24810 | 24810 | 0 |
| 4 | 24781 | 24781 | 0 |

The code also checks inclusion for every relation. It precomputes lists
of switches satisfying one side of each row, then tests the other side.

The independent checker works with exclusions. For fixed center
types and relative pose, pack the Cartesian product of their patch
sets into a rectangle of bits. Each common cell with opposite required
colors defines a subrectangle of conflicting pairs. One candidate
switch in one row of the rule table contributes a product of two
context sets. Remove those products from the conflict rectangle.
Every remaining conflict excludes its patch pair. A proposed exclusion
of the center relation is certified only when all patch pairs have been
excluded, including the shorter-gap checks of §3.2 where appropriate.
Thus the checker can regard the submitted tables as untrusted guesses.
It verifies both the internal induction and each of the four distinct-run
passes with the intermediate-run row enabled.

The five bit tables are $U$ and $F_1,\ldots,F_4$, containing 169280 bits
in total. Within each table the order is lexicographic in
$(a,b,x,y,h)$, with letter order $A,B,C,D,T,W$ and only even
$x+y+h$. The internal table uses only the first four types.
A one means allowed. Pack high bit first, then concatenate the five
byte strings. Their SHA-256 is
`4d9dd12e80cdd377f3cedf7592c4479fd46708c5c6dce190bfafc1f4830bc3c2`.

To justify the test mark all run endpoints and every site read outside
regular runs. There are $O_B(1)$ marked points. Distance means maximum
norm. For runs separated by $d\ge1$ positions in the ordered list of
regular runs (consecutive runs have $d=1$), prove membership in $F_j$
when both origins are farther than
\[
                 128\big(4(d-1)+j\big)
\]
from all marks. Induct first on $d$, then on $j$. Pass zero is automatic.
For a near pair, the origins of the five-block neighborhoods and any
switching block at a shared site are within 64 of the two origins.
Indeed all individual displacements and footprint radii in pose
coordinates are at most 8, with at most two neighbor offsets and the
relative-pose cutoff 11. Thus both neighborhoods exist, the switching
site is unmarked, and all tested blocks have at least two blocks on
either side in their own runs. Any exceptional read in the gap at the
switching site would itself be marked. The first odd switch therefore
exists when required. The same-run tests follow from §3.2. Across the
original two runs use pass $j-1$. Across fewer intervening runs use
the inductive conclusion at pass four, hence membership in $R$.
The radius margin covers each of these uses. This proves the claim.

Every intersection is consequently within a bounded distance of the
marked points, apart from ordinary adjacent joins. Each run has
distinct half-lattice vertices after bounded trimming, so only $O_B(1)$
edges lie in these bounded regions. This proves the geometric assertion.

## 4. Two bounds for the number of turns

Let $k$ be one plus the total of $\#A+2\#D$ over the $H$ runs.
Concatenate the retained paths by straight connectors of bounded length,
and stop the last infinite $W$ ray after $10(e+1)$ further copies.
There are $O_B(1)$ connectors. Their extra intersections number $O_B(1)$
by the same lattice bound. Collapse straight $T,W$ runs to single
segments. Omit zero connectors. For each finite curve take an arbitrarily
small generic perturbation of its vertices so all nonadjacent
intersections are transverse and away from vertices, with no new
intersections between previously disjoint closed edges. The latter is
possible by finiteness. Its length is $O_B(e+1)$.

Write $\kappa$ for total signed turning, with left turns positive and
each angle in $(-\pi,\pi)$. For an $H$ edge the tangent relative to its
incoming heading is $0,-\arctan(1/3),0,\pi/2$ respectively for
$A,B,C,D$. Lift the heading changes as $\pi/2,0,0,\pi$.
With the allowed adjacencies the differences of the resulting tangent
angles lie strictly between $-\pi$ and $\pi$. In particular $AD,DA,DD$
are excluded. Telescoping, including bounded end and connector errors,
gives
\[
               \kappa=\tfrac{\pi}{2}(k-1)+O_B(1).                       \tag{3}
\]
A sufficiently small perturbation preserves this estimate since the
angle changes within each run still telescope.

For clarity, parameterize a generic polygonal arc $P$ by one time unit
per edge, from 0 to $n$. Its turning differs from the sum of the changes
of bearing about its two endpoints by at most $2\pi$ times the number
of crossing pairs. For a direct proof take the argument of
$P(t)-P(s)$ on the boundary of $0\le s\le t-\epsilon$, $t\le n$, with
$0<\epsilon<1$. On the sloping edge its change along increasing $s$
is the total turning, because the short secant interpolates between
consecutive velocities. The other two sides give the two endpoint
bearings. Subdivide at the integer grid. On each cell the map to the
plane is affine and the boundary winds zero times about zero unless
the edges cross. A transverse crossing contributes one signed winding.
Interior sides cancel. The same rectangle argument compares changes
of bearing of a subarc about two points joined by another subarc,
with error bounded by the two endpoint bearings along the joining
subarc plus $2\pi$ per crossing.

The bearing change about the far endpoint is $O_B(1)$. The final ray
is straight and the preceding portion is at distance $\gg e$ from the
far endpoint for large $e$. About the initial endpoint one gets
$O_B(\sqrt e)$ in absolute variation. Each unit radial shell of radius
$j$ contains $O_B(1+j)$ starts of $H$ edges by the half-lattice spacing.
A bounded edge contributes $O(1/(1+j))$. Sum through $\sqrt e$ and
bound the remaining $O_B(e)$ edges by $O(1/\sqrt e)$ each. There are
only boundedly many connectors and collapsed straight segments,
each contributing at most $\pi$. Thus $k=O_B(\sqrt e)$.

Suppose $d=B$ in §1, with first finite length $\ell$. The initial
portion up to the end of that $W$ segment consists of $O_B(1)$ straight
pieces. One of its points $Q$ has distance $D_0\gg\ell$ from the
initial endpoint $P_0$, for large $\ell$, by the length of the segment.
Choose a vertex with that property. The stem from $P_0$ to $Q$ has
bounded bearing variation about every point off it.

In the remaining curve, take the excursions inside the ball of radius
$D_0/2$ centered at $P_0$ which reach radius $D_0/4$. There are
$O_B(1+e/D_0)$ of them by length. The radius may be perturbed slightly
to avoid vertices and crossing points. For each excursion the bearing
about $Q$ has net change bounded by $\pi$. Compare with the bearing
about $P_0$ by the rectangle argument, using the stem. Each of the
two stem bearings at the excursion endpoints is bounded by $\pi$ times
the number of straight stem pieces. There are only $O_B(1)$ crossings
in total. On the rest of the curve outside the smaller ball the
bearing variation is bounded by length divided by radius. This gives
the second estimate
\[
            k=O_B\!\left(\min\{\sqrt e,\ 1+e/\ell\}\right)
            \qquad(d=B).                                             \tag{4}
\]
The proof uses net turning, so excursions into and out of a narrow region
are included.

## 5. Counting the upper bound

Fix the long lengths, the bounded end data, and the counts (1) summed
over $H$. The first three counts are $O(e)$ and the last six are
$O(k)$. These data give the complete histogram up to the total number
of full $T$ laps, by (2) and §1. Its sum is $e$, hence that number is
fixed. If $d<B$, this gives $O_B(e^{d+3+3})=O_B(e^{B+5})$ profiles.

If $d=B$ distinguish the first length and sum (4). The other lengths
give $O_B(e^{B-1})$ possibilities. Since $\ell\le e+148$,
\[
 P_{9,B}(e)
 \ll_B e^{B+5}+
 e^{B-1+3}\sum_{\ell=149}^{e+148}\min\{e^3,(1+e/\ell)^6\}
 \ll_B e^{B+11/2}.
\]
The last sum is $O(e^{7/2})$ by splitting at $\sqrt e$.

## 6. A matching family

Write
\[
 T'=000011000011011000011011,\quad I=00001100001,\quad
 S=11000011011,\quad J=W[:61],\quad P=W[:14].
\]
Here $T'$ is a rotation of $T$. For numerical budget $B$ take the word
\[
 W^{n_1}J\, Z\, C^c B^b C^{16}(BC)^f C^{16}
 S (T')^a I\,\left(\prod_{i=2}^{B} W^{n_i} P\right) W^\infty,           \tag{5}
\]
and delete $s=0$ or 1 leading letters. Before deletion the heading is
east. Rotation and translation restore any prescribed starting pose.
All displayed free exponents are at least 16, and a lower bound on $c$
is given below.

The token string $Z$ uses four types of reversals and two types of
quarter turns in the order
\[
           D,\ CDC,\ CCDCC,\ CAABB,\qquad BBBCAB,\ BBCBAB.               \tag{6}
\]
Each type is used a prescribed nonnegative number of times. Group equal
types in this order. Let $d$ be the total of the first four multiplicities
and $4m$ the total of the last two. Require $d$ positive and even and
$m\ge1$. These six numbers and $n_1$ determine $Z$ completely.
The procedure below is implemented by `core` in [spiral.py](spiral.py).

### 6.1 The inner spiral

Use the anchor at the end of $J$ for origin. The ant initially faces
north here. Set $u=x$, $v=(y-3x)/4$. In these coordinates $B,C$ move
by $(1,0),(0,1)$ facing north, with negatives facing south.
Each reversal in (6) changes heading by two and has the same anchor
displacement $(-4,0)$ in the local Cartesian frame, or $(-4,3)$ in
the north-facing $(u,v)$ frame.

Put $g=256$, $a_j=g(n_1+1+j)$ and $\epsilon_j=(-1)^{j+1}$.
The first reversal starts at $(0,a_1)$ reached by $C^{a_1}$. For
$j\ge2$ the $j$th starts at $(\epsilon_j a_j,\epsilon_j a_j)$.
After each reversal the displacement just made is
$\epsilon_j(-4,3)$. Go to the next prescribed point by a run of $B$
then a run of $C$. The horizontal length after reversal $j<d$ is
$a_{j+1}+a_j\mathbf1_{j>1}-4$ and the vertical length is
$a_j+a_{j+1}+3$.

For separation, replace the horizontal legs by the ideal legs beginning
at the specified reversal points. They differ in height from the true
horizontal legs by 3. The vertical legs then differ only by a 3-unit
end adjustment. In these axes one has an expanding rectangular spiral.
Nonconsecutive sides are separated in maximum norm by at least $g$.
Indeed each upper or lower side extends the previous vertical range by
at least $g$, and each new vertical side extends the previous horizontal
range by at least $g$. The sole side meeting that extension is the
immediately preceding side. The earlier $W$ periods lie within 32 of
$(-2j,j)$ in these coordinates, $1\le j\le n_1$, and $J$ lies within
32 of the origin. They can meet only the first vertical side.

### 6.2 The outer spiral

Set $X_j=16a_d+gj$, $Y_j=5X_j$. After the last reversal use
$B^{a_d+X_1-4}$, arriving at
\[
             (x,y)=(X_1,\,3X_1-4a_d-12).
\]
This last horizontal leg in $(u,v)$ lies below the previous inner
spiral. Continue north in Cartesian coordinates. Each of the last
two words of (6) has local anchor displacement $(0,16)$ and turns
left by a quarter turn. For layer $j=1,\ldots,m$ put the **ends** of
the four turns at
\[
       (X_j,Y_j),\quad(-X_j,Y_j),\quad(-X_j,-Y_j),\quad
       (X_{j+1},-Y_j).
\]
Fill the remainder of each incoming side with $C$ copies. Its total
length is a multiple of 4, so subtracting 16 and dividing by 4 gives
an integer. Finish at $(X_{m+1},-Y_m)$ facing north. This completes $Z$.
Use $4c\ge 2Y_m+g$ in (5).

Apart from the final long $B$ leg, the inner spiral lies within
$|x|\le a_d+32,\ |y|\le7a_d+32$. The outgoing $B$ leg has
$x\le X_1+32$ and $-7a_d-32\le y\le3X_1+32$. The first northbound
side meets it at the common $B,C$ join. All other outer sides are
separated from this inner part, and the same expanding-extrema
argument separates nonconsecutive sides of the outer spiral. The last
northbound leg is at least $g$ to the right of the preceding parallel
side. All subsequent axial and standard portions remain above the
previous path, apart from contacts near their own joins.

### 6.3 Physicality and the endpoints

Every read in a reversal lies within maximum norm 12 of its starting
anchor, in Cartesian coordinates and hence also in $(u,v)$. Every
read in the two quarter turns lies within 18 of its starting anchor,
with the same bound relative to the ideal side after allowing its
last 16 units. For $B,C$ the bound from the initial anchor is 6.
Thus each path part stays within 32 of its stated ideal side, including
the three-unit adjustments. At a right-angle join only the portions
within 64 along the incident ideal sides can interact. All long
connecting straight runs contain at least 128 tokens. Replaying
$C^{128}F B^{128}$ and $C^{128}G C^{128}$ for the types $F,G$ in
(6), together with the two straight joins, verifies alternating reads
and the nine-test at every corner. The same replay covers straight
interiors. In an arbitrary northbound $B,C$ run all triples pass,
and copies two or more apart cannot share a site by their vertical
ranges $[0,2]$ and $[-1,3]$ and advances 3 and 4.

For additional detail at the joins the following table gives displacements
and vertical ranges, in the frames actually used in (5).

| Word | Heading in, out | Displacement | Read heights |
|---|---|---|---|
| initial $W$ | E,E | $(2,2)$ | $[0,8]$ |
| $J$ | E,N | $(2,7)$ | $[0,6]$ |
| $S$ | N,W | $(0,1)$ | $[-1,1]$ |
| $T'$ | W,W | $(0,2)$ | $[-2,2]$ |
| $I$ | W,N | $(1,0)$ | $[-2,1]$ |
| later $W$ | N,N | $(-2,2)$ | $[-1,4]$ |
| $P$ | N,N | $(-1,3)$ | $[0,2]$ |

In particular the initial $W,J$ contacts with $C$ are local by height.
The extra $B,C$ runs in (5) advance upward. After them $S$ and $I$
give only bounded variations while the long runs continue upward.
All contacts at the remaining seams are covered by the three tests
\[
    W^{16}JC^{16},\qquad C^{16}S(T')^{16}IW^{16},\qquad W^{16}PW^{16}.
\]
Their bad nine-starts, numbered from zero, are respectively none,
444 alone, and 1670 alone. Thus $N_9=B$. The intrinsic $W$ tail has
finitely many black first reads, certified by the one-period comparison
in [locality.py](../../local/locality.py). It moves away from the finite
prefix, so (5) needs only a finite initial black set.

The finite lengths of §1 are precisely
\[
 104n_1+61-s,\qquad
 104n_i+14+7\mathbf1_{i>2}\quad(2\le i\le B).
\]
In the first seam $J$ ends the initial standard match. In the last
seam exactly the last seven letters of $P$ begin the next one. The
letter before $W$ after $I$ disagrees with $W[-1]$. The three tests
also verify all 149-starts there. The interior token scores from §2
and the periodic $T$ scores exclude extra long intervals. Directly,
the 31 triples needed for the $H$ portion follow from (6) with their
indicated $B,C$ neighbors, and the free runs. The entry is
\[
 e=104\sum n_i+14(B-1)-7\mathbf1_{B>1}
    +83-s+|Z|_{\rm bits}+28c+18b+46f+896+24a.                       \tag{7}
\]

### 6.4 Independent counts for all large entries

For fixed $s$ and ordered $n_i$, the histogram differences on 9 through
59 in this family are exactly the differences in the nine counts (1)
of the token region, multiplied by $Q$, plus the difference in $a$
times $h(T)$. The region starts and ends with at least four $C$ tokens,
and all external seam data are fixed. Equation (2) applies, and the
last four tokens have the same scores in the two words. The analogous
statement for the axial part follows by full periods. The determinant
in §2 therefore recovers the nine counts and $a$ up to fixed offsets.

In (1), the three $D$ counts give the multiplicities of $D,CDC,CCDCC$,
and $AA$ gives the multiplicity of $CAABB$. Subtract this multiplicity
from $CA$ to get the number of $BBBCAB$ turns. The $BA$ count gives
the number of $BBCBAB$ turns. This determines all of $Z$. In the final
free straight region, $CB$ then gives $1+f$, and the remaining two
single-token counts recover $b,c$. There are at most $2B!$ choices
for the deletion and the assignment of the observed long lengths.

Choose an integer $q=\lfloor\delta\sqrt e\rfloor$ with a sufficiently
small fixed positive $\delta$. Take $n_1$ and each of the six turn
multiplicities in $[q,2q]$, restricting the multiplicities to multiples
of four. This gives $\gg q^7$ choices with $|Z|_{\rm bits}=O(q^2)$
and $Y_m=O(q)$. Their total prescribed contribution can be kept below
$e/3$. Choose $s$ to make the remaining target in (7) even. Choose
$a,b,f,n_2,\ldots,n_B$ in sufficiently small positive intervals of
linear length, leaving a positive linear remainder for $28c$.
After the others have been fixed, restrict $b$ to one class modulo 14.
This works because $\gcd(18,28)=2$. The resulting $c$ is eventually
large enough to clear the outer spiral. These choices give
$\gg_B e^{B+2}$ possibilities. With the bounded ambiguity just proved
this is $\gg_B e^{B+11/2}$ distinct profiles, completing the proof.

## 7. Refinements

### 7.1 The distribution of the shortest standard interval

Count only profiles having exactly $B$ finite standard lengths in §1,
and write $L$ for the least of those lengths. This is a statistic of
the profile, independent of which reading realizes it. Let $p_B(e,l)$
count such profiles with $L=l$. For some constant $c_B>0$, uniformly
for integers $149\le l\le c_B e$ and sufficiently large $e$,
\[
   \boxed{p_B(e,l)\asymp_B e^{B+2}\min\{\sqrt e,e/l\}^{6}.}             \tag{8}
\]
The upper estimate holds up through $l=e+148$. Indeed fixing one
length leaves $O_B(e^{B-1})$ possible length lists, and the chronologically
first length is at least $l$. Apply (4) and §5.

For the lower estimate take
\[
 n_1=\left\lceil(l-61)/104\right\rceil,\qquad s=104n_1+61-l .
\]
Now $0\le s\le103$ and $n_1\ge1$. Short initial exponents cause no
problem. Their initial joint is a truncation of $W^{16}JC^{16}$,
and all geometric margins in §6 hold already for $n_1=1$.
The first length is $l$. The other exponents $n_i$ will lie in
fixed positive linear intervals, chosen large enough that their
lengths exceed $c_B e$.

To handle both parities of $e$ despite the prescribed deletion, permit
$S'=11$ in place of $S$. This reduces (7) by 9. The joint
$C^{16}S'(T')^{16}I W^{16}$ passes the same tests, including the
unique bad nine-start at 444. Now $S'$ leads to heading south
with displacement $(-1,-1)$, and the next four types $T',I,W,P$
have displacements $(-2,0),(0,1),(-2,-2),(-3,-1)$ respectively.
The axial part stays above the old spiral and travels west.
Require
\[
       2a\ \ge\ 2X_{m+1}+b+f+256.                                    \tag{9}
\]
At the end of the last $C$ run the anchor has horizontal coordinate
$X_{m+1}+b+f$. Hence the standard part after $I$ is to the left of
all earlier nonaxial runs. It moves farther west. All local contacts
with $T'$ are covered by the joint test, using horizontal separation
for the outgoing side. The bad count and finite length formulas
remain unchanged.

Set $u=\min\{\sqrt e,e/l\}$ and $q=\lfloor\delta u\rfloor$.
Use the six multiplicities in $[q,2q]$, restricted to multiples of
four. There are $\gg q^6$ choices. The bit length of $Z$ is
$O(q(l+q))$, and $X_{m+1},Y_m=O(l+q)$. To make the constants explicit
in order of choice, first take positive linear intervals for
$a,b,f,n_2,\ldots,n_B$ so small that their combined contribution
is below $e/4$, with $b+f\le a$ throughout. Take $\delta>0$ small
enough that $|Z|_{\rm bits}<e/4$ by $lu\le e$ and $u^2\le e$.
Finally take $c_B$ sufficiently small compared with these intervals
and $\delta$. Then $q\ge 16$, $q\gg_B u$, (9) holds, and the residual
for $28c$ supplies $4c\ge 2Y_m+256$. Choose $S$ or $S'$ by parity
and restrict $b$ modulo 14 exactly as in §6.4. There are
$\gg_B e^{B+2}$ remaining choices. The two seam cases give only
bounded ambiguity. This proves (8).

The function `prescribe` implements the two congruences. For example

~~~python
from spiral import entry, lengths, pieces, prescribe
args = prescribe(5000000, 149, (), (0, 0, 1, 1, 2, 2), 20000, 16, 16)
print(entry(*args), lengths(args[0], args[6]), len(list(pieces(*args))))
~~~

prints `5000000 [149] 24`. The free parameters in this call are the
later exponents, the six turn counts, $a$, a lower endpoint for a
14-value range of $b$, and $f$. A failure of a geometric margin
rejects that particular parameter choice.

For example, under the uniform distribution on distinct profiles at
entry $e$ with exactly $B$ finite lengths, for every fixed real $s$,
\[
 \mathbb E[L^s]\asymp_{B,s}
 \begin{cases}
 e^{-1/2} & s<-1,\\
 e^{-1/2}\log e & s=-1,\\
 e^{s/2} & -1<s<5,\\
 e^{5/2}\log e & s=5,\\
 e^{s-5/2} & s>5.
 \end{cases}
\]
In fact the denominator is of order $e^{B+11/2}$ by §6.
After division, summing (8) reduces below $\sqrt e$ to
$e^{-1/2}\sum l^s$ and above it to $e^{5/2}\sum l^{s-6}$,
with the lower estimate already sufficient up to $c_B e$.
Profiles with fewer than $B$ finite lengths were excluded here so
that $L$ is unambiguous and the tail estimate applies.

### 7.2 All strata at exact budget

For fixed $B\ge1$, prescribe **exactly** $N_9=B$. With precisely $d$
finite lengths from §1, the number of profiles at entry $e$ is
\[
 \begin{cases}
 \Theta_B(e^{d+6}) & 0\le d<B,\\
 \Theta_B(e^{B+11/2}) & d=B,\\
 0 & d>B.
 \end{cases}
\]
The same statements hold with $N_9\le B$. The upper bounds follow
from §§1,5 and §6 already attains the middle row at exact cost.

For $d<B$ omit $W^{n_1}J$ in (5), keeping the geometric value
$n_1=16$ when computing $Z$. Start facing north and allow deletion
of zero or one letter of the initial $C$ run. After $(T')^a I$ put
\[
             (WP)^K \left(\prod_{i=1}^{d} W^{m_i}P\right) W^\infty,
             \qquad K=B-1-d,
\]
with each $m_i$ large. In this frame $WP$ advances by $(-3,5)$
with unchanged heading and reads heights $[-1,4]$. Nonadjacent
copies are disjoint. The local tests of $(T')^{16}I(WP)^j W^{16}$
for $0\le j\le3$ therefore suffice for all $K$.
Each short copy adds one bad nine-start and no finite length at least
149. Indeed successive such bad starts are 118 apart, leaving no
room for the 141 good starts of a standard 149-word, and the two
ends are covered by the local tests. If $K>0$ the next long run
starts with the usual seven-letter overlap.

The six multiplicities can vary on the square-root scale, while
$a,b,c,f$ and the $d$ exponents $m_i$ have the linear scale.
All fixed intervals and short copies contribute constants to the
length equation. Deletion and the congruence modulo 14 again impose
the exact entry with $c$ the residual variable. The proof of bounded
ambiguity in §6.4 applies unchanged, with the deleted bit contributing
at most a fixed correction. This yields $e^3 e^{d+3}$ choices up to
constant factors.

## 8. Scope of the checks

The graph generation branches only on unassigned sites and tests each
new nine-window. All graph claims in §§1–2 and all local replays in
§6 are deterministic finite checks. The two finite closure tests of
§3 concern relative poses only. Their output does not assume that
locally allowed placements extend to physical paths.

For a separate scale check, [example.cpp](example.cpp) reads the
35-block compressed instance emitted by [spiral.py](spiral.py).
It executes 18939098 literal steps through 17 appended standard periods,
recovering 3238603 black first reads, $N_9=3$, $E=18937323$, and finite
lengths 1724, 1782, 1893. It detects intervals by the 104 distinct
length-20 phases and consecutive standard length-21 windows. In the
last copy the former prefix is below every read. Since copies three
or more apart have disjoint vertical ranges, comparison with the two
previous copies suffices forever. The second example uses the alternate
seam and a western escape. Its 5001768 steps give 824376 black first
reads, $N_9=1$, $E=5000000$ and the sole finite length 149, the
smallest one included in the theorem. Neither replay is needed by
the asymptotic argument.

