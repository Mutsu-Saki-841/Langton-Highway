# A linear box, a simulation bound and entire affine families

Use [the gap theorem](NORMAL.md) and its notation. The statements below
separate a small *cover* of successful seeds from a single deterministic
normalization of an input whose status is unknown.

## 1. A box of linear radius covers the whole successful set

Fix at most m black sites and require N_k<=B with k>=9. Work first with
the screen s=min(k,21). Put A=B for s=21, A=9B+3 for 14<=s<21 and
A=217m+351020(B+1) otherwise. The local conversion and nine-letter bounds
give N_21<=A on every successful screen. Set

    R = 18m + floor(35A/8).

It suffices to simulate as potential templates the seeds in the sup-norm
ball of radius R. Allow arbitrary independent four-unit expansions of every
gap admitting a clear cut with the original margins (11,14). Retain the
templates satisfying their screen. For k>21 also impose the lifted N_k
constraint. This gives exactly the requested seeds, with overlaps allowed.

Indeed call a cut robust if a+11<=c<=b-8 and every mark has signed height
at most c-11 or at least c+18. Contraction by four leaves the cut clear
with the ordinary margins. A different gap which already had a clear cut
keeps one. If it is on the other axis its heights do not change. On this
axis, translate the cut along with its own endpoints if they move. A mark
on the opposite side of the contracting cut remains separated from the
old cut by the contracting cut's margins. Thus expanding an already
shortened gap remains possible. For two contractions in the same gap it
suffices to keep the latest cut.

Repeat any robust shortening until none is available. The sum of the two
spans of the seed levels together with zero strictly decreases, so this
process terminates. Each gap of width g then contributes max(0,g-18)
candidate cuts, all forbidden. Along **one entire diagonal**, counted on
both sides of zero, a mark at signed height z forbids an interval
[z-17,z+10] of length 28. Opposite signs do not double the bill. Equivalently
in the original unsigned coordinate every positive-side forbidden interval
lies in [z-17,z+10], and every negative-side interval lies in [z-10,z+17].
Only cuts of absolute coordinate at least 11 are candidates.

Group marks as in Section 3 of NORMAL.md. For a group with height span H,
if its entire height interval is nonnegative or nonpositive, it excludes
at most 28+H cuts. If it straddles zero, the number of candidates on both
sides together is at most H, since the excluded positive part reaches at
most max z+10 and the negative part at most 10-min z in absolute value.
Thus in all cases a group from l to r excludes at most 35+r-l cuts. Dividing
by its at least 8+r-l assigned faults gives the coefficient 35/8. For l<7
the two sides together contribute at most 2(r+2), less than or equal to
35(r+1)/8. The initial mark excludes nothing. The total span of each
diagonal is therefore at most 18m+floor(35A/8). As zero is included, the
sup norm of every point is at most R. The latest cuts allow every removed
gap to be enlarged independently, proving coverage. This proof need not
compute a sequence of cuts from an unclassified input.

For an especially simple alternative, put the marks into the sorted list
of levels together with the seed and zero. A spacing of length at least 29
between two consecutive levels can be shortened using c=left+11 in outward
coordinates, leaving a clear cut. This gives the coarser radius 28(m+A)
without the grouping test.

## 2. An a priori bound for the deterministic test

For a single input use the canonical cutoff U from NORMAL.md. Its
representative has radius at most m(U+3). Let d be the sum of the coordinate
spans of the representative and zero. In a prefix of length T through
entry or earlier, write n for the number of complete bad 21-windows.
[The escape estimate](../compact-eight/ESCAPE.md) gives

    D = d + 7n + 20,
    6T <= 13(D+2)^2 - 52m0 + 474n + 1160,

where m0 is the actual seed size. There is also a bound linear in d:

    T <= (n+1)(26D+337).

In the partition used for the escape estimate there are at most n+1
pieces. Every standard piece has an oriented diagonal along which each
whole period advances four. The remainder loses at most nine units. Its
length is thus at most 104 floor((D+9)/4)+103, at most 26D+337. This also
covers the final arbitrary piece of length at most 20.

Both estimates can use n=A until a screen rejection. The bound for s=21
is immediate. For s>=14 use the finite-word cost N_21<=9N_14+3. The
finite-prefix version of nine-letter control applies for the other lengths.
A standard suffix is detected no later than E+104. If an earlier trial
predicted a mismatch past that time, it would already have agreed on a
synchronizing block with the true tail and could not have that mismatch.
Thus add 105 steps to either upper bound, rounding upward and using A
in place of n. Before this many simulated steps one must either exceed
the budget or have a certificate. The deterministic test needs

    O((m+B+1)^3)

simulated ant steps, uniformly in the input coordinates and in the
requested length k. This is a pseudopolynomial step bound. It excludes
input and output costs and the cost of the data structures testing a tail.
The optional heuristic attempts in gaps.py have fixed step limits. They
do not affect the asymptotic bound. On the smaller cover the quadratic
bound alone gives O((m+B+1)^2) steps for each representative. The number
of possible representatives is not polynomial in m.

## 3. Extremal curves and arbitrary straight-line motions

Consider the set of all successful placements at fixed m,k,B. For k>21,
split each expandable parameter q_g into the fixed values 0,...,k-1
and the interval q_g>=k. This finite split makes the k-constraint constant
on each part by the positive-part formula. Absorb the fixed contributions
and the minima of the remaining intervals into a new base placement.
For any nonempty family so obtained and fixed r>=20, every term in N_r
is nondecreasing in each free parameter. Taking all free parameters equal
to ceil(r/104) suffices to attain the maximum. Hence each part contributes

    N_r(base) + sum_i max(0,r-1-L_i),

where the sum uses just the finite matches touched by at least one free
parameter. The base count itself is eventually constant as r grows.
The overall maximum is therefore an **exact integer affine function for
all sufficiently large r**. It exists at every length whenever the family
is nonempty. The eventual slope is the largest number of finite matches
touched in any part. It is zero exactly when entry is uniformly bounded.
Several matches can be extended by the same physical gap. Consequently
the slope need not be a count of independently variable coordinates.
A maximizing placement at length r is available within radius

    R + 4m (k + ceil(r/104)).

Here each coordinate has at most m gaps. For k<=21 there is no split and
the k term can be dropped. This bound also works for r<20.

More generally let each of finitely many sites vary affinely in an integer
parameter n, with integral slopes and intercepts. Remove permanent duplicates
and ignore finitely many isolated collisions. On each residue class modulo
four, all level orders, ties and spacing residues eventually settle. Every
changing gap then grows at least linearly. If there is a subsequence with
N_9=o(n), the marks at a sufficiently late member admit a simultaneous
clear cut in **every** growing gap by nine-letter control. Their subsequent
independent expansions give entry affine in the residue-class index and
all fixed N_r eventually constant. Otherwise N_9 has a positive linear
lower bound, also valid for all larger window lengths. This argument
allows infinity. A fixed translation by (±2,±2) per step already has fixed
spacing residues and requires no splitting.

