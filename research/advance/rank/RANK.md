# Defect budgets and arbitrarily late entry on the whole plane

No bounding box or relative-position constraint is imposed. Use the classical
square-grid ant with the ant at zero facing north. A white read (0) turns
right and a black read (1) turns left. Flip the current cell and move. The
reference word W is specified literally in [seams.py](audit/seams.py).
A defect at length k is a start whose next k letters do not occur cyclically
in W. Entry E is the first time the rest of the infinite word agrees with a
phase of W forever. Give a nonentering trajectory E=infinity.

## 1. Two sharp thresholds

For at most m initial black cells, let b_k(m) be the minimum possible N_k.
Let d_k(m) be the minimum nonnegative budget B for which E has no finite
upper bound among all placements satisfying N_k<=B. Use infinity if the set
of such budgets is empty. In the program this last case is represented by
null. Every k below is a **positive integer**.

**Theorem.** The tables below and the eleven short formulas in
[the independent derivation](audit/README.md) give both thresholds exactly.
In particular

    d_k(0) = infinity,
    d_k(m) = min over 1<=t<=min(m,11) of b_k(m-t) + c_t(k).

For B smaller than b there is no reading. For b<=B<d every reading enters,
there are finitely many distinct complete readings, and E is uniformly
bounded. For B>=d there is a family of finite seeds, of actual cost exactly
d, with entry times E0+104n for all n>=0. The same thresholds apply if one
insists on **exactly** m black cells. All finite witnesses can be padded
outside their visited sets. The successful constructions have a standard
infinite tail and so omit infinitely many sites.

These statements concern arbitrary placements. Moving one part of a seed
while leaving another part fixed is allowed. For the different question
of translating one rigid shape see [the empty-gap theorem](../normal/NORMAL.md).

For k<=4 every b is zero. For k>=5 use the all-white trajectory for m=0,
the ten change tables [m1](data/m1.txt) through [m10](data/m10.txt) for
1<=m<=10 and zero for m>=11. A phase-4 standard tail is achievable with
eleven sites. A data row gives m, the first k at which to use the row, b,
E for its witness and the list of pairs x,y. Stop at the CLOSED line.
The last row remains valid at every larger length.

| k | m=0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | >=11 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 199 | 2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 6 | 885 | 12 | 5 | 3 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 7 | 1718 | 22 | 8 | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 8 | 2850 | 32 | 11 | 8 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 9 | 3794 | 44 | 16 | 14 | 11 | 3 | 3 | 3 | 3 | 3 | 2 | 0 |
| min E | 9977 | 310 | 162 | 126 | 67 | 62 | 49 | 45 | 40 | 24 | 17 | 0 |

The last line follows from N_k<=E and a witness with equality in the last
row of each change table. For example with m=16 one has b_9=0 and d_9=4.
For m=21 and 22 the latter threshold is respectively 2 and 1. With m>=22
the exact threshold d_k(m) is k-8 for all k>=9.

[law.py](law.py) supports arbitrary-size integer queries. For instance

~~~text
python law.py 5 3 0
python law.py 9 16 4 --periods 3
python law.py 21 100 150 --order 5
~~~

The arguments are k, m and B. Option --periods n constructs an actual
placement for n in the displayed family when the budget permits. This uses
integer coordinates and no simulation over the requested delay. The parameter
of --order is explained in Section 4.

## 2. Proof of the minima

A physical prefix determines exactly the sites already seen and their current
colours. At a first visit either initial colour can be chosen. The number of
first visits reading black is the minimum initial mass of that prefix. It
is never necessary to guess a coordinate in advance. On an infinite reading
the sites first seen as black form its unique minimum seed. The search tree
therefore ranges over arbitrary placements, including seeds of unbounded
diameter.

For a prefix of n letters let L_n denote the longest suffix occurring in
the periodic language. For a requested k the forced count includes all bad
complete k-windows **and** every shorter terminal suffix that is already
illegal at its own length. All its extensions are illegal. The following two
independent computations use this lower bound in different ways.

[The generating search](minima.cpp) uses the uniqueness of length-20 factors.
It maintains the longest suffix truncated at 20 in a finite graph, and the
true length separately. A successful extension extends the whole suffix in
the unique-phase case. If the extension fails, the length falls to at most
20. There are n-L_n starts already known to fail at some length. When the
length changes from x to y<=x, precisely x+1-y starts fail for the first time,
with old match lengths y,y+1,...,x. Let C(k) count failed starts whose old
match length was at least k. Then n-L_n-C(k) is exactly the forced count at k.

An incumbent b(k) can improve only if n-L_n < max_k (b(k)+C(k)). The cached
maximum is allowed to be stale on the high side after a better incumbent is
found. This only delays pruning. At a certified three-period boundary the
ant can continue on white new sites, and no count increases. The continuation
test is given in Section 5. Read the warm-start seeds directly from the code.
They are replayed and need not be optimal. If the starting upper bound on
entry is A, lengths through A+20 suffice. Any E>0 has a bad 21-start at E-1,
by uniqueness of twenty-bit phases, so N_k>=min(E,k-20) for k>=21 when E is
finite. An infinite E gives infinitely many bad 21-starts for the same reason.

[The exclusion search](lower.cpp) takes only the proposed lower envelopes
from the tables. At every depth the number H(j) of legal complete j-windows
equals the number of times i<=n with L_i>=j. The current forced count is

    n - H(j) - min(j-1,L_n).

It suffices to retain the smallest j which could still improve, advancing
past failed lengths on each branch. A counter for a larger j is updated from
the beginning, since all earlier targets on that branch were no larger.
The traversal stops only when **no** length through the last row could
improve. It uses neither terminal detection nor the proposed seed list. See
[lower-check.txt](lower-check.txt). The witnesses in every table are
independently simulated by [verify.py](verify.py). This also checks all
intermediate lengths on a plateau. The upper bound E of the last witness
and monotonicity finish the infinite range.

## 3. Cost of a distant departure

Consider readings converging to a single eventually standard reading w.
Their initial mass is bounded by m. By requiring a sufficiently long common
prefix one fixes all first black reads of w and all its k-defects. Every
different reading must depart farther out along its standard tail. Its first
different bit must read black at a previously untouched cell. The latest
standard period boundary can be used as origin, rotating to north. With
f=-x+y, the untouched older part of the history lies well behind this
boundary, except for a fixed number of immediately preceding periods. The
departure problem is therefore local for any fixed finite number of steps.

The independent [seam argument](audit/README.md) proves the exact additional
cost c_t(k) when at most t new black cells are available. Each of the eleven
prices is achieved by one of seven fixed continuations. No larger allowance
can improve c_11. The proof includes the case where the competing readings
have no standard tail. For k>=9 one uses the finite-ink nine-letter theorem.
If arbitrarily late departures had no new 9-defect, restarting at the
fixed entry of w would leave uniformly bounded black mass. The uniform
nine-legal entry bound would force standardity while the two words still
have more than 20 common letters left. This is incompatible with the first
disagreement. Each new bad 9-start sufficiently far to the right forces at
least k-8 new bad k-starts.

For k=9 the prices as t goes from 1 to 11 are

    11, 6, 6, 6, 6, 6, 6, 6, 5, 2, 1.

As a second exclusion certificate, [depart.cpp](depart.cpp) starts from
seven preceding periods, tries all 22 possible fresh phases and proves
the short bounds by separate rectangular searches. The only branches
retained at depth 624 are the four stated zero-defect witnesses at their
first affordable mass. Each is compared with the analytically certified
infinite continuation. All other branches either spend too much mass or
exceed their defect budget. In all these tests the height never goes below
-16. The [transcript](depart-check.txt) records each guard and witness.
For the full single-site lower envelope use the independent deterministic
test through k=39 in [exclude.py](audit/exclude.py).


## 4. Accumulation and iteration

Give binary sequences the topology of agreement on arbitrarily long prefixes.
Let X(m,B) be the entire set of readings under the two budgets at the fixed
length k, and U(m,B) the subset that is eventually standard. Negative budgets
give the empty set. The set X is closed. Failure of alternation, excess mass
at first visits and excess defect count all have finite witnesses. Thus X is
compact. At an accumulation point, at least one initial black site must
escape every fixed common prefix, since the first difference is a fresh
colour choice. In particular X(m,B)' is contained in X(m-1,B).

Writing D for the derivative in the space of all eventually standard
readings, the two directions of the departure lemma give

    X(m,B)' intersect {eventually standard} = D U(m,B)
         = union over t=1,...,11 of U(m-t,B-c_t(k)).

The lower inclusion is constructive. Choose the extra sites of a minimizing
bridge farther and farther down a clean standard tail. The upper inclusion
holds even if the approximating trajectories are themselves nonstandard.
The formula iterates inside the eventually standard space, since derivatives
commute with finite unions there. Hence the minimum budget admitting a point
of the j-th derivative is exactly

    P(k,m,j) = min b_k(m-sum_i t_i) + sum_i c_{t_i}(k),

over j entries from 1 through 11 with sum at most m. Empty minima are
infinite. For j=0 this is b_k(m). Every tabulated minimum is attained on a
standard-ending reading, so restricting the minima to U loses nothing.
For k>=9 all of X lies in U by the nine-letter theorem. For k<=6 the
one-site price vanishes, and the mass inclusion also identifies the
intersection of each ambient derivative with the standard-ending space.
At k=7,8 we do not claim that iterating the ambient derivative cannot
add nonstandard points.

For j=1 the price P is sufficient for arbitrarily late entry at any k.
For k>=9 necessity follows by compactness. A bounded E gives only finitely
many possible readings, and an infinite compact set has an accumulation
point. Below the threshold every trajectory enters. For k<=4 the only
subcritical mass is zero. For k=5 through 8 the finite search in Section 5
proves necessity and entry throughout the missing cases. This proves Section 1.

### Large parameters

To compute the j-fold cost for a mass allocation a after subtracting the
base mass, k<=6 is immediate. Otherwise put L=9 when k=7 and L=11 for
larger k. Drop all sizes greater than L. The table implies two inequalities.

1. The drop in cost from 1 to 2 is at least every later single-step drop.
2. Every interior price from 2 to L lies on or above the straight chord
   between the endpoint prices.

If j<=a<2j, exchange a singleton and a larger entry t>=3 for 2 and t-1.
This cannot increase the cost. The optimal value is therefore achieved by
a-j doubles and 2j-a singles. If a>=2j we can use no singles. Among the
interior entries it suffices to keep only the cheapest size for each price,
meaning the smallest size with that price. If there are at least L-2
interior entries, consecutive partial sums of t-2 modulo L-2 give a nonempty
group with sum divisible by L-2, counting the initial zero among the partial
sums. Replace this group by the same number of endpoint entries of equal
total size. The chord inequality ensures no increase of price. Repeat.

It remains to enumerate fewer than L-2 interior entries and fill the rest with
as many L's as affordable and the remaining 2's. The initial mass in b never
needs to exceed eleven. This is a bounded list of arithmetic cases independent
of the magnitudes of m,k,j. Binary search gives the largest nonempty derivative
order. The verifier compares 46529 triples against direct convolution.

## 5. The subcritical search at lengths 5 through 8

For each positive mass m keep every branch with at most d_k(m)-1 forced
defects. It suffices to use the cap for mass one until the first black read.
Every trajectory with positive minimal mass counted here eventually passes
this first read, and the blank reading can be treated separately. As mass
increases the allowed cap never increases. It becomes negative at the first
mass in Section 6. The following lists give all positive-mass nonnegative
caps, in order from mass one.

~~~text
5    198   1   0
6    884  11   4   2   1
7   1721  25  11   8   6   3   1   1   1   1   1   1   0
8   2857  39  18  14  11   7   3   3   3   3   3   3   1   1   0
~~~

At a canonical orientation with the present position as origin and heading
north, one period has drift (-2,2) and stays in 0<=f<=10. At a boundary
preceded by three W periods and all earlier visits at f<0, a free standard
continuation is possible. Indeed the next copy sees only the last three
periods and untouched sites initially white. Directly replaying four copies
checks this assertion. Older copies have maximum f at most -16+10<0.
The condition reproduces itself one period later.

For the branch cut in [subcritical.cpp](subcritical.cpp) use seven W periods
and all earlier visits at f<-20. If there were a first difference after a
further r whole periods, the same seven-period history would apply. Any
omitted periods have f<=-32+10=-22. All the exclusions for k<=8 in
[depart.cpp](depart.cpp) consult only f>=-16, and thus apply to this history.
If a branch of current mass a and cost b were to deviate with allowance t
additional black cells, then its cost would be at least b+c_t(k). Its free
completion already proves b>=b_k(a). This contradicts the subcritical cap
at a+t. When the added cost is zero the same contradiction is immediate.
Thus the branches can stop here. Each closed leaf represents exactly one
distinct reading. Two different choices before closure give different words.

The output gives, for every nonempty pair of **actual** mass and cost, their
values, the number of distinct readings, largest entry, and one prefix
followed by a colon and the tail phase. In [data](data/) these tables are
f5 through f8, gzip compressed. Add counts and take the maximum entry over
the requested lower rectangle. The isolated mass-zero problem is handled
separately. At a budget of zero, just before entry ceases to be uniformly
bounded, the results are

| k | mass limit | number of readings | largest entry |
| ---: | ---: | ---: | ---: |
| 5 | 3 | 1 | 451 |
| 6 | 5 | 4 | 276 |
| 7 | 13 | 13617 | 377 |
| 8 | 15 | 7318 | 282 |

The sole three-site seed at the first line is {(-2,-4),(0,-6),(1,-5)}.
It has N_9=54. The sole reading on at most two black sites with N_5<=1
has seed {(0,1),(1,1)} and E=276.

## 6. Every clean reading at the first unbounded mass

Here clean means N_k=0 for the chosen k. The first mass M with unbounded
entry is one for k<=4, then **4, 6, 14, 16** at k=5,6,7,8 respectively.
There is no such finite mass for k>=9. At the four finite nontrivial
thresholds we have the following disjoint classification of all readings.

| k | M | individual words | largest E among them | E on each infinite family | largest N_9 overall |
| ---: | ---: | ---: | ---: | --- | ---: |
| 5 | 4 | 36 | 771 | 577+104n | 184 |
| 6 | 6 | 32 | 308 | 196,381,385,402 each plus 104n | 44 |
| 7 | 14 | 47098 | 485 | 179+104n | 41 |
| 8 | 16 | 21619 | 294 | 78+104n | 14 |

All family indices start at zero. An individual word means a separately
listed infinite reading outside the displayed families. Some are themselves
limit points. The five-bit family has N_9=65. The four six-bit families
in order have 14, 44, 44 and 38. The seven-bit family has 13, the eight-bit
one has 4.

For k=5,6,7, [first.cpp](first.cpp) is the zero-defect search through the
first seven-period boundary. The stored lists z5,z6,z7 each give mass,
boundary time and a prefix with its phase. For the last length use the
[already checked catalogue](../eight-general/README.md) with an extra
entry-time column and a dash for the empty prefix. The same search can be
run at 8. If the closed leaf has mass greater than the minimum possible
clean mass 3,5,5,5 respectively, the remaining allowance is strictly too
small to depart. At the minimum there is just enough. For every clean
extension differing from the standard prediction, choose the last phase-zero
boundary before the first difference. The tree at that boundary in
depart.cpp has exactly one live word at depth 624 after the difference.
It spends all the remaining mass and is the corresponding certified bridge
from audit/seams.py. No extra black site is available later.

The first possible canonical boundary of the root reading is the first
phase zero at or after entry. There are exactly seven periods from that
boundary to its recorded leaf. The seven earlier departures at each root
are individually present in the closed lists. [verify.py](verify.py)
identifies them, removes them from the separate list and includes them
at n=0,...,6 in the same family. The remaining departures, for n>=7, follow
from the seven-period proof. Different roots give distinct entry residues
when there is more than one root. For a root whose complete reading starts
with P and then W forever, take P up to its first such phase zero. Its
family is

    P W^n W[:p] A W[q:] W^infinity.

The triples (p,A,q) are the rows of audit/seams.py with p=89 for lengths
5 and 6, p=15 for length 7 and p=14 for length 8. The n=0,...,6 values of
N_9 are checked directly. At larger n all nonstandard joins are separated
and the same values follow from the departure cost of that particular word.


## 7. Rechecking the stored finite censuses

Run from this directory, without Python optimization. The basic check
replays witnesses and compares the thresholds with direct convolution.
The full check also reads each stored short-window class and every
catalogued first-mass reading.

~~~sh
python -B audit/seams.py
python -B audit/exclude.py
python -B verify.py --full
~~~

The program [recount.cpp](recount.cpp) uses diagonal coordinates, all
binary prefixes of length 20, and a six-period stopping certificate.
It charges only completed windows. At the first possible zero-cost
departure it adds the one possible delayed departure when aligning the
cut to the seven-period convention, as described in Section 6.
The saved tables `data/g5.txt` through `data/g8.txt` contain counts and
maximum onsets, including the zero-cost row at the critical mass. The
primary runs put this row in the separate zero-cost catalogue. In order
of increasing length the added pairs (count, maximum onset) are
(42,1201), (56,1026), (33488,803), (14308,702). The full check compares
every key and both fields, 183, 447, 581 and 685 keys respectively.
These are counts at the specified finite cut, before the reclassification
of early departures described above. They do not count all delayed
readings as individual leaves.

To regenerate, use a new scratch directory. On a POSIX shell with a
64-bit C++17 compiler, from `advance/rank`, the commands are

~~~sh
mkdir replay
for p in minima lower depart subcritical first recount
do
  c++ -std=c++17 -O3 -pthread "$p.cpp" -o "replay/$p"
done
for m in 1 2 3 4 5 6 7 8 9 10
do
  replay/minima "$m" > "replay/m$m.txt"
done
replay/lower > replay/lower-check.txt
replay/depart > replay/depart-check.txt
for k in 5 6 7 8
do
  replay/subcritical "$k" 6 > "replay/f$k.txt"
  replay/first "$k" 6 > "replay/z$k.txt"
  replay/recount "$k" 6 first > "replay/g$k.txt"
done
~~~

Use a writable working copy. The lower-bound verifier reads the ten
envelopes under `data`. The compressed `f` and `z` lists are plain ASCII
after decompression. For `k=8` the primary zero-cost table is the
sibling `eight-general/catalogue.txt.gz`, with its own column order,
see the reader in `verify.py`. Compare semantic fields across conventions.
The terminal statistics of the two algorithms need not coincide.
These are substantially larger jobs than the Python checks. In particular
the recorded second count at width eight visits 380,325,852,902 nodes
from its twenty-bit split. If a platform has small native thread stacks,
increase the stack allowance before running these recursive programs.

