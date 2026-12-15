# Sharp conversion and one-letter increments

This note supplies the proof for [optimal.py](optimal.py). It uses the physical rule, finite realizability and the 93-bit lemma in [LOCALITY.md](../local/LOCALITY.md). Run the two Python files with assertions enabled. No data from any translation census enter either argument. [optimal-check.txt](optimal-check.txt) is a reference transcript.

## Result

Use the **whole one-sided** reading, allowing an arbitrary initial coloring. Let $F_r$ be the cyclic factors of the standard word $W$. Let $N_r$ count the starting positions outside $F_r$, and let $K=N_{14}$. When $K$ is finite, the reading eventually follows the standard word by the 93-bit lemma. Write $I_r$ for the number of starts with a good length $r$ window and a bad length $(r+1)$ window. Thus $I_r=N_{r+1}-N_r$ when the counts are finite. This definition avoids subtracting infinities.

The smallest nonnegative multipliers in $N_r\le c_r K$ are

| $r$ | $c_r$ |
|---:|---:|
|1–4|0 (all four-bit words occur)|
|5–14|1|
|15–20|$r-13$|
|21|9|
|22–38|$r-11$|
|39–174|28|
|175–178|$(r+106)/10$|
|179 and up|$(r-8)/6$|

The smallest multipliers in $I_r\le b_r K$ for $r\ge14$ are

| $r$ | $b_r$ |
|---:|---:|
|14–19|1|
|20–21|2|
|22–38|1|
|39–58|$1/2$|
|59–73|$1/4$|
|74–78|$2/11$|
|79 and up|$1/6$|

All lower bounds use finite black seeds followed by a standard tail. The claims concern pure multipliers without an added constant. For $14\le r\le174$ and $r\ge179$ the conversion coefficient also remains optimal with any fixed additive constant. For 175–178 the coefficient drops strictly when a constant is allowed. The exact first segment of the slope–intercept tradeoff, a gap in the pure ratios and two growing lower constructions are in [AFFINE.md](AFFINE.md). For an infinite $K$ read the upper bounds as vacuous, except that $N_1$ through $N_4$ always vanish. These statements refer to complete trajectories. Cutting off the right end of a finite sample can remove defects that certify the bound.

## Why finitely many upper tests suffice

For $r<14$ any bad window has a bad 14-letter extension to its right. At $14\le r<20$, a new defect requires a bad 14-block at the right end of the extension, since the two overlapping good $r$-words would otherwise force a good $(r+1)$-word. Thus $I_r\le K$. For $r\ge20$ the 104 standard 20-blocks have distinct phases. Each finite maximal standard match of length $\ell\ge20$ contributes one to $I_r$ exactly when $\ell\ge r$. Indeed the sole contributing start in that match is $r$ letters before its right end. The infinite terminal match contributes nothing. Hence $I_r$ is nonincreasing from 20 onwards. Equivalently, deleting the first bit maps each start counted at $r+1$ injectively to one counted at $r$.

We therefore test $I_r$ only at $20,22,39,59,74,79$. Summing the first increment bounds gives the displayed conversion up to 39. Also test $N_{174}\le28K$ and $10N_r\le(r+106)K$ for $175\le r\le179$. Monotonicity then handles 39–174. At 179 the coefficient equals $(179-8)/6$. The increment bound from 79 on gives every larger length.

## A reverse finite graph

For finite $K$ start in any standard phase arbitrarily far along the terminal tail. Prepend one bit at a time. A vertex stores three pieces of information.

1. Keep the first 180 bits of the known future, stopping sooner if the third bad 14-window has ended. A truncated prefix contains a certified violation and cannot be good at any longer tested length. Prepending and truncating can be done from this prefix alone, since its third violation can only stay put or move to the right relative to any new violation.
2. Keep the longest prefix of the future that is a proper suffix of one of the 28 words in [forbidden.txt](forbidden.txt), including the empty word. Each of these words is replayed to a violation of the alternating read rule on consecutive visits to a single cell. If prepending completes such a word, reject. The longest stored string contains every shorter candidate. Thus the update is exact.
3. Keep a set of partial matches of the family $C A^n B A^p D$, $n,p\ge0$, described below. The reversed parser starts a new branch at every bit. After completing $D$ or a right-hand $A$ it tries another $A$ or the middle $B$. After completing $B$ or a left-hand $A$ it tries another $A$ or $C$. Completing $C$ rejects the step.

To prepend a bit, normalize the current position and heading to the origin facing north. Its previous cell was $(0,-1)$. If that cell is visited within the retained prefix, the first such reading fixes the prepended bit to its opposite. Otherwise both bits are tried. The test is necessary and can allow spurious paths. This is harmless because every physical path is retained. The latter two memories are initialized on each periodic future by reading full standard copies backwards until the pair stabilizes. The first memory is taken directly from that phase. All 104 phase transitions are checked.

The reachable graph has 69,931 vertices and 102,357 edges. Each inequality is multiplied by its denominator and moved to the left. For instance the charge at a vertex for the 74 test is $11\,\mathbf1_{\text{good }74,\ \text{bad }75}-2\,\mathbf1_{\text{bad }14}$. Each reverse edge $i\to j$ charges only its destination $j$, for the newly included position. For each test the code constructs integer labels with
```math
 h(i)=0\quad\text{on the standard phases},\qquad
 h(j)-h(i)\ge\mathrm{charge}(j),\qquad h(j)\le0.
```
The verification checks all vertices and every edge again. The least labels for the six conversion tests in order are $-567,-5691,-5712,-5733,-5754,-5775$, and for the six increment tests $-43,-21,-22,-22,-44,-23$. The inequalities telescope from the standard phases to the actual beginning of the trajectory. How the filters and labels were discovered plays no role in this implication.

## The infinite forbidden family

The words $A,B,C,D$ are the explicit strings at the start of the verifier. $A$ is a rotation of the axial word $U$ of length 28, $B$ has length 102 and $C$ has length 17. The two alternatives for $D$ are $D_0=00$ and $D_1=1100001001000010111$. All times in this argument are zero-based. The replay inequalities below are checked in `check_fold`.

Begin $C$ facing north. It reads zero at $(0,1)$ at time 3 and ends at $(1,0)$ facing west. The first $n$ copies of $A$ each advance four units east while facing west, with all reads at $y\le0$ and local $x\ge0$. Then $B$ starts at $(1+4n,0)$ and ends at $(4n-10,1)$ facing east. The other $p$ copies of $A$ advance four units west, with $y\ge1$ and local $x\ge-5$. Finally $D$ starts at $(4q-10,1)$ facing east with $q=n-p$. The following cases exhibit two consecutive visits with the same color.

* For $n=0,1,2$ the first return to $(0,1)$ occurs within $B$ at its local time 30, 54 or 82 respectively, always with a zero.
* Let $n\ge3$. On rows 0 and 1 the least local $x$ of $B$ is respectively $-2$ and $-12$. Thus $B$ misses $(0,1)$. If $q\le2$, the first east-facing $A$ starting at $(2,1)$ returns there at local time 8 with zero. Every earlier east-facing copy starts at $x\ge6$. When $q=3$ and the ending is $D_1$, that ending makes the same visit instead.
* For $D_0$ and $q\ge3$, the cell $(4q-10,0)$ is read as zero by west-facing copy $q-3$ at local time 7, then zero again at time 1 of $D_0$. For $D_1$ and $q\ge4$, the cell $(4q-13,0)$ is last read as one by west-facing copy $q-4$ at time 16, then one again at time 18 of $D_1$. Subsequent west-facing copies start to the right of the cell. $B$ lies farther right on that row, and east-facing copies miss the row.

This excludes the whole two-parameter family. The small examples replayed at the end of the routine serve only as implementation checks.

## Sharpness

Write $W_i$ for the rotation at zero-based offset $i$. To verify a finite prescription $s W_i^\infty$, initialize just the black first reads in $s W_i$. After $s$ compare the board with its translate after the next period, restricted to the forward repetition of the period footprint. A mismatch is possible only at a point in a finite symmetric difference. Membership in the forward repetition is an integer ray test. The program uses this method for the following four prefixes, listed explicitly in `ENDS`.

| Phase | Length of $s$ | Initial black cells | $K$ | Witness |
|---:|---:|---:|---:|:---|
|102|1|14|1|$N_r=1$ for every $r\ge5$|
|16|47|26|2|$I_{58}=1$|
|0|70|24|4|$I_{73}=1$|
|16|170|43|11|$I_{78}=2$|

The first prefix begins the full reading with the missing 5-word 01010, followed from time 1 by a standard tail. The other three rows, together with nonincreasing increments, show sharpness throughout their respective intervals.

The finite family $U^n W_{23}^\infty$ from [LOCALITY.md](../local/LOCALITY.md) yields $N_r=n\,d_r(U)+O_r(1)$, with $d_{14}(U)=1$ and $d_{39}(U)=28$. Direct cyclic counts give the stated $c_r$ from 14 to 39 and the stated $b_r$ from 14 to 38. The bound for 39–174 follows by monotonicity and the upper bound.

For the four transition lengths take $W_{95}^2 Q W_{95}^\infty$, with the literal 256-bit $Q$ in the script. Its first-read construction uses 56 black cells. The terminal matching phase extends exactly 79 places into $Q$, giving $E=385$. Relative to the start of $Q$ the ten bad 14-starts are
```math
 59,87,138,139,140,141,142,143,175,176.
```
For $174\le r\le179$ the count is $r+106$.

For unbounded lengths put $X=W_5$ and $H=00011011010110$. Starting north these words preserve heading and have respective displacements $(2,2),(3,1)$. Both raise $x+y$ by 4. In local coordinates their footprints have $x+y$ ranges $[-3,7]$ and $[-2,4]$. Nonadjacent blocks at distance at least three cannot meet. Replaying the eight triples therefore verifies that **all** concatenations are physically consistent. For $n\ge1$ and $104d\ge r$ use
```math
 (X^dH)^n X^\infty .
```
The first-read table in the code gives $12+11n$ black cells. Each $H$ costs three new black cells, the following $X$ eight, with no further cost until the next $H$. A length $r$ factor for $r\ge9$ is bad precisely when it contains the nine-bit marker $H[1:10]$ (half-open indices). Indeed $H$ has the same first nine and last twelve bits as $X$. Any interval avoiding that marker either ends within the common prefix, starts within the common suffix, or is entirely standard. By separation, each marker gives $r-8$ starts. Hence $K=6n$, $N_r=(r-8)n$ and $I_r=n$ if $d$ is taken large enough also for $r+1$. This realizes both final coefficients.
