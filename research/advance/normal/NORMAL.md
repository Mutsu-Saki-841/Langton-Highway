# Empty diagonal gaps and finite templates

The input is a finite set of black cells in the square lattice, with the ant at
the origin facing north. A white read is 0 and turns right. A black read is 1
and turns left. The ant flips the current cell and advances one unit. Write w
for the infinite stream of reads, W for the 104-bit standard period in
[gaps.py](gaps.py), and N_r for the number of starts of length-r factors of w
absent from the cyclic language of W. E is the least time from which w is a
shift of W forever. A count or entry time may be infinite.

## Conclusions

* For fixed m, k at least 9, and a nonnegative budget B, the family of all seeds
  with at most m black cells and N_k at most B has an effective finite
  description. Each template specifies diagonal orders with ties, fixed short
  gaps and independently extendible long gaps in steps of four. For k greater
  than 21 apply the single additional filter N_k at most B computed by the
  formula below. All these conditions, the entry time and the **whole graph**
  of (r,N_r), with r a variable, are Presburger definable. There is no
  bounded-box, bounded-aspect-ratio or prior convergence hypothesis.
* On a fixed translation ray S+n v, where each component of v is 2 or -2,
  exactly one of two alternatives holds. In the first, there is an n0 after
  which E is affine with nonnegative slope a multiple of 104. Each fixed N_r
  is eventually constant, with the beginning of constancy allowed to depend
  on r. In the second, all N_r for r at least 9 are at least c n - C for
  common c>0 and C, allowing infinity. This is a dichotomy, not a uniform
  algorithm for choosing between the two alternatives.
* Consequently for any **one fixed finite shape**, an unbounded family of
  9-counts over all its translates has either an individual infinite witness
  or a whole ray with this linear lower bound. To see why finitely many rays
  suffice, compare with the blank trajectory. Until the first visit to an
  initial black site the two paths coincide. The set of possible first contact
  translations for a fixed site is contained in the blank path minus that site.
  The latter is a finite set and a finite union of standard rays, because the
  blank path enters at 9977. Take the union over sites. No assumption about
  later contact is used. A possible failure of the bounded-five criterion
  with every translate eventually standard would therefore force such a ray
  with bounded N_5 and at least linearly growing N_9.

The two directions behind the first assertion are important. A short certificate
for a compressed *successful* seed can be lifted. A failed screen at the
guaranteed cutoff also proves failure for the original seed, by shortening a
hypothetical successful original. A failed short-cut heuristic has no such
implication.

## 1. Marking a successful trajectory

Use signed diagonal coordinates h equal to one of ±(x+y), ±(x-y). Let v be the
unique vector with both coordinates of absolute value 2 and h(v)=4. A period
of W at any phase restores the heading. Its displacement is v, -v or parallel
to the other diagonal. In the positive case a later height can never be more
than 9 below any earlier height in the two-sided continuation of that piece.
In the negative case reverse the inequality. In the transverse case the total
height range is at most 10. One period from each phase suffices to check these
facts since whole periods only add drift. See [bands.py](bands.py).

Suppose K=N_21 is finite. The 104 length-20 words of W are distinct. Consecutive
legal length-21 words must therefore follow the same phase. Mark time zero and
time i+2 for every bad length-21 start i. Use positions **before** reading at
these times. Each half-open interval between marks, and the last infinite
interval, reads a piece of W. For consecutive faults i,j with j>i+1, the good
starts i+1 through j-1 cover [i+2,j+2). For j=i+1 the piece is one bit.
The initial piece is covered by the good starts before the first fault or has
length two, and all two-bit words occur. If there is a fault the last mark is
E+1. If there is no fault, E=0.

Take consecutive levels a,b among the heights of the black seed **and zero**.
Choose the sign so that 0<=a<b. A clear cut is an integer

    a+11 <= c <= b-4

such that every mark has height at most c-11 (left) or at least c+14 (right).
The infinite interval ends on its drift side, or its starting side for zero
drift. A piece with both ends left stays below c. A piece with both ends right
stays at or above c+4. A crossing has drift in its direction, by the preceding
bounds. A finite crossing has length L at least 125. Indeed a displacement in
height by at least 25 is impossible in up to 104 steps by the range and drawdown
bounds (at most 13), and in 104 through 124 steps the extra height change is at
most 20. This spare length is essential for **shortening**.

## 2. Enlarging and shortening a gap

Increase b-a by 4j for any integer j>=0. Translate all right-side seed sites
and right marks by jv. Continue the old phase in each finite crossing for
another 104j steps. Other pieces have their old words, including the infinite
one. End positions and headings agree by the period displacement.

To check physical replay, fold each new cell z onto one old cell z-qv, with

    q = 0                         if h(z)<c,
    q = floor((h(z)-c)/4)         if c<=h(z)<c+4j,
    q = j                         otherwise.

The two cells have the same initial colour since the middle band is empty of
seed. In a positive crossing an old visit at local time t corresponds exactly
to the new visit at t+104q. In a negative crossing use t+104(j-q). Both have
the same read and heading, by two-sided periodic extension. For the converse
in a positive crossing, if the recovered t were negative, its old height would
be at most h(start)+9<c, incompatible with q>0. If t>=L, its old height would
be at least h(end)-9>=c+4, incompatible with q<j. The other direction exchanges
the two sides. The infinite piece needs no upper endpoint test. Noncrossing
pieces lie far enough from the cut that the correspondence is mere translation
or identity. Thus the **ordered list at each cell**, over all pieces, is
preserved under folding. This checks every read and flip, including meetings
between different crossings.

For a contraction by four, move the right side by -v and delete 104 steps from
each finite crossing. For reduced cells of height below c use the corresponding
old cell itself. For higher cells use the old cell plus v. In a positive
crossing keep old times [0,L-104) for the left and [104,L) for the right.
No left visit is lost, since the old final period is at heights at least
h(end)-4-9>=c+1. No right visit is lost, since the first period is at heights
at most h(start)+4+9<=c+2 and the right source cells have height at least c+4.
Reverse these assignments for negative drift. The same check works with one
endpoint for an infinite crossing. Again all cell lists are preserved.
Initial colours agree because `a<c` and `b>=c+4`. No claim that the *old* cut is
still clear after contraction is needed.

Every changed finite piece retains at least 21 letters. Its first 20 and last
20 letters are unchanged. Consequently all windows of lengths up to 21 meeting
joints correspond in order, even if a window meets several joints. Windows
wholly within pieces are legal. The marks stay at the prescribed boundaries
since they are tied to offsets of two after the corresponding bad starts. The
entry phase is unchanged, and E changes by 104 per added period in a finite
crossing, since the last marked time is E+1 when there is a fault.

## 3. The number of forbidden cuts

A mark at height z excludes c in [z-13,z+10], at most 24 integers. Time zero
excludes none of the admissible cuts. Thus 15+24K would suffice as a gap
threshold. The version used here improves 24K to

    C = min(31 N_14, floor(31 K/8)).

To check the refinement, the cyclic overlap tests in bands.py show that the
lengths 15 through 20 introduce no new forbidden words with two legal faces.
At length 21 there are exactly two. If a bad 21-start i has all eight
contained 14-starts good, its first bad 14-start l at or after i is obtained
by continuing one of the two words until the first illegal suffix of length
14. At a repeated site the next bit is forced by alternation. At a new site
test both bits. There are 52 leaves, with 8<=l-i<=79. For each leaf test
the bad 21-starts from i through l-8 directly, and include all starts l-7
through l because their windows contain the known bad 14-word. The positions
two steps after all these starts have range at most seven on either diagonal.
There is no step cutoff assumption in this check. The recursion asserts that
every branch still alive at length 93 would be an error.

Partition the bad 14-starts into groups by joining successive ones at distance
at most eight. For a group with first l and last r assign to it every bad
21-start whose first following or coincident bad 14-start belongs to the group.
It includes all starts from max(0,l-7) through r. If there are earlier assigned
starts, apply the leaf check to the earliest through l. Otherwise the first
eight or fewer consecutive starts already give range at most seven. The rest
of the group can add at most r-l to that range. Hence it excludes at most
31+r-l cuts. This is at most 31 times the number of bad 14-starts in it.
If l>=7 it is also at most 31/8 times the number of assigned bad 21-starts,
since there are at least 8+r-l. For l<7 this is the initial group. Its marks
have times at most r+2 and heights at most r+2, hence can exclude at most
r+2 integers c>=11. There are at least r+1 assigned bad starts. Summing proves
the bound. There are b-a-14 admissible cuts before excluding any marks.

## 4. Templates and the exact all-length formula

For an input budget set s=min(k,21). A *screen* is the condition N_s<=B.
Use U=15+C0 where any of the following applicable upper bounds is valid.

| Screen | C0 |
| --- | ---: |
| s=21 | floor(31 B / 8) |
| 14<=s<=20 | 31 B |
| 9<=s<=13 | floor(31 (217m+351020(B+1)) / 8) |
| B=0, s=13 | 0 |
| B=0, 9<=s<=12 | floor(31 max(0,12m-97) / 8) |

The third row uses the [nine-letter control theorem](../local/README.md)
with r=21. The final rows use the [exact onset theorem](../entry/README.md).
In particular the screen implies finite entry for every case of the table.

Sort both coordinates x+y and x-y of the seed together with zero. For each
gap g>=U replace g by U+((g-U) mod 4), preserving which side contains the
origin, ties and all orders. Coordinates stay integral, since parities agree.
All resulting sites have sup norm at most m(U+3). Each such gap can be reduced
from a successful original, one period at a time, choosing a new cut as
necessary. Conversely from a successful representative expand the retained
gaps. Thus the screen is equivalent on the input and representative. Among
arbitrary seeds with at most m sites only finitely many representatives occur.
To recognize the screen on one representative simulate until B+1 faults have
been observed or an infinite standard continuation has been certified. This
halts by nine-letter control and the explicit test below.

Fix a clear cut in the representative for each gap at least U. Enlarging
another gap on the same axis leaves the cut and the marks on its two sides
in the same order. The cut is moved if necessary, and distances to it cannot
decrease. Enlarging on the other axis leaves heights unchanged. The ordered
sequence of marks persists and all crossing indicators are independent of the
amounts of expansion. In particular one long piece can cross several cuts.

List all **finite maximal matches** to W of length at least 20, with lengths
L_i. Equivalently list maximal runs of good 20-starts whose phases advance by
one, adding 19 to each run length. Exclude the infinite run starting at E.
Each crossing piece lies in one such finite match and distinct crossing pieces
for the same cut have distinct matches. Indeed the separating bad start two
steps before the joint prevents any common match containing both whole
pieces. The same argument separates each finite crossing from the infinite
tail. The good 20-starts and their adjacency across joints are unchanged
up to shifts, by the 21-window correspondence. Only runs containing enlarged
pieces lengthen.

Let q_g be the number of periods added at gap g. Put a_ig=1 if the i-th
match contains a finite crossing of this cut, and 0 otherwise. With subscript
0 denoting the representative, set

    T_i = 104 sum_g a_ig q_g,
    E = E0 + sum_i T_i,
    N_r = N_r^0 + sum_i min(T_i, max(0,r-1-L_i))    for r>=20.

For r<=21 the counts stay fixed. To prove the displayed formula, among the E
starts before entry each finite match contributes exactly
max(0,L_i+T_i-r+1) legal r-starts for r>=20. Subtract these from E. The
formula gives a graph with only integer affine expressions, maxima and minima.
The same holds for N_r^0 as a function of r. The extra budget filter for k>21
is therefore also explicit. If k itself is to be variable, split off the
finitely many k below 21 and use the common screen for k>=21.

On a ray with h(v)=4, write d=min h(S). If S is empty the conclusion is
immediate. Once d+4n>=15+C for the actual trajectory at n, a single clear
cut between the origin and the first seed level proves the first alternative
for all larger indices, by expansion alone. Otherwise for every n with
d+4n>=15 and finite N_9 one has

    d+4n <= 14 + 31/8 (217m+351020(N_9+1)).

If N_9 is infinite the lower bound is automatic. This proves the second
alternative without assuming that every trajectory converges. A fixed budget
therefore gives a computable finite start for testing its screen on a ray.

## 5. Program, termination and practical limits

[gaps.py](gaps.py) implements a single input test. Supply a JSON array of
distinct integer pairs, or @ followed by a file name. The next arguments are
the window k, its budget B, and optionally a list of positive window lengths.

~~~text
python gaps.py "[[-20000000000000145,-20000000000000117]]" 21 100000 5 9 14 21 104 3000000000000000000
python bands.py
python check.py
~~~

This example uses the representative (-143,-115), which has entry 28938. Its
one relevant match begins at 9977 and has length 6477. Add 10000000000000001
periods. The new entry time is 1040000000000029042 and the six counts are
485, 8669, 15427, 19212, 22564 and 1040000000000029042.

The simulator tests a proposed periodic continuation as soon as the last
104 reads form a rotation of W. For each of the 104 within-period contacts
write its site as a+jv with a canonical representative a of its residue class
modulo the period displacement v. At site a+nv the contacts have j<=n, ordered
by decreasing j and then increasing within-period time. These are a suffix of
a fixed alternating list. Its first bit, when the entire list is present, is
zero. Thus finitely many black requirements and finitely many current black
sites suffice to test every future read. A mismatch permits skipping further
tests until the first predicted error is read. A successful test is extended
backwards to the earliest matching phase. This is an exact infinite-tail test,
not extrapolation from a repeated prefix.

Small exploratory caps are tried first. A lift with explicit clear cuts is
always conclusive. A timeout or missing cut in this stage causes a retry,
never rejection. The guaranteed cap can be very large. The mathematical
termination claim assumes unrestricted time and memory. Supplying --limit
makes the run interruptible and an exceeded limit is **inconclusive**. Python
3.10 or later, standard library only, assertions enabled. The lower-level
trace(seed) without a budget is a partial procedure, unlike solve(seed,k,B).

