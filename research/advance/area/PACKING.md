# A sharp local time estimate

Use the square-grid ant, white read 0 and turn right, black read 1 and
turn left, flip then advance. In the initial pose put the ant at the
origin heading north. The board may have infinitely many black cells.
Use the 104-letter word $W$ in [construct.py](construct.py). In a finite
time interval, $N_k$ counts the length $k$ factors wholly in the interval
which do not occur cyclically in $W$. Count overlapping starts separately.

For any finite set $Q$ of sites let $T_Q$ be the number of reads in $Q$
in that interval. Write $Q^{+a}$ for its closed lattice neighbourhood
in the maximum norm, of radius $a$.

**Theorem 1.** For every such interval,
```math
 \boxed{\quad T_Q\ \le\ \frac{13}{3}|Q^{+7}| + 130935\,(N_{21}+1).\quad}       \tag{1}
```
The same inequality holds on a whole trajectory by taking increasing
prefixes. The additive coefficient is deliberately loose. The area
coefficient $13/3$ is optimal even for squares centred at the initial
ant, finite seeds, $N_8=0$, $N_{21}$ at most linear in the side, and
only counting visits with a bad length $r$ window, for any fixed
positive ratio of $r$ to the side. See [the construction](SQUARE.md).

In particular $Q_R=[-R,R]^2\cap\mathbb Z^2$ satisfies
```math
 T_{Q_R}\le \frac{13}{3}(2R+15)^2+130935(N_{21}+1).
```
For finite seeds of mass $m$, [the length-nine estimate](../local/NINE-LINEAR.md)
gives $N_{21}\le217m+351020(N_9+1)$. Thus $m+N_9=O(R)$
implies $T_{Q_R}\le(52/3)R^2+O(R)$. Alternatively, $N_{21}=O(R)$
alone suffices. No condition on the support radius is needed for this upper
bound.

## 1. The interior of a power of W

Use $d=x+y$, $f=y-x$, so lattice sites satisfy $d\equiv f\bmod2$.
With initial north heading, $W$ restores the heading and adds $(0,4)$
to $(d,f)$. Its read footprint satisfies $-7\le d\le3$ and
$0\le f\le10$. Consider a stretch $W^n$ of the true reading. From the
point of view of its initial pose, take a longitudinal coordinate
$\ell=f$ and transverse coordinate $d$.

On every slice $7\le\ell\le4n-1$, **all** sites on the eleven lines
$-7\le d\le3$ start white when first read during this stretch. Here are
the total numbers of reads in the slice, and the transverse coordinates
left black after the stretch.

| $\ell\bmod4$ | reads | $d$ left black |
|---:|---:|---|
|0|25|$-6,0,2$|
|1|32|$-7,3$|
|2|27|$-2$|
|3|20|$-7,-5,-3,-1,1,3$|

In particular a slice has at least one black site afterwards. On the
two boundary lines every site that exists in the slice is left black.

For a direct check, a read at index $i$ of a single period having
$f=4a+b$, $0\le b<4$, gives a visit to $(d,b)$ at time $i-104a$ of
the doubly repeated path. Sort the visits separately for each of
22 classes. The first bit is zero and subsequent bits alternate.
Earlier periods reach at most $\ell=6$, and subsequent ones start at
$\ell=4n$, justifying the stated interior range. These checks are in
`table_road` in [check.py](check.py). They apply without assuming
anything about the board outside the stretch.

## 2. Rectangles with one extra line

For each $W^n$ use absolute $d,f$ coordinates. If the displacement
is along $f$, use $d$ as transverse coordinate and $f$ as longitudinal
coordinate. Exchange them for displacement along $d$. The actual
transverse interval of the eleven lines is $[a,a+10]$. Enlarge it to
$[a,a+11]$ by adding one line on the **increasing absolute** side of
the transverse axis. Always do this on the same side, including when
the road runs backwards.

The longitudinal origin is $b$. Write the absolute longitudinal
coordinate as $b+\varepsilon\ell$, $\varepsilon=\pm1$.
For $5\le i<n-5$, use the following absolute intervals of four
consecutive values.
```math
 \begin{array}{c|c}
 \varepsilon&\text{interval}\\\hline
 +1 &[b+4i,b+4i+3]\\
 -1 &[b-4i-4,b-4i-1]
 \end{array}
```
Each such interval together with the enlarged transverse interval
gives one tile. It contains $24$ lattice sites and its part in the
eleven actual lines accounts for $25+32+27+20=104$ reads. Every point
of the longitudinal interval satisfies $20\le\ell\le4n-20$. Moving by
at most eleven longitudinal units keeps it inside the verified range
of Section 1. The tile has maximum-norm diameter at most seven in
the physical plane, since $x=(d-f)/2$, $y=(d+f)/2$.

All the resulting rectangles start at odd $d$ and even $f$, where
start means the smaller endpoint on each axis. Indeed a north or
south heading occurs at even $d,f$, and an east or west heading at
odd $d,f$. A quarter turn exchanges the axes up to signs. The
unrotated transverse endpoints $-7,3$ are odd, and the chosen
longitudinal intervals start with the parity of $b$. This proves the
claim for all four headings. In particular, along either axis the
nonempty overlap of any two of our intervals has at least two
consecutive values.

## 3. Charging repeated coverage

Split the time interval into disjoint stretches $W^n$ and other
steps. Tag every read of a stretch in its actual eleven-line parts
of the tiles as a tile read. All other reads are exceptional.
Process the stretches in time order. Keep a collection of disjoint
tiles. On encountering an exceptional read outside the stretches,
discard the tile containing its site if present. For a whole stretch:

1. First discard every old tile containing **any** exceptional read
   of the stretch.
2. Then insert all the new tiles.

The inductive invariant says that the collection is disjoint and
each surviving tile retains the colours its own stretch left on the
eleven actual lines. In particular, the first step discards at most
one old tile per exceptional read.

Suppose a surviving old tile and a new one would intersect. In the
parallel case the two transverse intervals have the same length twelve
and start with the same parity. Some old boundary line belongs to
both actual eleven-line intervals. Choose a common longitudinal value
of the appropriate parity, possible by Section 2. This gives a site
which the old stretch left black and the new stretch requires to
start white.

For perpendicular tiles, consider the old longitudinal interval,
which now overlaps the new enlarged transverse interval. Some value
in the overlap is in the new **actual** transverse interval, since
only one line was added. Choose an old black site in this slice using
Section 1. The new longitudinal coordinate of this site lies at
distance at most eleven from the new longitudinal interval, because
the old transverse interval has twelve positions and meets that
interval. Consequently the site still belongs to the new stretch's
verified interior. The new stretch requires this site to start white
as well. This reasoning needs the whole old slice, even if only part
of it lies in the new tile.

In either case there is a contradiction at the first visit by the
new stretch. It is immaterial whether that particular visit was tagged
as exceptional. Thus no new tile meets a surviving old tile. No old
tile retained through both steps experienced a read, and new tiles of
one stretch are disjoint. The invariant follows.

Let $Z$ count exceptional reads. Among tiles meeting $Q$, at most $Z$
have been discarded over the entire interval, and every survivor
is contained in $Q^{+7}$. It follows that
```math
 T_Q\le104\left(Z+\frac{|Q^{+7}|}{24}\right)+Z .                  \tag{2}
```
In fact the discarded-tile term here only needs exceptional reads in
$Q^{+7}$.

## 4. Choosing the stretches

The 104 cyclic factors of $W$ of length twenty are distinct. Remove
the final letter of each bad length-21 factor as an exceptional step.
This leaves at most $N_{21}+1$ intervals. Any one with length at least
21 must follow a single phase by overlap. Trim at most 103 letters
at each end to keep only full copies of $W$, or discard the whole
interval if there is no full copy. Short intervals also cost at most
206 steps each. At most ten periods of reads per retained power are
outside the tiles by their exact count in Section 2. This gives
```math
 Z\le N_{21}+(206+1040)(N_{21}+1)\le1247(N_{21}+1).
```
Substitution in (2) proves (1).

**Scope.** The estimate is local to the specified set $Q$. If the
initial support is in $Q_R$, the ant is still free to go outside it.
A bound on the total number of defective starts in the plane with
the same leading coefficient would require control of those excursions.

