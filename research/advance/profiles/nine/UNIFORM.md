# Uniform profile estimates up to the square-root budget

Let $P_{9,b}(n)$ count profiles at $E=n$ with $N_9\le b$ from finite
seeds. Use the notation and certificates of [NINE](NINE.md) and
[WEIGHTED §§1–3](WEIGHTED.md). We take $b\ge1$. A profile has $d$
finite standard lengths at least 149, all determined by its histogram.
Write $P_{9,b,d}(n)$ for the corresponding restricted count.

**Theorem.** Uniformly for integers $1\le b\le\sqrt n$ as $n$ tends
to infinity,
\[
 \boxed{\displaystyle
       \log P_{9,b}(n)=b\log(n/b^2)+\tfrac{11}{2}\log n+O(b).}          \tag{1}
\]
The same statement holds with $d=b$ imposed. For $0\le d<b\le\sqrt n$,
\[
       \log P_{9,b,d}(n)=d\log\!\frac{n}{(d+1)^2}
                              +6\log n+O\big(d+\log(2+b)\big).         \tag{2}
\]
All assertions hold also for **exact** $N_9=b$.
All constants here are independent of $n,b,d$. Thus both the fixed
budget power law and the growing budget estimates follow from the same
bounds. In particular as $b\to\infty$ with $b=o(\sqrt n)$ the
logarithmic equivalent is $b\log(n/b^2)$. For all $b\ge c\sqrt n$
with fixed $c>0$ the upper-budget logarithm is of order $\sqrt n$.

## 1. The first standard interval and the total turn count

Retain the turn count $K=\sum_H(\#A+2\#D)$ of [WEIGHTED](WEIGHTED.md).
For $d=b$ denote the chronological first finite long standard length
by $\ell$, and the least of the $b$ lengths by $L$. We claim
\[
 \begin{split}
        K &\ll b+\min\{\sqrt n,n/\ell\},\\
        K &\ll \min\{\sqrt n,n/L\}\qquad (b\le\sqrt n).                \tag{3}
 \end{split}
\]
Constants are absolute. By [NINE §1](NINE.md) no bad nine-start can
occur before the first standard 149-window in this stratum. The legal
path leading to it cannot come from $H$. Thus up through the first
standard run the decomposition uses only an **absolute** bounded
number of exceptional letters and periodic stretches, regardless of
$b$. The geometric polygon begins with a stem of an absolute bounded
number of straight segments, including $\ell/104-O(1)$ complete
standard periods. For bounded $\ell$ one can use (1) of
[WEIGHTED](WEIGHTED.md) directly. Otherwise choose a mesh vertex $Q$
on the stem with distance $D\gg\ell$ from the initial endpoint $P$.
Use the portion up to $Q$ as the stem below.

Construct the polygon through the standard tail, extending it by
$10(n+1)$ further periods after bounded phase alignment. End at a
standard anchor. Erase loops on the fixed mesh as in [WEIGHTED §3](WEIGHTED.md).
The excess visits in the entire original polygon number $O(1+b)$.
The residual simple arc has the same endpoints, length $O(n+1)$,
and signed turning $\pi K/2+O(1+b)$. Its edges are a subsequence of
the original mesh edges. The bearing change at the far endpoint is
$O(1)$, since the surviving final ray is straight and every preceding
part is a distance $\gg n$ from that endpoint.

We bound the bearing change of the residual arc about $P$. The
surviving part of the stem has bounded variation of bearing. Indeed
it follows portions of a bounded number of original segments in order.
The remaining subarc is compared with the **original** stem from
$P$ to $Q$, including any parts erased earlier. There are $O(1+b)$
incident pairs of elementary edges between this subarc and the stem.
Every intersection is at a mesh vertex or a shared elementary edge.
Except for the possible joint at $Q$, such a vertex is repeated in
the original polygon. The residual arc is simple and the stem is
a union of boundedly many straight pieces, so each such vertex
corresponds to boundedly many pairs. This is where a bound on
excess visits, in place of a bound on all original pairs, suffices.

As in [NINE §4](NINE.md), take the excursions of the remaining subarc
inside radius $D/2$ about $P$ that reach radius $D/4$. There are
$O(1+n/D)$ of these by their length. On the rest the bearing variation
is $O(n/D)$. For each excursion the net change of bearing about $Q$
is at most $\pi$ in magnitude. Compare it to the bearing about $P$
by the secant rectangle with the stem as joining path. The stem
bearings at the two endpoints of each excursion contribute $O(1)$
since it has boundedly many segments. All the crossing terms together
are $O(1+b)$ by the preceding paragraph. To handle contacts, omit
an arbitrarily short initial portion at $P$ and make a generic
arbitrarily small perturbation of the excursion endpoints and vertices.
There are finitely many elementary edge pairs and no disjoint closed
pair need acquire a crossing. Radius boundaries can likewise be chosen
off the vertices. The bearing estimates persist in the limit. This
argument also applies if the entire stem was erased. In that case the
joining path is still the original one.

It follows that the total turning is $O(1+b+n/\ell)$. The square-root
bound of [WEIGHTED](WEIGHTED.md) gives the first line of (3).
Since $\ell\ge L$ and $b(L-148)\le n$, for $b\le\sqrt n$ we have
$b=O(\min\{\sqrt n,n/L\})$. This proves the second line.

## 2. Upper bounds, retaining both factorials

For fixed $n$ and a prescribed unordered list of $d$ long lengths
the short histogram is described by the nine counts of
[NINE §2](NINE.md), the total number of $T$ periods, and a residual
vector of 149 integers of magnitude $O(1+b)$. Indeed the number of
regular runs and exceptional letters is $O(1+b)$, and the bounded
end corrections add. The standard interiors give no short scores.
The number of $T$ periods is fixed by the total mass after the other
data are given. The first three counts have $O(n+1)$ possibilities
each, and the last six have $O(1+K)$ each. Thus the extra factor for
end data is polynomial in $1+b$ with an absolute exponent.

For $j$ unordered long lengths, replacing each by its length minus
148 gives $j$ nonnegative entries of sum at most $n$. Sorting and
adding $0,1,\ldots,j-1$ gives distinct entries. Their $j!$
permutations fit into the ordered nonnegative lists of sum at most
$n+\binom j2$. The number of length lists for $j\le\sqrt n$ is at most
\[
                \binom{n+\binom j2+j}{j}/j!
                              \le \frac{(2n)^j}{(j!)^2}               \tag{4}
\]
for all sufficiently large $n$. This also applies when additional
lengths are already prescribed.

For $d<b$, (1) of [WEIGHTED](WEIGHTED.md) bounds $K$ by $O(\sqrt n)$.
Combining these estimates gives
\[
          P_{9,b,d}(n)
                \ \le\ (C(1+b))^{149}\frac{C^{d+1}n^{d+6}}{(d!)^2}. \tag{5}
\]
For $d=b$, prescribe $L=l$. Using (3) and (4) with $j=b-1$ gives
\[
        P_{9,b,b}(n\,;\,L=l)
          \ \le\ \frac{\exp(Cb)n^{b+2}}{((b-1)!)^2}
                     \min\{\sqrt n,n/l\}^6.                           \tag{6}
\]
Here and below the notation after the separator imposes an extra
restriction. Summing over $149\le l\le n+148$ costs a factor of order
$n^{7/2}$ in place of the minimum. Consequently
\[
          P_{9,b,b}(n)
             \ \le\ \frac{\exp(Cb)n^{b+11/2}}{((b-1)!)^2}.             \tag{7}
\]
The smaller strata in (5) add at most another such bound. Indeed
$n^d/(d!)^2$ is nondecreasing through $d=\lfloor\sqrt n\rfloor$,
and for $d=b-1$ the power of $n$ in (5) is already smaller by $1/2$.

## 3. Matching uniform lower bounds

The fixed-budget constructions can use a simplex of available lengths
in place of separate linear boxes for all standard exponents.

First take $d=b$. There is an absolute $c>0$ such that throughout
$149\le l\le cn/b$ one has
\[
        P_{9,b,b}(n\,;\,L=l)
          \ \ge\ \frac{\exp(-Cb)n^{b+2}}{((b-1)!)^2}
                     \min\{\sqrt n,n/l\}^6.                           \tag{8}
\]
Use [NINE §7.1](NINE.md) with $q=\lfloor\delta\min\{\sqrt n,n/l\}\rfloor$,
the initial exponent $n_1=\lceil(l-61)/104\rceil$ and its prescribed
deletion. For the $b-1$ later standard exponents take
\[
     n_i=\max(16,\lceil(l+1)/104\rceil)+y_i,\qquad
          y_i\ge0,\qquad \sum_{i=2}^b y_i\le \lfloor\gamma n\rfloor.
\]
The later lengths strictly exceed $l$. All these standard pieces
together cost at most $b l+104\gamma n+O(b)=O((c+\gamma)n+\sqrt n)$,
including the initial one. The number of ordered lists is
\[
        \binom{\lfloor\gamma n\rfloor+b-1}{b-1}
                \ \ge\ \frac{(\gamma n)^{b-1}}{(b-1)!}.
\]
When $b=1$ this is one.

Take the three free exponents of the axial, $B$ and $BC$ runs
in fixed small intervals of positive linear length, with the axial
exponent larger than the sum of the latter two. Choose $\gamma$
sufficiently small, then $\delta$ small, then $c$ sufficiently small.
All constants are absolute. As in [NINE §7.1](NINE.md) the spiral
costs $O(q(l+q))$, and its horizontal radius and required clearance
are $O(l+q)$. The same inequality for the alternate westward escape
therefore holds uniformly. Also $q\ge16$ and
$q\gg\min\{\sqrt n,n/l\}$. Choose $S$ or $S'$ for parity, choose one
class for the $B$ exponent modulo 14, and use a remaining positive
linear length for the $C$ run. These choices give a fixed positive
constant times $n^3 q^6$ possibilities in addition to the ordered
length lists.

The shortest length is the unique first one. Assigning the remaining
lengths to their ordered positions costs at most $(b-1)!$. For each
such assignment, the initial deletion is fixed and there are only two
seam choices. The same exact histogram recovery as in
[NINE §6.4](NINE.md) works for each assignment. This proves (8)
at exact cost $b$, with absolute implicit constants.

Since $b\le\sqrt n$, already the range
$149\le l\le c\sqrt n$ gives the matching lower bound to (7) with
$\exp(-Cb)$ in place of $\exp(Cb)$. In particular the total
logarithm is
\[
        (b+11/2)\log n-2\log((b-1)!)+O(b),
\]
as claimed in (1).

For $d<b$ use [NINE §7.2](NINE.md) with the fixed geometric input 16
and $b-1-d$ short copies of $WP$. Their total length is $O(\sqrt n)$.
Take all six multiplicities on a small fixed multiple of the
$\sqrt n$ scale, the same three free exponents on linear scales, and
the $d$ later long exponents equal to $16+y_i$ with
$\sum y_i\le\lfloor\gamma n\rfloor$. The residual $C$ exponent fits
as before. At most $2d!$ orders and deletion choices correspond to
one profile. This yields
\[
                  P_{9,b,d}(n)
                 \ \ge\ \frac{\exp(-C(d+1))n^{d+6}}{(d!)^2}           \tag{9}
\]
at exact cost, proving (2) by (5). All factorial estimates here follow
already by bounding the sum of the logarithms by integrals.

## 4. Larger upper budgets

For $b\ge c\sqrt n$, use monotonicity of an upper budget and apply
(1) with $b'=\lfloor c'\sqrt n\rfloor$. A sufficiently small
$c'\in(0,\min(c,1))$ makes the leading $b'\log(n/(b')^2)$ dominate
the absolute $O(b')$ loss. This gives a lower bound of order $\sqrt n$.
For the upper bound there are only $(n+1)^{149}$ possible short
histograms and the remaining long lengths after subtraction of 148
form a partition of weight at most $n$. For $t>0$, the logarithm of
the number of those partitions is at most
\[
             tn+\sum_{j\ge1}\frac1{j(\exp(tj)-1)}
                    \le tn+t^{-1}\sum_{j\ge1}j^{-2}.
\]
This follows from the product of the geometric series for each part
size evaluated at $\exp(-t)$. Taking $t=n^{-1/2}$ proves the stated
upper bound. The conclusion here concerns an upper budget. No
monotonicity is assumed for exact costs.

