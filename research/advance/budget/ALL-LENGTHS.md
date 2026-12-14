# When does one placement maximize every window count?

Use the square, masks and counts $N_r$ of the [budget theorem](THEOREM.md). The starting head is at the origin facing north. A mask is nonempty and has width and height at most four. All integer translations are allowed. In these notes a **common maximizer** is one placement maximizing every $N_r$, simultaneously for all integers $r\ge6$. Distinct placements are counted separately even when they give the same entire read word.

Write $F_b=\{x:N_5(x)=b\}$ and $F_{\le B}=\bigcup_{b=0}^B F_b$. Given one of these domains $D$ and a set of test lengths $S\subseteq\{6,7,\ldots\}$, put

$$
 A(D,S)=\bigcap_{r\in S}\operatorname*{arg\,max}_{x\in D}N_r(x),
 \qquad A(D)=A(D,\{6,7,\ldots\}).
$$

The two budget conventions give different answers to the question of finite testing. For **exact** budgets a fixed finite set works simultaneously for all costs $b$. Its largest length must be at least $R=1\,279\,366$. This bound is sharp. For **at-most** budgets no fixed finite set works, even to decide whether a common maximizer exists.

## Classification

For $b\ge199$, the exact-cost problem has a common maximizer if and only if $F_b$ is finite. The complete list of the 3,158 infinite cases is specified by the positive entries of `ordinary_rays` in [fibres.csv.gz](data/fibres.csv.gz). These include all costs from 199 through 2308. The last is 8011. On every remaining fibre in this range the unique common maximizer is

$$
 X_b=(\texttt{0x453A},(425-2b,454-2b)).
$$

For $B\ge199$, the at-most problem has no common maximizer.

Below 199 there are exactly the following successful values. Each has a unique common maximizer.

| Budget convention | Number | Complete list below 199 |
|---|---:|---|
| $N_5\le B$ | 12 | 14, 15, 18, 19, 36, 70, 71, 72, 87, 97, 140, 193 |
| $N_5=b$ | 15 | 14, 18, 36, 52, 64, 67, 70, 73, 76, 87, 93, 97, 140, 188, 193 |

For example, `0x885B` at $(10,-1)$ uses 70 units and simultaneously wins every length at budgets 70, 71 and 72. When the exact cost must equal 71 or 72 this placement is ineligible and no common maximizer exists.

The exact tests in the lower range $0\le b,B\le198$ use [all-early.csv](data/all-early.csv), [all-winners.csv](data/all-winners.csv) and [all-defeats.csv](data/all-defeats.csv). The first table records the number of common maximizers and the first $s$ where even $A(D,\{6,\ldots,s\})$ is empty. A surviving placement is identified by its decimal mask and anchor in the second table. For every unsuccessful candidate surviving lengths 6 through 10, the third table identifies its first loss and a strictly better eligible placement.

## Proof of the classification

### A necessary condition

The read sequence of every placement eventually follows a phase of the standard 104-bit cycle $W$. The first time from which it does so forever is $E$. For each fixed placement,

$$
 N_r\le N_{r+1}\le E,\qquad N_r=E \quad (r\ge E+104).
$$

An illegal word stays illegal under extension. No illegal word starts at or after $E$. A legal word beginning before $E$ and continuing through $E+104$ would force the same phase at the onset, extending the permanent tail backwards. This explains the last equality.

Any common maximizer must therefore also maximize $E$. To see this, compare it with any single other candidate at a length large enough for both to have saturated. If $E$ is unbounded on the domain, there is no common maximizer.

The [fibre count](INVERSE.md) gives an ordinary ray at each infinite cost. On that ray $N_5$ is constant and $E$ increases by a positive multiple of 104 forever. This proves the negative assertions for both conventions.

### The high finite fibres

Suppose $b\ge199$ and $F_b$ is finite. Then $b\ge2309$. Each of the 17 short positive rays contributes one point. An optional long positive placement and isolated active placements are the only other possibilities. In fact, at each length the 17 short points occupy the first 17 places. Their internal order and its three changes are exactly those in the [inverse theorem](INVERSE.md). In particular `0x1437` at $(437-2b,463-2b)$ takes second place for every length, including the limiting value $E$.

To verify the assertion for the long positive placement, the comparison through length 104 in the inverse theorem uses only root intercepts and applies at every feasible cost in this range. For $r\ge104$, a lower bound on every short point is

$$
 \min(220b-164921,\ 116b+104-69823).
$$

An upper bound on the long point is $(6912b-9606024)/63$. The lower bound is already strictly larger at 2309, and both its slopes are larger.

For an isolated placement use the exact-cost singleton maxima from [representatives.csv.gz](data/representatives.csv.gz) through length 10. A direct check of the cyclic dictionary shows that an 11-bit word whose length-10 prefix and suffix are both legal must itself be legal. Every illegal length-11 start therefore charges an illegal length-10 start at the same site or one later. A site can receive at most two charges, giving $N_{11}\le2N_{10}$. For lengths from 12 onwards the [isolated onset maximum](data/onset-bins.csv.gz) at this exact cost is an upper bound, while the smallest $N_{12}$ on a short ray is a lower bound.

The computer checks only costs above 198 having at least one isolated placement and no ordinary root. The upper and lower bounds above give the following margins in [all-summary.json](data/all-summary.json). For the last two rows these are certified lower bounds on the actual margins. The proof yields the ordering of the first 17, with the final order also applying to $E$.

| Length | Lower bound for the weakest short point | Smallest certified margin | Cost of that minimum |
|---:|---:|---:|---:|
| 6 | $7b-2721$ | 3828 | 2309 |
| 7 | $16b-7583$ | 10630 | 2309 |
| 8 | $24b-10524$ | 14270 | 2309 |
| 9 | $36b-17767$ | 24560 | 2309 |
| 10 | $47b-24894$ | 34789 | 2309 |
| 11 | $58b-32519$ | 3467 | 2352 |
| $r\ge12$ | $68b-39476$ | 14399 | 2309 |

### The small finite domains

The full square contains 48,515,337 placements with $N_5<199$. All are near, and the two budget replays give every tie at lengths 6 through 10. Intersect these five maximizing sets. Any common maximizer must survive. A surviving placement is simulated directly once more from its initial black cells.

For $6\le r\le19$, the complete exact-cost upper bounds with witnesses are in [small-bounds.csv.gz](data/small-bounds.csv.gz). At $r\ge20$ use the list of lengths $L$ of the finite maximal matches with $W^\infty$, counted with multiplicity and discarding lengths below 20. The length-20 words determine distinct phases. The [maximal-interval formula](../strips/STRIPS.md) gives

$$
 c(r)=N_r=E-\sum_L (L-r+1)_+.
$$

For each cost, [small-profiles.csv.gz](data/small-profiles.csv.gz) contains the undominated curves supplied by the separate [all-length replay](../global/surface.cpp). For an at-most budget take all lower costs too. A single envelope value suffices here because the candidate list already retains every possible common maximizer.

For clarity, the curve reductions preserve all values by the following test. A profile $c$ is nondecreasing and concave. To check $c(r)\ge d(r)$ for all $r\ge20$, test 20, all knots $L+1$ of $d$, and the eventual constant. Between two tested consecutive knots the difference $c-d$ is concave, so it cannot drop below both endpoint values. The same reasoning justifies discarding an entire placement of onset $E$ below a previously attained $N_{20}$ at its cost. The checker repeats the dominance tests on the final reduced lists against every incoming curve. For a surviving short candidate it also finds the first loss against each competitor by binary search on the first interval whose right endpoint loses. On that interval the set where the candidate still wins or ties is an initial interval by concavity.

The low-cost certificate contains 2786 short maxima and 393 undominated profiles. The direct trajectory check covers 766 distinct identities. The last first loss for the at-most constraint occurs at $B=80$, where the candidate loses by 6081 to 6083 at length 63. For the exact constraint it occurs at $b=26$, where both tied initial placements first lose at length 88 by 2968 to 2969. Thus the least sufficient last lengths of a full prefix starting at 6 in the low domain alone are 63 and 88 respectively.

## A sharp uniform end length

Let $R=1\,279\,366$. For every exact cost $b$,

$$
 A(F_b)=A(F_b,\{6,7,\ldots,R\}).
$$

For $b\ge199$ one may replace the entire prefix by **any one** length from 6 through 10 and **any one** length at least $R$.

All placements below cost 199 have $E\le12065$, so the first assertion there follows by saturation. For every high finite fibre the unique optimizer already wins at each individual length. It remains to exclude any common winner in the two-length test on each infinite fibre.

Every exact maximum at a length between 6 and 10 is attained only by isolated or short positive placements. This follows from the complete finite tie lists and the [sharp laws](THEOREM.md). For infinite costs $b\le5947$ such a winner has

$$
 E\le A=\max(320197,\ 220\cdot5947-37653)=1270687.
$$

An ordinary root of that cost has onset at most 320197 and step at most 624. The first level with onset greater than $A$ has onset at most $A+624$. As $A+624+104<R$, it already has $N_R>A$. Monotonicity gives the exclusion at every later length.

The remaining infinite costs are $6266,6316,6321,6622,7172,8011$. Each has exactly one ordinary root. All the short-window objectives uniquely select $X_b$ there. For each cost take the first ordinary level whose onset exceeds $E(X_b)$. The six [direct witnesses](data/cutoff-witnesses.csv) all give $N_R>E(X_b)$. In five of the six cases $N_R$ has already saturated. The sixth case gives the lower bound on the largest required length.

### Why no smaller end length works

At $b=7172$ write

$$
 X=X_{7172},\qquad
 O_n=(\texttt{0x6F7C},(-140-2n,-123-2n)),\quad n\ge0 .
$$

There is just one ordinary ray. Each isolated placement has $E\le320197$. Among positive rays $X$ wins at every length. It also beats the isolated and ordinary placements at $6\le r\le10$ by the exact-cost laws. For $11\le r\le104$, use $N_{11}(X)=408778$ and $N_{104}(O_n)=260926$.

For $r\ge104$ the two remaining profiles are

$$
 \begin{aligned}
 N_r(X)&=\min(1540187,\ 817463+r),\\
 N_r(O_n)&=267238+104n-(6415+104n-r+1)_+ .
 \end{aligned}
$$

The first formula is the short-ray identity. For the second, the ordinary root has matching cuts at heights 22 and 26 with 31 crossings per cut. The lifted excursion has a single 104-bit standard cycle of winding $+1$ and span 2. Direct replay through six insertions gives a single maximal standard match of length at least 104, starting at 9977 and having length $6415+104n$. For $n\ge5$, the growing standard core has at least four full turns. By the [fixed-gap argument](../strips/STRIPS.md), adding one more copy inserts a standard turn inside that match. Its endpoints remain maximal. A match of length at least 104 meeting the inserted turn lies in the same interval by uniqueness of the phase on a 20-bit overlap inside the core. Thus the formula holds inductively.

The maximum of the second expression over $n$ is $260822+r$, attained precisely for $n\ge\max(0,\lceil(r-6416)/104\rceil)$. It first ties $X$ at length $1\,279\,365$, after $X$ has saturated, and first beats it at $R$. The direct witness with $n=12240$ has anchor $(-24620,-24603)$ and gives 1540187 and 1540188 at these two consecutive lengths. The checker compares the actual read strings to the full rotated words at both lengths.

It follows that $X$ survives every test using only lengths below $R$. The full common set here is empty. Thus any fixed set of tests, even for existence alone, must contain some length at least $R$.

### Why at-most budgets admit no finite test

Fix a finite list of lengths. For each length the ordinary rays have eventually constant counts along the ray and hence a uniform finite bound over the finitely many ordinary roots. Isolated placements and the blank inactive class are bounded as well. Among the positive rays, $X_B$ eventually wins uniquely at that length and its score increases without bound. Taking the maximum of finitely many sufficient budgets makes $X_B$ a common maximizer for the whole list. For every such budget above 198 the true common set is empty by the unbounded onset. This proves the claim.

## Characterizing all finite tests for exact costs

The largest required length and the number of required lengths are distinct questions. To determine the latter, first impose a length at least $R$, already proved necessary. On every fibre below 199 this test retains exactly the placements of largest onset. The second replay found 207 such placements across the 199 exact costs. For each one define

$$
 D_x=\{r\ge6:N_r(x)<M_r^{=}(N_5(x))\}.
$$

Each $D_x$ is finite by saturation. An empty set means $x$ is a true common maximizer. In the other cases a test list must meet $D_x$ to remove $x$. The problem of recovering the whole maximizing set requires hitting every nonempty $D_x$. To decide existence alone one needs only the constraints from costs lacking a common maximizer. In either case one may discard a loss set containing another required loss set.

For the finite reduction, [test_basis.py](test_basis.py) computes the equality failures from discrete profile differences. It lists a witness for every inclusion-minimal nonempty loss set in [test-basis.csv](data/test-basis.csv), using inclusive endpoints. Each witness certifies a necessary requirement. Every other required set contains a listed one, so these conditions suffice on the low fibres. They also force at least one length between 6 and 10. Together with the long test this covers all the higher fibres by the two-length result above.

The separate [onset-first verification](verify_common.py) uses direct simulation from time zero, a reverse scan of the read word, and individual comparisons through joint saturation at length 567. It checks the exact and at-most common sets and derives the same irreducible constraints by comparing all pairs of loss sets. The [summary](data/test-basis.json) gives the smallest lists and their lower certificates.

Both criteria give the same six inclusion-minimal nonempty sets. In the table every witness is an onset maximizer at its own exact cost. Each fails to be a common maximizer precisely on the listed lengths. The six costs have no common maximizer.

| Exact cost | Witness mask | Anchor | Complete loss set |
|---:|---|---|---|
| 0 | `0x1955` | $(-7,-7)$ | $\{8\}$ |
| 19 | `0x7FF5` | $(6,9)$ | $\{7\}$ |
| 25 | `0xCEB2` | $(-1,-6)$ | $\{6\}$ |
| 27 | `0x7C54` | $(0,8)$ | $[28,34]$ |
| 137 | `0xD0C6` | $(12,11)$ | $[10,18]$ |
| 56 | `0x0FFF` | $(3,11)$ | $[10,17]\cup[29,37]$ |

**Necessary and sufficient test.** A fixed list works for all exact costs if and only if it meets every set in the last column and contains some length at least $R$. This holds both for deciding existence and for recovering the full common maximizing set.

The first five rows are disjoint. The separate long requirement therefore forces at least six lengths. All minimum lists have the form

$$
 \{6,7,8,i,j,s\},\quad
 10\le i\le18,\quad 28\le j\le34,\quad
 (i,j)\ne(18,28),\quad s\ge1279366 .
$$

Indeed the last row removes exactly the single choice $(18,28)$ from these two intervals. There are $9\cdot7-1=62$ choices per fixed long length. In particular $\{6,7,8,10,28,1279366\}$ is a minimum list, simultaneous in both senses and with the least possible largest length.
