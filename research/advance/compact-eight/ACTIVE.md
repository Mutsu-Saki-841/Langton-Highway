# Bounded active support up to 61 and a reduction to translating periods

Use the conventions and word $W$ in [escape.py](escape.py). A word is eight-legal if every factor of length eight occurs in $W^\infty$. A standard tail is an exact cyclic phase of $W^\infty$ forever. At time $t$ put
```math
\mu(t)=\#\{z:z\text{ is black at }t\text{ and is visited at some }j\ge t\}.
```
This is the minimum possible black support for the suffix starting at $t$. It can be much smaller than the total black population.

**Theorem.** For each integer $0\le M\le61$ the following are equivalent.

1. There is an infinite eight-legal trajectory from finite support with no standard tail, with $\mu(t)\le M$ for all sufficiently late $t$.
2. There is a nonstandard eight-legal periodic reading from finite support, with $\mu(t)\le M$ for all $t$. It has a period with nonzero displacement and unchanged heading.

The implication from 2 to 1 is immediate. The converse strengthens the range through 33 in [the earlier reduction](../eight-general/RECORDS.md). Its terminating decision procedure therefore applies up to 61, without a practical running-time claim. The reduction by itself leaves the periodic alternatives open. The [fresh-record theorem](FRONTIER.md) excludes them in a smaller range.

The proof through 43 needs only the previously verified perturbation of cost 11. The extra tests [turns.c](turns.c) and [reversals.py](reversals.py) cover the remaining range without assuming any limitation on return times.

## 1. Late defects at a minimal counterexample budget

Let $X_m$ be the space of one-sided physical eight-legal words with every suffix cost at most $m$. Negative budgets give the empty set. A cost is the number of distinct sites first read black. The set of those sites itself realises the word, by induction using alternating reads on each site. Failure of any of the defining conditions is witnessed by a finite prefix. Thus $X_m$ is closed, compact and invariant under the forward shift.

We use two consequences of convergence of distinct words of $X_m$. For each limit $v$ its cost is at most $m-1$. Indeed all its first black sites are exposed in some finite prefix. A first difference far beyond it is at an unvisited site, with predicted white and actual black. If $v$ has a standard tail, the stronger bound $m-11$ follows from [the remote perturbation lemma](../eight-general/README.md) or [its independent lower-bound check](../rank/audit/README.md). In applying this lemma, the common prefix is so long that its last seven standard periods have passed beyond all earlier nonperiodic sites. At late times $v$ needs no further first black sites. Any new deviation preserving eight-legality therefore requires at least eleven additional sites. These conclusions can be applied to any fixed suffix when the corresponding suffixes are still distinct, or have a subsequence of distinct words.

Suppose 1 holds and 2 fails for some budget at most 61. Choose the **least** budget $M$ for which this happens. Discard a finite prefix to obtain a nonstandard $w\in X_M$. Every word of $X_{M-1}$ has a standard tail, since there is no periodic counterexample at any smaller budget. A periodic physical reading indeed has nonzero translation over a heading-restoring period. Otherwise it would visit only finitely many sites. At a recurrent site maximising $x+y$, all sufficiently late entries and exits must be from and to smaller levels. Heading parity fixes the entering axis and hence the required turn, contradicting alternating colours. An eventually periodic nonstandard reading would itself give a periodic counterexample by discarding its transient. In particular, the shifts of $w$ are distinct.

Call a nonstandard 21-letter start a defect. There are infinitely many defects in $w$, because the 104 cyclic 20-letter factors are distinct. Take two-sided limits of $w$ centred at defect starts tending to infinity, using agreement on every fixed finite interval. Write $\mathcal D$ for this nonempty compact set. For any $v\in\mathcal D$ every fixed right suffix is a limit of distinct shifts of $w$. First its cost is at most $M-1$. Applying this to every right suffix shows that all of them belong to $X_{M-1}$ and hence have standard tails. Applying the stronger convergence bound now gives
```math
v_{[j,\infty)}\in X_{M-11}\quad\text{for all integers }j. \tag{1}
```

Let $C=W[64:]\ W^{20}$, where the phase index starts at zero. Direct replay gives cost 22. A two-sided word whose right suffixes are all in $X_m$, with $m<M$ and $m\le32$, must be completely standard. All its right suffixes eventually agree with $W$ and contain $C$. Compactness of $X_m$ gives a uniform distance to an occurrence of $C$, by taking a finite subcover of the corresponding open cylinders. Thus $C$ occurs arbitrarily far to the left. After such an occurrence the remaining ten units are insufficient to depart from the standard prediction, by the same remote perturbation lemma applied from the start of $C$. This proves the assertion, and already excludes $M\le43$ by (1).

Write $Y_m$ for the set of two-sided words whose every right suffix belongs to $X_m$. For $m<M$ and $m\le43$, the defect sets of words in $Y_m$ have uniformly bounded diameter. Each nonempty defect set has a last defect by eventual standardness on the right. If the diameters were unbounded, allowing also a set infinite on the left, recenter examples at defects with the last defect tending to $+\infty$. Extract a two-sided limit. At every fixed right cut the approximating suffixes have distinct last defect positions after passing to a subsequence. The limit belongs to $Y_{m-11}$ by the same charging argument. Since $m-11\le32$ it must be standard, contradicting its defect at zero.

## 2. Finite connections and their costs

Call a two-sided word with a nonempty finite defect set a connection. Here the words are physical and eight-legal at every finite scale. On either side of its defects it follows an exact standard ray, by uniqueness of the 20-letter phases. Continue its incoming ray by prediction. The first difference occurs at the last letter of the first defective 21-window. The position just before this differing letter is the centre. The incoming and outgoing rays each have one of four diagonal drift directions. A reversal has opposite incoming and outgoing directions.

Define $q$ as the number of sites first read black in the entire two-sided connection. Call these sites imports. Every site has only finitely many visits since both ends are translating rays. Every black read on the two-sided standard path has an earlier visit within 116 steps by [escape.py](escape.py). Therefore all imports occur from the first difference to at most 116 steps into the final standard ray. Start at a sufficiently early phase-64 cut on the incoming ray. Its 22 initial first black sites and the $q$ imports are distinct. At such an early start the cost is exactly $22+q$. For each non-imported black read between the first difference and the end of the first 116 standard outgoing steps, include at least one earlier visit to its site by taking this cut far enough back. Every later black read already has an earlier outgoing visit. On the incoming part itself the phase-64 cut gives exactly 22. The perturbation lemma gives $q\ge11$.

The following finite-test bounds are proved in Sections 5 and 6. Use a frame in which the incoming phase-zero boundary at or immediately before the first difference is at $(0,0)$ facing north. Write $f=-x+y$, $d=x+y$. The incoming band consists of the eleven transverse rows
```math
J=[-7,3].
```

* Every reversal has $q\ge15$.
* For a reversal with $q\le19$ the outgoing band is $J+\lambda$ with $\lambda$ even and $-20\le\lambda\le-12$. Let $I=[-7+\lambda,3]$ be the interval spanning the two bands.
* All sites of such a reversal lie within 2 transverse units of $I$. At least 14 of its imports lie inside $I$ at distance at least 2 from both endpoints.

### Charges for several connections

In a sequence of orbit segments, suppose a fixed number of consecutive groups of defects each form the fixed finite defect set of a connection and the intervening gaps tend to infinity. Assume the readings converge at each group to its connection, on every bounded interval, with the outer standard pieces also growing unboundedly. Take a subsequence fixing the finitely many orientations. Writing $P_i$ for the group centres, we then have
```math
P_{i+1}-P_i=n_i v_i+O(1),\qquad n_i\longrightarrow\infty,
```
where $v_i$ is the outgoing period displacement of connection $i$, also the incoming one of $i+1$. The path between centres stays at bounded distance from this straight segment. This follows from the finite 20-letter decoding between the fixed nonstandard pieces. The actual path need only agree with each connection in a sufficiently large fixed interval to account for its finite middle and all its imports.

Suppose each suffix of the path under consideration costs at most $m$. Cut at the start of $C$ immediately before the first connection, with its end at the incoming phase-zero boundary. In this suffix we count the 22 sites of $C$, the imports of the first connection and those of the second. The latter are far from the first bounded piece and were never visited on the entire predicted incoming ray of the second connection. Hence
```math
m\ \ge\ 22+q_1+q_2. \tag{2}
```

If the middle of three connections is not a reversal, the third imports are also fresh relative to this cut. Projection along $v_2$ puts the third centre an unbounded distance ahead of the first segment because $v_1\cdot v_2\ge0$. Thus
```math
m\ \ge\ 22+q_1+q_2+q_3. \tag{3}
```

If both inner connections of four are non-reversals, the same conclusion holds with all four costs. For the fourth imports it remains to check distance from the first segment. If $v_3\cdot v_1\ge0$ use projection along $v_3$. Otherwise $v_3=-v_1$ and $v_2$ is perpendicular to both. The second segment gives an unbounded separation along $v_2$. Consequently
```math
m\ \ge\ 22+q_1+q_2+q_3+q_4. \tag{4}
```

## 3. From late defects to successive reversals

**Finite left side.** Every member of $Y_{M-11}$ has only finitely many defects. It suffices to consider a word with infinitely many defects to the left. At any sequence of those defects tending to $-\infty$, pass to a centred limit. Every fixed right cut in the approximating words has last defect tending to $+\infty$. The limit therefore belongs to $Y_{M-22}$ by the convergence argument. Since $M-22\le39$, Section 1 gives a uniform diameter bound $K$ for the defects of all these limits.

Group consecutive defects whose gaps are at most $K+1$. Sufficiently far to the left each group has diameter at most $K$, since otherwise one finds two defects at a distance between $K+1$ and $2K+1$ by stopping at the first excess over $K$. This pair would persist in a centred limit. Inter-group separations tend to infinity by the same argument. Choose triples of consecutive groups tending to the left and take simultaneous centred limits. They satisfy the hypotheses of Section 2. The middle limit must be a reversal, since (3) would require $M-11\ge55$. We may take four groups so that the inner two are both reversals. But (2) on those two requires $M-11\ge52$, impossible for $M\le61$.

**Chains in the original word.** By (1) every member of $\mathcal D$ is now a connection. We need no uniform bound on their sizes. Given any one such limit, recenter its approximating windows at its first defect. The nearest preceding and following defects outside this fixed finite group are at distances tending to infinity, since the limit has no further defects. Take subsequences centred at those two neighbours. They too converge to connections with finite defect sets. Their end and start respectively occur at the selected neighbours. Repeat this extraction any fixed number of times. The original word has infinitely many defects and the selected indices tend to infinity, so there are enough neighbours on both sides. This gives chains exactly as needed in Section 2.

Every member of these chains is a reversal. Indeed (4) excludes two adjacent non-reversals because $22+4\cdot11=66$. A single non-reversal between two reversals is excluded by (3), since $22+15+11+15=63$.

## 4. The geometry of three reversals

A long standard stretch visits every site in its band away from its two ends. Its first reads there are white, and it leaves both outer rows solid black. These facts are checked on all 22 classes modulo the period displacement in [reversals.py](reversals.py). Endpoint effects are bounded because all visits to one site have bounded longitudinal offsets. On a common longitudinal interval whose length tends to infinity, several chronologically successive parallel or antiparallel stretches, separated only by bounded turns and other stretches in that list, must therefore have pairwise disjoint bands. Otherwise take an intersecting pair with shortest index gap. An outer row of the earlier band lies in the later one, and no intervening band touches their intersection. After omitting bounded turn neighbourhoods, this forces a black read where white is required.

Consider three consecutive reversals $A,B,D$ with consecutive bands $J_0,J_1,J_2,J_3$ in a common transverse coordinate. Their four long standard stretches point alternately forward and backward. Use the first direction as positive longitudinal direction and write $a,b,d$ for the three longitudinal centre coordinates. Then $a-b\to\infty$ and $d-b\to\infty$.

Call a reversal small when $q\le19$. If all three are small, the alternating signs of their shifts in the common frame imply that $J_0,J_2$ differ by at most 8 rows and $J_1,J_3$ likewise. Thus each of these pairs intersects. For $d\ge a$ the first three stretches have an arbitrarily long common interval immediately below $a$, up to the bounded endpoints. For $d<a$ the last three have one below $d$. Both alternatives contradict band disjointness.

It remains to exclude a large reversal $B$. By (2), $q_A+q_B\le M-22\le39$ and similarly for $q_B+q_D$. Thus $q_B\ge20$ implies both $A,D$ are small.

Each band has eleven consecutive rows. Two disjoint bands have centre separation at least 12, since all phase-zero boundaries have the same coordinate-sum parity in this frame. Indeed the headings are parallel or antiparallel, so the time differences are even. All band centres have the same parity. Hence the interval spanning two disjoint bands of a small reversal cannot contain a third disjoint band between them, since it would require centre separation at least 24.

Cut once more at the copy of $C$ before $A$. Besides the $22+q_A+q_B$ already charged by (2), consider those imports of $D$ at distance at least 2 from both ends of its spanning interval. None was visited on its incoming ray. Their distance from the turn at $B$ tends to infinity. We verify that they were not visited in the rest of the earlier suffix either.

* If $P_D-P_A$ stays bounded along a subsequence, all four stretches have an arbitrarily long common longitudinal interior, so all four bands are disjoint. The spanning intervals for $A,D$ are disjoint as well, because neither pair admits an intervening band. Their nearest endpoints are at least two rows apart by parity. Earlier visits through $A$ lie at most 2 rows outside its spanning interval, so they miss the selected imports of $D$.
* Otherwise pass to a subsequence with $|P_D-P_A|\to\infty$. Any earlier visit among the remaining sites could only be in the long stretch of band $J_1$, far from its two ends. If so the last three stretches have common longitudinal interiors of unbounded length just below $d$. Their three bands are disjoint. In particular $J_1$ cannot meet the spanning interval of $D$, since it cannot fit between $J_2$ and $J_3$.

There are at least 14 of these additional first black reads. We would have $M\ge22+15+20+14>61$, a contradiction. This proves the reduction.

## 5. Verification of finite connections through 19 imports

The reference C11 program needs no input. A short independent replay in Python checks the geometry and residual allowances. Run the following from this directory.

~~~sh
python -B escape.py
python -B reversals.py
cc -O3 -std=c11 turns.c -o turns
./turns
~~~

Optional faster execution uses the same [forced runs](FRONTIER.md) as the record test.

~~~sh
python -B blocks.py .
cc -O3 -std=c11 -DUSE_BLOCKS turns.c -o fast-turns
./fast-turns
~~~

Replay $C$ ending at phase zero with the ant at the origin facing north. Append the predicted letters before the proposed first change at phase $p$. The first difference must be at a fresh site with predicted white and actual black. Only seven phases satisfy these conditions and eight-legality. The omitted older incoming contacts all have $f<-60$. Indeed they are at least 21 periods back and each period adds 4 to $f$, with the phase-zero period contained in $0\le f\le10$. The program aborts if any later query could need those omitted sites. Thus all first black reads after the change, starting with the change itself, count precisely the imports. At every unknown site both colours are allowed within the budget. Each known site must be read in its current colour. Every new eight-letter window is checked.

A node may close only after seven complete copies of $W$ reaching a phase-zero boundary $Z$. Write $g$ for the longitudinal coordinate in the outgoing orientation, scaled to add 4 per period.

* If the heading is 0, 1 or 3, all earlier contacts before those seven copies must have $g<g(Z)-20$. The omitted older incoming periods satisfy this too since their projections are no larger than projections of the included incoming periods. At least 11 imports have already been used, so at most eight remain. The remote perturbation lemma forces the outgoing ray forever.
* For a reversal the heading is 2 and $g=x-y$. Apply the same strict clearance to the part from the difference to the start of the seven copies. Require $g(Z)\ge22$. The outgoing band has rows from $Z_x+Z_y-3$ to $Z_x+Z_y+7$, so $\lambda=Z_x+Z_y+4$. Check $q\ge15$ and $-22\le\lambda\le-12$. The count at $-22$ is zero, giving the stated narrower interval. The program replays the positions to count the maximum overhang beyond the spanning interval and the number of imports retained at every margin 0 through 10. Section 6 verifies that no remaining allowance can disturb this outgoing ray.

The depth guard 1,900 aborts on any unresolved node. All initial coordinates are in $[-100,100]^2$ and the two axes alternate, within the array range $[-2000,2000]^2$. The optional acceleration groups at most seven reads and tests the lower bound $f_{\rm start}-6$ within each such group.

Verification counts with forced runs enabled are as follows. There are 3,747 reversal leaves. The lower bound on the coordinate $f$ may improve without the grouped tests.

~~~text
phase 14  nodes 6016674693
phase 27  nodes 3
phase 32  nodes 35037193821
phase 60  nodes 70880457163
phase 61  nodes 4785615221
phase 62  nodes 82469242384
phase 75  nodes 12802181599
nodes 211991364884  max length 1342  max dead 1327  lower bound f -42
cost  heading 0  heading 1  heading 2  heading 3
  11          1          0          0          0
  12          0          0          0          0
  13          3          0          0          7
  14          5          0          0         28
  15          9          1          1         42
  16         29          0         28        133
  17         75          2        195        384
  18        173          4        778        932
  19        440         11       2745       2581
cost   -12  -14  -16  -18  -20  -22
  15    1    0    0    0    0    0
  16   27    1    0    0    0    0
  17  142   52    1    0    0    0
  18  400  276  101    1    0    0
  19 1137  859  550  198    1    0
max overhang 2
minimum imports in each margin 15 15 14 14 13 10 9 7 4 2 0
~~~

## 6. Up to four imports left after a reversal

At a reversal the old band and the outgoing one are disjoint. In the region $g\ge g(Z)-20\ge2$ the old incoming ray has its final periodic wake. Indeed the phase-zero period containing the difference and all later predicted periods have $f\ge0$, so they do not visit this region. All earlier incoming visits have been completed there. The only later changes there are within the seven specified outgoing periods by the clearance condition.

Set $Z$ as origin and rotate by a half turn so the new heading is north. For a local site $(u,v)$ the old transverse row and vertical parity are
```math
d_{\rm old}=Z_x+Z_y-u-v,\qquad y_{\rm old}\bmod 2=(Z_y-v)\bmod 2.
```

For an incoming visit $(x,y)$ at phase $j$ put $a=y\bmod2$. The representative $(x+y-a,a)$ is visited at $j+104(a-y)/2$. Sorting by this index gives initial white and the final colour at each of the 22 classes. The row masks with the even $y$ bit in the low position are `32201121123`. Both boundary rows are solid black.

Without another import the standard prediction persists. It stays beyond the clearance threshold and its band is disjoint from the earlier wake. At a first change after any number of predicted periods the read must be a new black site. Shift the boundary forward by those whole periods. The wake formulas and parities are unchanged, and the last seven periods suffice since all earlier outgoing periods have relative longitudinal coordinate at most $-8\cdot4+10<-20$.

The search in [reversals.py](reversals.py) allows up to four imports including the first change, with known wake sites and later revisits fixed. For both parities of $Z_y$ and offsets $Z_x+Z_y=-16,-18,-20,-22,-24,-26$, the longest legal lengths including the change are respectively 81, 96, 107, 107, 107, 107. All 72,262 nodes lie at relative longitudinal coordinates from $-2$ to 18. This verifies the needed clearance. Every reversal branch found by the finite search therefore has its entire continuation forced.

## 7. A transverse restriction independent of the active bound

The complete flat black edge of an old standard band cannot be met transversely by a mature standard ray while preserving eight-legality at first contact. Precisely, suppose the incoming readings match at least seven periods, and the first differing site is a new strict longitudinal maximum on that matched stretch. On the standard path such an increase occurs only at phases $45,46,55,56$. None is among the seven admissible first changes. This applies in particular to entry into an undisturbed transverse band from its outside while matching the incoming ray up to that edge. It does not treat collisions near ends of bands or later modifications of the old edge.



