# Sharp five-window budgets in the square census

This note solves the two budget problems for window lengths 6 through 10. It also determines the onset bounds and eventual runners-up. The [inverse problem](INVERSE.md) treats exact high costs at every window length. The [common-maximizer theorem](ALL-LENGTHS.md) addresses all lengths simultaneously. The [reproduction guide](README.md) distinguishes the finite arithmetic checks from the full trajectory audits.

## Domain and notation

The ant starts at $(0,0)$ facing north. It turns right on white and left on black, flips its current cell and moves one unit. Positive coordinates point east and north. A normalized nonempty mask has bit $x+4y$ for a black cell at $(x,y)$, where $0\le x,y\le3$. It meets both coordinate axes. For anchor $a\in\mathbb Z^2$ the initial black cells are precisely the mask cells translated by $a$. The anchor itself can be white. There are 57,856 masks. Distinct orientations and distinct translated sets count separately. **There is no radius constraint.**

Let $W$ be the 104 reads on the blank grid starting at time 9977, and $w$ the read sequence of a placement. The onset $E$ is the least time from which $w$ follows a cyclic phase of $W^\infty$ forever. Write

$$
 N_r=\#\{i\ge0:w[i,i+r)\text{ is absent from }W^\infty\}.
$$

Overlaps count. For integers $B,b\ge0$ define

$$
 M_r(B)=\max_{N_5\le B}N_r,\qquad M_r^{=}(b)=\max_{N_5=b}N_r.
$$

These are different constraints. Every nonnegative integer is attainable as $N_5$ by [Theorem 1 of the inverse note](INVERSE.md). Thus $M_5(B)=B$. Every word of length at most four belongs to the cyclic dictionary.

## Sharp threshold theorem

For each row in the table, $M_r(B)=v_rB+C_r$ for every $B\ge T_r$, and $M_r^{=}(b)=v_rb+C_r$ for every $b\ge T_r^{=}$. At these costs the unique optimizer in the corresponding problem is

$$
 X_b=\bigl(\texttt{0x453A},\ (425-2b,454-2b)\bigr).
$$

Use $b=B$ for the at-most problem. The thresholds in both columns are the least possible for value equality alone and for equality with the stated unique optimizer. The constants $K_r$ in the last column are for a separate inequality valid at **all** costs.

| $r$ | $v_r$ | $C_r$ | $T_r$ | $T_r^{=}$ | $M_r(0)$ | $M_r(T_r)$ | $K_r$ |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 7 | −586 | 285 | 285 | 17 | 1409 | 33 |
| 7 | 16 | −1671 | 282 | 280 | 51 | 2841 | 74 |
| 8 | 24 | −2208 | 300 | 299 | 93 | 4992 | 173 |
| 9 | 36 | −3841 | 284 | 280 | 140 | 6383 | 221 |
| 10 | 47 | −5463 | 281 | 280 | 182 | 7744 | 258 |

In particular the **simultaneous** at-most threshold is 300. At $B=299$ the five objectives have no common optimizer. For exact costs the corresponding threshold is 299, with no common optimizer at $b=298$. For example the ten-window formula $47B-5463$ is already permanently exact at $B=281$. Using just the largest ten-window score among all finite representatives would have given the sufficient bound 3814.

The last obstruction for each at-most threshold is explicit. The fifth column shows what extrapolation of the final line would predict.

| $r$ | $B=T_r-1$ | Actual $N_5$ used | $M_r(B)$ | $v_rB+C_r$ | Unique maximizing mask and anchor |
|---:|---:|---:|---:|---:|---|
| 6 | 284 | 284 | 1404 | 1402 | `0x0458` at $(7,-10)$ |
| 7 | 281 | 279 | 2829 | 2825 | `0xBD9F` at $(-11,6)$ |
| 8 | 299 | 298 | 4974 | 4968 | `0x9925` at $(12,5)$ |
| 9 | 283 | 279 | 6382 | 6347 | `0xBD9F` at $(-11,6)$ |
| 10 | 280 | 279 | 7701 | 7697 | `0xBD9F` at $(-11,6)$ |

The same three placements obstruct the exact-cost thresholds at their actual costs. At $b=279$ the single placement `0xBD9F` has $E=16148$ and

$$
 (N_5,N_6,N_7,N_8,N_9,N_{10})=(279,1395,2829,4766,6382,7701).
$$

At budget 280 it is still the ten-window maximizer. Requiring that the last unit be spent would reduce the ten-window optimum by four.

### Global inequalities and equality cases

Every placement satisfies $N_r\le v_rN_5+K_r$. The slope $v_r$ is the least real slope allowing a finite additive constant. At that slope the constant $K_r$ is least possible. All equality cases are

| Lengths | Mask | Anchor | $N_5$ | $E$ |
|---|---|---|---:|---:|
| 6 | `0xF523` | $(-5,-2)$ | 6 | 1277 |
| 7 | `0xB2BD` | $(3,-4)$ | 3 | 1083 |
| 7, 8, 9, 10 | `0xBEB9` | $(3,-4)$ | 3 | 1079 |

The placement in the last row has $(N_6,N_7,N_8,N_9,N_{10})=(52,122,245,329,399)$.

### The finite frontier

[frontier.csv](data/frontier.csv) lists every budget from zero through the first permanent value in each length, including plateaus. [winners.csv](data/winners.csv) lists **all** maximizing placements at those budgets, even a placement that uses less than the available budget. Beyond that inclusive endpoint there is only $X_B$. None of the maximizing classes is infinite. The two files contain 1,437 budget rows and 1,533 optimizer rows covering 396 distinct placements.

The Pareto convention minimizes $N_5$ and maximizes $N_r$. A pair is on the frontier exactly when it is $(B,M_r(B))$ and the value strictly exceeds all earlier maxima, including the first feasible value at zero. The column `strict_record` marks these points. Every later affine-tail budget also sets a record. Ties are retained as distinct placements.

| $r$ | Records through $T_r$ | Largest number of co-winners | Budgets with $M_r(B)>M_r^{=}(B)$ | Largest difference | Budget attaining it | Most unused units among optimizers |
|---:|---:|---:|---:|---:|---:|---:|
| 6 | 151 | 8 | 125 | 36 | 208 | 8 |
| 7 | 144 | 4 | 133 | 82 | 233 | 10 |
| 8 | 117 | 3 | 184 | 198 | 112 | 11 |
| 9 | 121 | 2 | 162 | 293 | 241 | 11 |
| 10 | 126 | 2 | 154 | 311 | 241 | 12 |

At zero cost the full square has 409 placements. Two of them realize all five maxima between them. `0x1955` at $(-7,-7)$ gives $(17,51,89,140,182)$ and `0xCDE8` at $(-5,-6)$ gives $(17,48,93,127,164)$. This produces a genuine tie at length 6. At $B=248$ there are eight distinct length-6 optimizers with value 1218.

The exact-cost tables [exact-winners.csv](data/exact-winners.csv), [exact-comparison.csv](data/exact-comparison.csv) and [exact-laws.json](data/exact-laws.json) give the corresponding complete finite data. In the comparison file the penalty is the drop in the optimum incurred by requiring $N_5=B$.

### An early common winner need not persist

Intersecting the five maximizing sets at each budget gives [common-winners.csv](data/common-winners.csv). Before the permanent joint threshold there are 44 at-most budgets and 54 exact costs with a common maximizer. The earliest is 12 under either convention. In the at-most problem $X_{295}$ wins all five objectives. No common winner exists at any of 296, 297, 298 or 299.

There is just one at-most budget where two distinct placements both maximize all five counts. At $B=103$ the masks `0x5D73` and `0xDD73` at $(2,6)$ have the same whole infinite read word. Their counts are $(103,576,1185,1977,2647,3220)$ and $E=7407$. They differ at a single cell that the trajectory never visits. A visit would change the read at the first such time. Under the exact-cost constraint there is one additional common tie at $b=26$ between `0x21CA` and `0x61CA` at $(15,5)$ with $E=2968$. The [direct replay](direct.py) checks both complete-word equalities by comparing the prefixes and certified infinite phases.

### Eventual second place

Once $X_B$ is the unique winner, remove only that placement and maximize again. Define

$$
 U_B=(\texttt{0x1437},(437-2B,463-2B)).
$$

The following are the permanent second places in the **at-most** problem. The last column is the least budget from which the indicated gap and identity both persist.

| $r$ | Unique second place | Gap below $M_r(B)$ | First permanent budget |
|---:|:---:|---:|---:|
| 6 | $U_B$ | 3 | 285 |
| 7 | $U_B$ | 15 | 283 |
| 8 | $U_B$ | 11 | 300 |
| 9 | $X_{B-1}$ | 36 | 285 |
| 10 | $X_{B-1}$ | 47 | 282 |

Here the starting budget is minimized over tails on which the stated first and second places both hold. Three exceptional rows intervene between stabilization of first and second place. At $(r,B)=(7,282),(9,284),(10,281)$ the runner-up is `0xBD9F` at $(-11,6)$, with gaps 12, 1 and 43 respectively. Every second place in these rows is unique.

### Bounds for the onset

Write $H(B)=\sup_{N_5\le B}E$ and $H^{=}(b)=\sup_{N_5=b}E$. Then $H(B)$ is finite exactly up to $B=198$. Its final finite value is 12065. The unique maximizing placement there is `0x1413` at $(0,16)$ with $N_5=194$. The [finite frontier](data/onset-frontier.csv) has 91 strict records, including the initial one, and retains all ties.

Exactly 3,158 values of $b$ give $H^{=}(b)=+\infty$, the first at 199 and the last at 8011. From $b=8012$ onward the exact maximum is $220b-37653$, with unique winner $X_b$. In fact, as proved in the [common-maximizer theorem](ALL-LENGTHS.md), the same formula already holds at every finite fibre above 198.

## Proof

### 1. The infinite domain

We use the active-set construction, strip insertion lemma and excursion theorem of the [main paper](../../paper/langton.tex). Before the first initially black cell is reached, the ant follows its blank path. If the translated mask never meets that path, its entire read sequence is the blank word. Otherwise its anchor is the difference of a blank-path site and a mask site. The blank read sites consist of a finite transient and 104 sites repeated by $(-2,-2)$. Deduplicating these differences and separating them at minimum height $h(x,y)=-x-y$ equal to 256 gives the finite near set and disjoint far rays. Failed early strip tests on a ray contribute isolated prefix points.

A successful strip has cuts at heights $c$ and $c+4k$, with matching ordered crossing logs, terminal phase and recent nine-bit histories. The last discrepancy before the permanent tail lies outside the strip. Inserting the strip translates the anchor by $(-2k,-2k)$. The original exterior read histories are preserved. Each extra strip contributes its pre-onset departures to $E$ and its illegal windows ending in the strip to $N_5,\ldots,N_{10}$. Matching histories handle windows crossing a seam. Consequently each branch has exactly affine costs from its certified base onward. Here are the classes used in this computation.

| Type | Description | Bases or points | $k$ | Step of $E$ | Step of $(N_5,\ldots,N_{10})$ |
|---|---|---:|---:|---:|---|
| P | Isolated active placements | 210,203,700 | 0 | 0 | $(0,0,0,0,0,0)$ |
| O | Ordinary rays | 1,832,942 | 1 | $104p$, $1\le p\le6$ | $(0,0,0,0,0,0)$ |
| V | Short positive rays | 17 | 1 | 220 | $(1,7,16,24,36,47)$ |
| G | Long positive rays | 10 | 10 | 6912 | $(63,250,521,817,1096,1324)$ |
| I | Inactive placements | One read-word class | | | Blank word |

Class P comprises 210,200,761 near points and 2,939 far prefixes. The 212,036,669 active representatives are counted once each. The long orbit of `0x4238` is subdivided into ten residue classes. Its exceptional early point on residue 7 is in P. The blank class has $E=9977$, $N_5=199$ and $N_{10}=4542$. Its entire vector is computed directly from the blank word.

### 2. A lossless reduction

For each exact cost $b$, independently in P and O, retain the union of the five sets of maximizers of $N_r$, $6\le r\le10$. Each set includes every tie. A discarded placement is strictly beaten in each coordinate by a retained one at the same cost in the same class. An O root represents its whole ray for these six windows. Keep all 27 positive rays and add the inactive class separately. The compact certificate consists of 22,217 P records, 4,788 O records and 27 positive roots. The full histogram has 5,139 occupied cost bins of finite representatives.

The first program takes the union of local maximizing sets across workers and units, followed by a fresh reduction. A global winner at its cost cannot lose in its own local subset. The second program treats the compact list as a proposed upper bound in every class, cost and length. It replays the representatives from zero, rejects any point above its bound and requires every equality to be present with the correct placement and counts. Conversely every listed representative has to be reached in at least one equality or as a positive root. This also tests completeness of all ties. The solver and independent verifier use separate optimization algorithms after this reduction.

### 3. Positive rays and the tail

A positive root $i$ of cost $f_i$, count $P_i(r)$ and step vector $(a_i,g_i)$ in $(N_5,N_r)$ contributes the candidate

$$
 P_i(r)+g_i\left\lfloor\frac{B-f_i}{a_i}\right\rfloor
$$

when $B\ge f_i$. For exact cost one also needs $a_i\mid B-f_i$. Earlier feasible levels are worse at a fixed length. The highest short intercept $P_i(r)-v_rf_i$ is always attained uniquely by `0x453A` at $(-145,-116)$. This root has $N_5=285$ and $E=25047$. Its level $B-285$ is $X_B$, with $N_5=B$ and $E=220B-37653$. The second short intercept belongs to `0x1437`. Every long root has lower intercept and $g_i<63v_r$. The comparison is therefore strict on every later admissible level.

| $r$ | Best short intercept | Next short | Largest long initial intercept | Largest finite representative score | Elementary sufficient budget |
|---:|---:|---:|---:|---:|---:|
| 6 | −586 | −589 | −7532 | 34715 | 5044 |
| 7 | −1671 | −1686 | −20584 | 67408 | 4318 |
| 8 | −2208 | −2219 | −28460 | 109416 | 4652 |
| 9 | −3841 | −3895 | −48108 | 145469 | 4148 |
| 10 | −5463 | −5566 | −67472 | 173750 | 3814 |

If $P$ is the finite representative maximum in the table, then $B\ge\max(285,\lfloor(P-C_r)/v_r\rfloor+1)$ is sufficient to beat every fixed point. This proves the affine law beyond the finite search. The candidate $X_b$ at $280\le b<285$ is checked directly in P. Extending a ray formula backwards without such checks could give a false threshold.

### 4. Minimal thresholds and additive constants

The budget solver sweeps the fixed costs and positive levels in increasing order up through the sufficient bound. It checks the result again with a per-competitor interval argument. A fixed score $q$ at cost $b$ can meet or exceed the affine proposal precisely for integer budgets in

$$
 [\,b,\ \lfloor(q-C_r)/v_r\rfloor\,].
$$

For strict excess replace $q$ by $q-1$. Exclude an early realization $X_b$ itself from the competing ties. After discarding empty intervals the largest right endpoints in both checks are $284,281,299,283,280$. At one higher budget the winner exists and all later competitors lose. The direct exact-cost check compares the bins without carrying a prefix maximum. It then takes prefix maxima and verifies every co-winner against the first calculation. The explicit obstructions above prove sharpness. At the last simultaneous obstruction, the length-8 optimizer differs from each of the other four unique optimizers.

On a positive branch $N_r-v_rN_5$ has step zero for V and a strictly negative step for G. The global constant is therefore the largest residual among fixed points and positive roots. The equality cases follow by retaining all maximizers in each exact-cost bin. Any real slope below $v_r$ makes the residual unbounded on $X_b$ as $b$ tends to infinity.

### 5. Second places and onset

Among positive rays, the best alternative to $X_B$ is either its preceding level or the highest feasible level of another ray. At $B\ge290$ the gap contributed by those two options is

$$
 \min\{v_r,\ C_r-(N_r(U_{290})-290v_r)\}.
$$

The first term is the one-step loss on $X$. The second is the gap to the best other short branch. The intercept comparison shows strict dominance over every remaining branch, at its first feasible cost and thereafter. Fixed representatives eventually fall below this second line by the same argument used for the first.

Below that elementary bound a finite sweep suffices. At a budget $B$ the fixed candidates of cost $b<B$ retain their original cap. For $b=B<285$ the first place can itself be an isolated point. To avoid losing its best alternative, the second full replay collects the exact-cost maximum and multiplicity after removing the coordinate $X_b$ from the isolated list. For $B\ge285$, $X_B$ is on a positive ray so this removal is unnecessary. This also verifies all occurrences of $U_B$ before its certified root at 290 from actual trajectories. The [alternate caps](data/alternates.csv), [transitions](data/stability.csv) and [summary](data/stability.json) give the finite checks. The last exception in each applicable row proves sharpness.

An ordinary ray keeps its five-window count while its onset increases by $104p$ per level. This proves unboundedness at every cost carrying one. The inactive class occurs only at cost 199, already covered by such rays. Every other exact cost admits only isolated points and at most one level of each positive ray. The second full replay records all co-winners for the onset in each of the isolated and ray-root groups. Taking a prefix maximum gives the low at-most values. For exact costs, test every feasible positive level by the divisibility rule of Section 3. Above the last isolated cost 8630 only positive rays remain. Their onset intercepts satisfy $E_i-220f_i<-37653$ except on $X$, and each step in the onset is at most 220 times the step in cost. This proves the tail and reduces sharpness to the finite sweep.

The [onset bins](data/onset-bins.csv.gz) use group `E` for isolated points and group `A` for the finite bases of all rays. The [exact table](data/onset-exact.csv.gz) includes one canonical representative for each of those groups and their union, distinguishing `base_E` from `actual_E`. The latter considers every level, with `inf` denoting unboundedness. An ordinary root and its step are provided in that case.

## What the reduction records

* [representatives.csv.gz](data/representatives.csv.gz) uses decimal masks. Coordinates `x,y` are the base anchor, `E,N5,...,N10` the base values, `k` the stride in units of $(-2,-2)$, `delay` the onset step, and `d5,...,d10` the six steps. A zero stride indicates an isolated point.
* [ray-counts.csv.gz](data/ray-counts.csv.gz) adds `N5,...,N9` in the original order of all `4x4` rows of [branches.csv.gz](../../data/branches.csv.gz). The existing field `D` supplies $N_{10}$. Join by row after filtering the group. [reduction.json](data/reduction.json) supplies order-sensitive hashes of the uncompressed square rows without the group prefix or header and of the full uncompressed sidecar including its header.
* [counts.csv.gz](data/counts.csv.gz) gives the exact-cost frequency of P, O and positive bases. The inactive class is handled separately. The implied count of all placements on a fibre is in [fibres.csv.gz](data/fibres.csv.gz).
* [laws.csv](data/laws.csv) and [thresholds.json](data/thresholds.json) record the slopes, constants, sharp thresholds and obstruction witnesses. The published budget tables use hexadecimal masks.
* The total replay length is 3,404,660,693,189 updates, counted as the sum of $S+104$ for the first certified aligned block starting at $S$. Restoring blank first-contact states in the first run reduces the simulation work to 1,451,581,010,124 updates. These totals exclude the separate strip-history scans.
