# The exact two-window inequality

Use the square-grid ant, white 0 turning right and black 1 turning left,
then flip and move. Let $F_j$ be the length $j$ factors of the infinite
repetition of the 104-bit standard word $W$ in [ratio.py](ratio.py).
Write $N_j$ for the number of starts in the **whole one-sided reading**
whose length $j$ factor lies outside $F_j$. Overlaps count. The initial
coloring can be arbitrary, including infinite support.
The [short denominators](SHORT.md) complete the classification for
both arbitrary colorings and finite seeds. In particular, the
[three-arm argument](THREE.md) proves the sharp finite-seed constants
$16/5$ for $10\to12$ and $9/5$ for $11\to12$. In this file we prove
the result for all denominators from 14 on.

## 1. Result

**Theorem.** For integers $14\le k\le r$ the smallest coefficient in
$N_r\le c(k,r)N_k$ is
```math
 \boxed{\displaystyle c(k,r)=\max_{0\le i\le14}
                         \frac{C^i_r}{C^i_k}.}
```
Use the following fifteen rows $(a,b,c,G)$, with
```math
 C_j=\begin{cases}
 a+b(j-14)&14\le j\le20,\\
 c+\sum_{g\in G}\min(j-21,g)&j\ge21.
 \end{cases}
```
The list $G$ includes multiplicities. Row 13 gives $C_j=j-8$.

|$i$|$a$|$b$|$c$|$G$|One pair $(k,r)$ with this row alone on top|
|---:|---:|---:|---:|:---|:---|
|0|1|1|9|1,18|14,15|
|1|2|1|9|38|15,55|
|2|7|1|15|26,25|27,47|
|3|11|1|21|8,14,14,9|19,26|
|4|8|1|16|43,39|18,61|
|5|12|1|20|42,42|41,63|
|6|13|1|21|43,42|44,64|
|7|7|1|15|72,24|16,88|
|8|9|2|25|19,39,25,24|17,42|
|9|10|2|24|58,53|25,75|
|10|8|2|24|115,1,18,25|15,110|
|11|17|3|40|46,39,45,1,46|35,67|
|12|12|5|51|19,39,25,1,18,1,18,24,24|16,46|
|13|6|1|13|$\infty$|15,137|
|14|10|4|41|258,1,18,1,18,24,24|14,175|

All the suprema are unchanged upon restriction to finite black seeds.
When $N_k=0$ all $N_r$ here vanish. For $0<N_k<\infty$, the sharp
ratio is attained by a finite seed except precisely when row 0 wins
alone. In these 277 cases no trajectory with positive finite denominator
attains it. The following table gives all such pairs by $k<r\le L_k$.

|$k$|14|15|16|17|18|19|20|21|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|$L_k$|173|53|45|41|35|25|23|22|

Here is the least $R_k\ge k$ such that $c(k,r)=(r-8)/(k-8)$ for
every $r\ge R_k$.

|$k$|14|15|16|17|18|19|20|21|22|23|24|25|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|$R_k$|179|137|118|108|109|110|111|105|100|96|92|82|

|$k$|26–28|29–31|32–35|36–41|42–52|53–73|$\ge74$|
|---:|---:|---:|---:|---:|---:|---:|---:|
|$R_k$|80|79|78|77|76|75|$k$|

In particular $N_r/(r-8)$ is nonincreasing from 74 on, and 74 is
sharp. Also, if $k\ge14$ is fixed, $N_k\le\beta R$ and
$r=\lfloor\lambda R\rfloor$ for fixed $\lambda>0$, then
$N_r\le(\beta\lambda/(k-8))R^2+O(R)$. This last implication gives an
upper bound without a support assumption. The theorem makes no
optimality claim for growing budgets under a simultaneous radius bound.

The $k=14$ coefficients, the first family of excluded words and the
long witness behind row 14 come from [SHARP14](../../sharp/SHARP14.md).
The 93-letter argument and the approximating family for row 0 come
from [LOCALITY](../../local/LOCALITY.md). The proof below rechecks
the required data. It uses one graph for all the denominators and
distinguishes sharp suprema from attained maxima.

## 2. Local facts and concavity

A finite binary word is physical exactly when successive visits to each
single site read alternating bits. Indeed its trajectory is prescribed
by the turns, and the first reads specify all necessary initial colors.
This also checks forbidden factors since any occurrence can be
translated and rotated to the same initial pose.

There are 202 physical words of length 93 with all their length-14
factors in $F_{14}$. Each starts in $F_{21}$. The verifier starts with
$F_{14}$ and repeatedly appends the two possible bits, discarding
nonphysical words and bad terminal 14-factors. The 104 length-20
standard phases are distinct, so overlapping good 21-factors force
one consistent standard phase. Thus any trajectory with finite $N_k$,
$k\ge14$, has a standard tail. This includes $N_k=0$, in which case
that tail starts at time zero.

For $14\le j\le20$, a $j$-factor is good if and only if all its
14-factors are good. The verifier checks the extension step for each
standard word of lengths 14 through 19. For $j\ge21$ the analogous
criterion uses all its 21-factors, by the phase property just noted.

In either range start from the list of bad starts at its base length
$h=14$ or 21. Each such start remains bad. For each run of $g$ good
starts immediately before a bad start, the last $\min(g,j-h)$ become
bad too. The infinite good tail contributes nothing. This proves
concavity of $N_j$ in $j$ separately on $[14,20]$ and $[21,\infty)$.
The same argument works with cyclic runs when counting per period.
No ordering of the increments across $20\to21$ is used.

## 3. Lower bounds

Write $W_p=W[p:]+W[:p]$ with zero-based offsets. For rows 1–12 and
14 take the prefix $w$ and phase $p$ in [witnesses.txt](witnesses.txt)
and use $w W_p^\infty$. Each line gives the row number, the phase and
the literal prefix. The verifier counts the bad starts of lengths 14
through 21 and records the good 21-runs preceding them. It also checks
a mismatch with the preceding standard letter, so $|w|$ is the first
time of the standard tail. Section 2 gives every longer count.
The largest seed needed for these thirteen rows has 65 black sites.

Here is the infinite-tail check used throughout. Let $v$ be the
displacement of the first copy of $W_p$ after $w$. The heading returns
and $|v|^2=8$. Project the read sites onto $v$ by dot product.
The width of a period in this coordinate is less than 48. The seventh
copy lies strictly beyond all the reads of $w$ in this coordinate.
The verifier checks physicality through seven copies and that the
first six already include all the initial black cells needed.
For the seventh and every subsequent period any contact with earlier
reads comes from the previous six copies. Thus the same check applies
by translation, with every newly encountered site white. This gives
a finite initial seed for the infinite word.

For row 13 use $W^n W[:14]W^\infty$ with $n\ge3$. At $n=3$ the
last seven letters before the indicated tail already agree with it,
and the next earlier letter differs. The entry time is 319.
There is a single good 21-run of length 306 before the 13 bad
starts. The length-14 through length-20 counts are $j-8$.
Increasing $n$ merely adds standard periods at the beginning.
Indeed, from the north-facing origin, $W$ advances by $(-2,2)$
with $0\le y-x\le10$ on its reads. The seam $W[:14]$ advances by
$(-1,3)$ with $y-x\ge0$ and the same final heading. In $W^n$ the
copies preceding the last three have $y-x\le4n-6$, and no read
at or beyond the seam has $y-x<4n$. Physicality follows from that
of $W^\infty$ and the checked case $n=3$. The enlarged initial
21-run has length $104n-6$. Hence
```math
 N_j=\min(j-8,104n+7)\qquad(j\ge14).
```
Choose $104n+15\ge r$ to realize row 13 for the desired pair.

For row 0 let $U=0010111100001001000011110100$ and take
$U^n W_{23}^\infty$, $n\ge1$. The verifier checks $UU$ and the
infinite continuation from one $U$. Each $U$ advances by $(0,-4)$
without a heading change and reads at heights from $-5$ to 0
relative to its start. The rotated period $W_{23}$ advances by
$(-2,-2)$, returning to the same heading, with reads at heights
at most 0. Thus only adjacent $U$ copies can meet, and only the
last $U$ can meet the tail. For fixed $j$, all but $O_j(1)$ of
the first $28n$ starts have their whole window inside $U^n$.
It follows that $N_j=n C^0_j+O_j(1)$, where the row is counted
on a circle of length 28. This proves the limiting lower bound.
All cyclic 13-factors of $U$ are good, so for $k\le13$ and
$r\ge14$ no finite universal multiplier can work.

## 4. Two regular families of impossible words

The verifier rejects 162 literal words from [forbidden.txt](forbidden.txt)
by a direct physicality check. In addition it rejects both families
```math
 X A^n C A^m Z,\qquad n,m\ge0 .
```
Use the literal $A$ and each triple of lists $(\{X\},C,\{Z\})$
called `FOLDS` in [verify.py](verify.py), with all choices within
the same triple. Here $X$ and $Z$ can have several alternatives.
The following reduction explains why a finite test suffices.

Normalize the pose after $X$ to the origin facing west. The first arm
advances east in steps of four while each $A$ returns to heading west.
The middle word $C$ advances by $(-\tau,1)$, $\tau=11$ or $3$,
ending east-facing. The second arm advances west in steps of four
with heading restored. Put $a=4n$ and $b=a-\tau-4m$. The verifier
checks these enclosing horizontal intervals for the reads.

|part|enclosing interval in $x$|
|---|---|
|$X$|$[-7,7]$|
|first arm, copy $j=0,\ldots,n-1$|$[4j,4j+5]$|
|$C$|$[a-12,a+2]$|
|second arm, copy $j=0,\ldots,m-1$|$[a-\tau-4j-5,a-\tau-4j]$|
|$Z$|$[b-7,b+7]$|

Physicality would survive each of the following shortenings. Compare
the **whole ordered list** of bits at every site of the shorter
word with that at the stated old site, keeping the same $y$.

* If $n,m\ge12$, shorten both by one. At $x\le a-24$ use old
  $x$. The last outgoing copy, the first returning copy and both
  locations of $C$ are strictly farther right. At $x>a-24$ use
  old $x+4$. Here $X,Z$, the first outgoing copy and the last
  returning copy in the old word lie too far left. Every remaining
  relevant copy and $C$ have simply shifted left four units.
* If $n\ge m+12$, shorten only $n$. At $x\le12$ use old $x$.
  Both versions of $C$, the return arm and $Z$ are farther right,
  as is the deleted last outgoing copy. At $x>12$ use old $x+4$.
  The initial $X$ and the first outgoing copy cannot contribute.
* If $m\ge n+12$, shorten only $m$. At $x>-20$ use old $x$.
  The last returning copy and both versions of $Z$ are farther
  left. At $x\le-20$ use old $x-4$. Here $X$, the outgoing arm,
  $C$ and the first returning copy cannot contribute.

The horizontal cut can separate unrelated sites since alternation
is checked independently at each site. In a minimal physical example
one would have $\min(n,m)<12$ and $|n-m|<12$, hence both at most 22.
The verifier rejects all 4,608 choices in the larger square
$0\le n,m\le23$.

## 5. Reverse graph and integer certificates

Starting at any of the 104 periodic tails, prepend bits one at a time.
The following graph can admit extra paths. It includes every physical
trajectory with finite denominator, by Section 2.

1. Store the next 180 bits, stopping earlier at the end of the third
   bad 14-window if any. A prepended bit can only shift the third
   such end or introduce an earlier one, so this update is exact.
   With the stored future beginning at the origin facing north, the
   preceding read was at $(0,-1)$. If the stored word visits that
   site, its first bit there forces the opposite preceding bit.
2. For the literal exclusions store the longest prefix of the future
   which is a proper suffix of a listed word, including the empty
   word. Any shorter match is its prefix. Prepend the new bit,
   reject a completed forbidden word, and shorten on the right to
   the longest matching proper suffix.
3. For each regular family scan right to left. Begin a new partial
   match of each $Z$ at every step. After completing $Z$, try
   another $A$ any number of times or take $C$. After $C$, try
   another $A$ any number of times or take one of its $X$ options.
   Reject completion of $X$. Store the set of all partial matches.
   The two filters for each periodic root stabilize when fed repeated
   copies of its rotation, as checked starting from empty history.
   Such states come from actual finite suffixes of the root, so no
   rejection can depend on an invented continuation.

The reachable graph has 79,540 vertices and 116,338 directed edges.
At each vertex let $d$ be the greatest good prefix length in
$[14,180]$, or 13 if none. Truncation cannot hide any longer good
prefix, since every shortened store already contains a bad factor.

For a candidate ratio $p/q$ and $k<r$ assign each edge ending at $v$
the integer weight
```math
 w(v)=q\, [d(v)<r]-p\, [d(v)<k].
```
For the two marginal tests replace $[d(v)<r]$ by $[d(v)=179]$
to count $I_{179}=N_{180}-N_{179}$. For each test the verifier
constructs and checks integer labels on **every** vertex and edge,
```math
 h(\text{root})=0,\qquad h(v)\le0,\qquad
 h(v)\ge h(u)+w(v)\quad (u\to v).
```
Summing from the periodic tail back to time zero gives the required
inequality. When row 0 uniquely wins, the additional check
$h(v)<0$ for every $w(v)>0$ proves strictness. Indeed if $N_k>0$
the path contains a nonzero weight since $p>q$. A negative last
nonzero weight leaves the total negative by the preceding label.
A positive last nonzero weight leaves it negative by the extra check.

## 6. Reduction to 951 tests

For fixed $r$ write $D_k=1/c(k,r)$ using the table of Section 1.
The inequality to show is $N_k\ge D_k N_r$. On each integer interval
below, test the endpoints and every $k$ where
$2D_k\ne D_{k-1}+D_{k+1}$. Keep every strict case as well, omitting
the trivial identity $k=r$. Between selected points $D_k$ is affine,
so Section 2 and linear interpolation suffice.

* For $15\le r\le179$ use $[14,\min(20,r)]$.
* For $21\le r\le105$ also use $[21,r]$.

The 949 such tests include all 277 strict cases. For $k=14,20$
add the two marginal tests $(k-8)I_{179}\le N_k$.
Concavity on $[14,20]$ now gives this inequality throughout that
interval. The already checked $N_{179}\le171 N_k/(k-8)$ and
nonincreasing increments after 179 give the row 13 bound for every
larger $r$ and these denominators.

For $21\le k\le r$ and $r\ge105$ use the checked inequality
$N_{105}/97\le N_{21}/13$. By concavity on $[21,\infty)$,
$N_j/(j-8)\ge N_{105}/97$ for $21\le j\le105$.
Also the secant slope from 21 to 105 is at most $N_{105}/97$.
Every later increment is no larger, so the normalized values are
nonincreasing after 105. Indeed each normalized value there is
a weighted average of $N_{105}/97$ and the successive increments,
and appending a still smaller increment cannot increase it.
This proves the remaining row 13 bounds. Section 3 realizes row 13
for each pair, completing both the upper and lower arguments.

The tables of exceptions and exact crossovers now follow by integer
comparison of the fifteen rows through $r=179$. The verifier reports
all intervals and an exclusive maximizing pair for every row. Thus
none of the fifteen rows can be deleted from this representation.

## Reproduction

From this directory use Python 3.10 or newer, standard library only.

~~~sh
python -B verify.py
python -B short.py
python -B three.py
python -B ratio.py 10 12 --sites
python -B ratio.py 10 12 --arbitrary
python -B ratio.py 21 105
python -B ratio.py 14 175 --sites
python -B ratio.py 21 22 --sites --repeat 20
~~~

For $k\ge14$ the complete verification inputs are `verify.py`,
`ratio.py`, `forbidden.txt` and `witnesses.txt`. The
[reference transcript](verify.txt) is output only. The two shorter
checks use the files listed in [SHORT](SHORT.md) and
[THREE](THREE.md).

The query accepts $1\le k\le r$. It defaults to finite black seeds.
Use `--arbitrary` for arbitrary supports. Without `--sites` it
requires no trajectory simulation. With `--sites` it gives black
coordinates for a finite extremizer, a counterexample, or a member
of a limiting family specified by `--repeat n`. Infinite examples
are given as words. Coordinates use east and north, starting at
$(0,0)$ facing north. From Python use
`multiplier(k, r, finite=True)` for a rational value or `None`
if no finite multiplier exists.
