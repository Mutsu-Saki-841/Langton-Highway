# Recovering a translated patch from its defect counts

A defect count usually loses spatial information. In the square census, a sufficiently high five-bit count leaves very few possible initial states. One other count almost always distinguishes them. Below we classify the exceptions at **every** window length, with both the cost and the length allowed to vary.

The companion [high-cost inventory](HIGH.md) treats recovery from the entire read word or from the onset together with more window counts. It also sharpens the thresholds when restricted to finite fibres. The [common-maximizer note](ALL-LENGTHS.md) extends the first 17 ranks below the general inverse threshold.

The finite input is the exact-cost census in [THEOREM.md](THEOREM.md). The infinite input is the [strip calculation](../strips/STRIPS.md), especially its equations (3) and (4). The scope is every nonempty finite set of black cells whose horizontal and vertical spans are at most three. The ant starts at the origin facing north, turns right on white and left on black, flips the cell and steps. Coordinates increase eastward and northward. Each set is specified once by its normalized hexadecimal mask and its anchor. Bit $x+4y$ places a black cell at the anchor plus $(x,y)$, and the mask has minimum $x$ and minimum $y$ both zero. Orientations are distinct.

Let $W$ be the 104 reads of the blank path starting at time 9977. Let $E$ be the least time from which the reads forever follow some phase of $W^\infty$. Let $N_r$ count all starting positions of length $r$ words absent from $W^\infty$, with overlaps. In this note $b$ is **exactly** $N_5$. Write $F_b$ for the set of such initial placements.

## Statement

**Theorem 1.** Every nonnegative integer occurs as $N_5$. Exactly 3,158 costs have infinite fibres. The first is 199 and the last is 8011. For $b\ge8631$,

$$
 |F_b|=17+\mathbf1_{\{b\bmod63\in D\}},\qquad
 D=\{0,12,16,23,26,33,36,37,38,54\}.
$$

The least eventual period is 63 and the least starting cost is 8631. Each of these placements has a different mask. More generally, for $b\ge8012$ add one extra placement at precisely the five costs $8110,8147,8315,8605,8630$. Thus 8605 is the only cost in this range with 19 possibilities.

**Theorem 2.** Fix $b\ge8012$. For every integer $r\ge6$, the value of $N_r$ separates the elements of $F_b$, except for the two cases below. Each listed case has exactly one indistinguishable pair.

| Window length | First placement | Second placement | Shared value of $N_r$ |
|---|---|---|---:|
| $11$ | `0x1CE8` at $(451-2b,482-2b)$ | `0x1CFB` at the same anchor | $58b-7596$ |
| $104b-47114$ | `0x1176` at $(890-2b,917-2b)$ | `0xEFFC` at $(866-2b,886-2b)$ | $220b-79645$ |

Consequently **any two distinct lengths** $r,s\ge6$ suffice. The triple $(N_5,N_r,N_s)$ uniquely determines the mask and anchor for $N_5\ge8012$. This common threshold is least possible. At cost 8011, even an arbitrarily large *fixed finite list* of defect counts leaves infinitely many placements indistinguishable.

For one fixed additional length $r\ge6$, the least cost above which $(N_5,N_r)$ is injective, including that cost, is

$$
 I_r=
 \begin{cases}
 \text{nonexistent},&r=11,\\
 (r+47114)/104+1,&r\ge786134,\ r\equiv102\pmod{104},\\
 8012,&\text{otherwise}.
 \end{cases}
$$

In particular there is no single cost threshold that works with just one additional count for every possible long window, even after discarding length 11.

**Full ranking at exact cost.** More is true. For $b\ge8012$ the first 17 places in descending order of $N_r$ always go to the 17 short rays, one placement per mask. At length 15 their order in hexadecimal is

```text
453A 1437 1CE8 1CFB F273 9606 96CE 9602 9603 738C 639C A3C8 1176 EFFC E8C1 7DEF 6E3E
```

The following independent modifications give the entire ordering at all other lengths $r\ge6$.

* Swap positions 3 and 4 when $6\le r\le10$. They tie at $r=11$.
* Swap positions 6 and 7 when $9\le r\le14$.
* Positions 13 and 14 tie at $r=104b-47114$. Swap them at all larger lengths.

Only $b=8605$ has both a long placement and an isolated point after these 17. The isolated point is ahead by 353 at length 6. The long placement leads it at all larger lengths. For $E$ use the order after the last swap, as every count eventually equals $E$ on each of these finite fibres.

It follows that at **exact** cost $b\ge8012$ the placement `0x453A` at $(425-2b,454-2b)$ and the placement `0x1437` at $(437-2b,463-2b)$ are respectively the unique first and second for $E$ and every $N_r$, $r\ge6$. The first-place margin is at least 3, with equality at $r=6$. The joint threshold 8012 cannot be lowered, even if one omits $E$ and still requires an optimizer common to all window lengths. A constraint $N_5\le B$ keeps all earlier fibres, so the exact-cost conclusion concerns a different optimization problem.

**Theorem 3.** The pair $(N_5,E)$ uniquely determines the placement whenever $N_5\ge6623$. The bound is sharp. This holds even at costs 7172 and 8011 where $F_b$ itself is infinite.

## Proof of Theorem 1

The census partitions placements into isolated active points, ordinary rays, positive rays, and inactive placements with the blank read word. Let $p_b,o_b$ count isolated points and ordinary ray bases of cost $b$. Every ordinary ray preserves $N_5$ for all its levels. Inactive placements have cost 199, already represented by 9,713 ordinary rays. Each positive ray has a base cost $f_i$ and step $a_i>0$ and contributes exactly one placement whenever $b\ge f_i$ and $a_i\mid b-f_i$. Thus the fibre is infinite exactly when $o_b>0$. For every other cost,

$$
 |F_b|=p_b+\sum_i \mathbf1_{\{b\ge f_i,\ a_i\mid b-f_i\}} .
$$

The full finite histogram is [counts.csv.gz](data/counts.csv.gz). It gives $p_b>0$ for every $0\le b<285$. The positive ray of `0x453A` realizes all costs from 285 onward. There are 409 placements at cost zero and 48,515,337 of cost at most 198. The exact and cumulative counts through the first periodic cost are given in [fibres.csv.gz](data/fibres.csv.gz).

Every one of the 17 short rays has step 1 and a different mask. Each of the ten long rays has mask `0x4238` and step 63. Their base costs have distinct residues, exactly $D$. The long ray indexed by 7 uses its certified base one insertion beyond its first geometric representative. Its earlier exceptional point is included among the isolated placements. All positive base costs are at most 3992. The complete isolated list above 8011 is

| $b$ | Mask | Anchor | $E$ | $N_{104}$ |
|---:|---|---|---:|---:|
| 8110 | `0xC473` | $(-75,-55)$ | 296191 | 291053 |
| 8147 | `0x8AFF` | $(-33,-5)$ | 287142 | 286057 |
| 8315 | `0x6F7C` | $(-80,-63)$ | 304348 | 299071 |
| 8605 | `0xB2F3` | $(-92,-75)$ | 320197 | 313259 |
| 8630 | `0x0CA3` | $(20,-5)$ | 300655 | 300655 |

Only 8605 has residue in $D$. These statements give both counting formulas. Any eventual period $p$ must preserve the subset $D$ by translation modulo 63. Every orbit of this translation has size $63/\gcd(63,p)$, which must divide both 63 and $|D|=10$. It equals 1. Hence every eventual period is a multiple of 63. At $b=8630\equiv62\bmod63$ the additional isolated point gives 18 placements, while the entire subsequent residue class has 17. This proves the least starting cost as well.

## Proof of Theorem 2

At high cost the above classification reduces the inverse problem to 17 short rays, at most one long placement and at most one isolated placement. Their root profiles are in [inverse-bases.csv](data/inverse-bases.csv). Every root has been replayed independently through its permanent 104-bit tile. A forward and a reverse computation of the finite maximal matching intervals produce identical counts for $5\le r\le104$ and identical lists of all finite maximal lengths at least 104.

### Lengths 6 through 104

Write $v_r,g_r$ for the short and long increments of $N_r$ from the [coefficient table](../strips/budget-coefficients.csv). At a short root $i$, write $P_i(r)$ for its count and $f_i$ for its cost. Its value on $F_b$ is

$$
 v_r b+c_i(r),\qquad c_i(r)=P_i(r)-v_r f_i.
$$

For each of 99 lengths, sorting 17 intercepts yields only one tie. At $r=11$ both `0x1CE8` and `0x1CFB` start at $(-147,-116)$, have $f_i=299$ and $P_i(11)=9746$, and share increment $v_{11}=58$. This gives the first line of the theorem.

A long root $j$ of cost $f'_j$ has value $P'_j(r)+g_r(b-f'_j)/63$ whenever it occurs. Since $g_r<63v_r$, its difference from $v_r b$ never exceeds $P'_j(r)-v_r f'_j$. The finite comparison gives

$$
 \min_{6\le r\le104}\left(\min_i c_i(r)-\max_j\{P'_j(r)-v_r f'_j\}\right)=4811,
$$

attained at length 6. Thus every short value exceeds every feasible long value. The least margin of any short value over an isolated point of equal cost is 21436 at $(b,r)=(8110,6)$. At cost 8605 the isolated point exceeds the long value only for $r=6$. Sorting the short intercepts at every length gives exactly the first two modifications of the displayed order. The smallest difference between the first two values is 3 at length 6. The program performs these comparisons using integers, testing divisibility before evaluating a long root.

### All lengths at least 104

For short root $i$ let $e_i$ be its onset and $L_i$ the length of its sole finite maximal standard interval of length at least 104. Put

$$
 u_i=e_i-220f_i,\qquad c_i=e_i-L_i-1-116f_i .
$$

The strip formula gives
```math
 N_r(i,b)=\min(220b+u_i,\ 116b+r+c_i)
         =220b+\min(u_i,x+c_i),\qquad x=r-104b.
```

The [17 pairs of intercepts](../strips/short-roots.csv) are strictly ordered in each column. A pair ordered in the same direction in both columns stays strictly ordered under the minimum. Among the 136 pairs of rows there is precisely one reversal.

| Mask | $u_i$ | $c_i$ | Corner $u_i-c_i$ |
|---|---:|---:|---:|
| `0x1176` | $-79645$ | $-32353$ | $-47292$ |
| `0xEFFC` | $-78541$ | $-32531$ | $-46010$ |

The first curve becomes constant earlier. Its horizontal part meets the rising part of the second at $x=-79645+32531=-47114$, strictly between the two corners. This gives the second line of the theorem.

The descending order of the $c_i$ is the displayed order at length 15. The order of the $u_i$ differs only by the third swap. The first two masks differ by 1096 in the $u_i$ column and by 502 in the $c_i$ column. Their gap under the minimum is therefore at least 502 for $r\ge104$.

Every long placement obeys the root-onset bound

$$
 N_r\le E\le (6912b-9606024)/63 .
$$

All short counts are at least $\min(220b-164921,\ 116b+104-69823)$. This lower bound exceeds the long upper bound at $b=8012$, and both lower-bound slopes exceed $6912/63$. It also exceeds the largest isolated onset 320197. Only $b=8605$ admits both an isolated and a long placement. The long root of cost 2998 is advanced 89 times there and already has $N_{104}=363088>320197$. The counts are nondecreasing with length because any longer extension of an illegal word remains illegal. This excludes the last possible pair.

### Sharpness at 8011

The ordinary root `0x8FB5` at $(-143,-120)$ has $N_5=8011$, $E=303350$, and matching cuts at heights 22 and 26. There are 81 crossings per cut, 312 departures inside the strip before onset and three excursion cycles. Each cycle reads a cyclic phase of $W$ in 104 steps. The [excursion formula](../../paper/langton.tex) gives zero increment for any fixed $N_r$ once the number $n$ of inserted copies satisfies $n+1\ge2\lceil(r-1)/4\rceil$. For a fixed finite collection of lengths one can take the largest of these bounds. Every further anchor $(-143-2n,-120-2n)$ is then indistinguishable by that entire collection. This proves sharpness at 8012. The other stated single-length thresholds follow from the unique diagonal collision and the persistent length-11 pair.

For the simultaneous extremum, this same ray has $E=303350+312n$. Given any proposed common optimizer in $F_{8011}$, choose a point on the ray with larger $E$. A sufficiently long window makes both counts equal their respective onsets. Indeed a legal word of length at least $E+104$ beginning before $E$ would identify a phase agreeing with a full permanent period and would extend the permanent tail backwards. Thus one of the objectives defeats the proposed optimizer.

### The exact change of optimizer on the last infinite fibre

One can determine the first loss at cost 8011. Put

$$
 X=(\texttt{0x453A},(-15597,-15568)),\qquad
 O_n=(\texttt{0x8FB5},(-143-2n,-120-2n)).
$$

* For $6\le r<314866$ the unique maximizer is $X$.
* At $r=314866$ the value is 1229653. The maximizers are $X$ and every $O_n$ for $n\ge2974$.
* For $r>314866$ the value is $285055+3r$. The maximizers are precisely $O_n$ for $n\ge\lceil(r-5672)/104\rceil$.

The proof uses the four finite maximal matches of length at least 104 on $O_n$. Their lengths are $6390+104n$, $5671+104n$, $6231+104n$ and 334. The checker reconstructs the three lifted cycles, verifies distinct ownership of the first three intervals and fixed intervening words, and checks the lengths for $0\le n\le6$. Each cycle has span 2. With $n=5$ there are already four full turns of each standard core. Inserting a full turn inside each core extends its match by 104, preserving both endpoints and the other gaps by the ordered-strip argument of [STRIPS.md](../strips/STRIPS.md). A match crossing an insertion is part of the owning interval because a 20-bit overlap forces its phase. This proves the lengths inductively.

Write $D_0=\{6390,5671,6231\}$. At $r\ge104$ the counts on this ordinary family are

$$
 N_r(O_n)=303350+312n-(335-r)_+
     -\sum_{\ell\in D_0}(\ell+104n-r+1)_+ .
$$

Replacing each term in the sum by its argument gives the upper bound $285055+3r-(335-r)_+$. Equality holds exactly when all three arguments are nonnegative, which gives the stated threshold on $n$. Meanwhile $N_r(X)=\min(1724767,914787+r)$ for these lengths. The lines meet before the short placement saturates, at $r=314866$. The ordinary envelope rises faster on both sides of the crossing.

There are eight additional isolated placements at cost 8011, all with $E\le303038$. No long placement occurs. The short comparison above still holds at this cost. For $6\le r\le10$ the [budget theorem](THEOREM.md) already gives the unique winner. For $11\le r<104$ use $N_{11}(X)=457440$, $N_{104}(O_n)=285136$ and the isolated onset bound. This completes the classification at the boundary. The standalone script directly tests $X$ against $O_{2974}$ at lengths 314865, 314866 and 314867.

## Proof of Theorem 3

At costs $b\ge6622$ the primary reduction happens to retain **every** isolated point and ordinary root. This can be checked by comparing its group sizes against the independently accumulated exact-cost histogram. There are 99 isolated points and three ordinary roots, one at each of 6622, 7172 and 8011. For each $6622\le b\le8630$ take the isolated placements at $b$ and the unique feasible level of every positive ray that reaches this cost. Their onset values are pairwise distinct. If an ordinary root is present, its possible onsets form $e_0+d\mathbb N_0$. A finite onset $e$ meets this progression precisely when $e\ge e_0$ and $d\mid e-e_0$.

These integer comparisons give one equality. The `0xE8C1` short root at level 6023 and the `0x9387` ordinary root at level 10762 both have $(N_5,E)=(6622,1361055)$. Their anchors are $(-12190,-12167)$ and $(-21668,-21642)$ respectively. For $b>8630$ only positive rays remain. The 17 short intercepts $u_i$ are pairwise distinct, and their minimum $-164921$ gives $220b-164921>(6912b-9606024)/63$. The latter bounds the only possible long onset. This proves the exact threshold.

## Verification and decoding

Run from the `langton-three` project root with Python 3.10 or newer.

```sh
python -B advance/budget/direct.py
python -B advance/budget/inverse.py --replay
python -B advance/budget/inverse.py --threshold 786134 --decode 8012 786134 1682995
python -B advance/budget/inverse.py --decode 8012 11 457100 --also 6 55476
python -B advance/budget/inverse.py --decode-e 6622 1361055
```

The standalone [direct witness script](direct.py) simulates the first diagonal pair from time zero. It tests every cyclic phase of each 786134-bit and 786135-bit word using exact overlapping substring searches in the full read histories, with the certified tails appended. Both counts at the first length are 1682995. At the next length the counts are 1682995 and 1682996. This script also replays the equal-onset example and the length-11 pair. It uses no imported code or external data.

The first decoding command lists both placements at the first diagonal collision. The next resolves a length-11 tie by adding length 6. The last displays the two onset witnesses at the lower boundary. The decoder accepts arbitrarily large integer inputs within the host Python runtime's conversion limits and tests at most 19 placements for any $b\ge8012$.

The arithmetic checks use [inverse-summary.json](data/inverse-summary.json). The `--replay` option rebuilds all 32 profiles and verifies the three ordinary cycles at cost 8011. It uses the direct Python trajectory routine and two length observers. In the backward observer a legal 20-bit word fixes a phase, as all 104 cyclic words of that length are distinct. The legal prefix length extends beyond 20 exactly when the next phase advances by one. A separate prefix table handles shorter words. Summing the starts with legal prefix shorter than $r$ gives $N_r$. For verification of insertion at every level, run `python -B advance/strips/check_strips.py`. For the underlying global exclusion and histogram, follow the [two full replays](README.md).
