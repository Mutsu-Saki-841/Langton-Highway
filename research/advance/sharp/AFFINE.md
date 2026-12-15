# Four lengths where an additive constant changes the answer

This note supplements [SHARP14.md](SHARP14.md). We use complete one-sided physical readings, arbitrary initial colorings and the definitions of that note. Assume $K=N_{14}<\infty$. The standard tail follows from the 93-letter test. All lower witnesses below start with finite black sets.

## 1. Two exact supporting lines and a gap

Put $d=r-174$, $X=N_r-28K$, where $1\le d\le4$. Then

$$
 X\le dK/10,\qquad
 X\le
 \begin{cases}
 d(K+3)/13,& d=1,2,3,\\
 (8K+12)/23,& d=4.
 \end{cases}
$$

The first bound was proved in [SHARP14.md](SHARP14.md). The second bound has both its slope and its intercept forced by two examples. This determines the entire tradeoff as long as the slope is between the two displayed slopes. At an intermediate slope $a$ the exact smallest intercept for $X\le aK+b$ is $d-10a$. For larger slopes than $d/10$ the smallest intercept is zero, since a standard tail gives $K=X=0$.

Among $K>0$ the largest ratio $X/K$ is attained only at $K=10$. The **second largest** is $d/11$ for $d=1,2,3$, attained only at $K=11$, and $3/8$ for $d=4$, attained only at $K=16$.

A distinct issue is whether the slope can drop as far as the better of the axial and bridge families in the earlier proof. For **every finite intercept** a bound $N_r\le cK+b$ requires
```math
 c>\max(28,(r-8)/6).
```
The strict inequality will follow from two expanding families. It does not imply that the infimum of admissible slopes is attained. We do not determine the whole tradeoff below the second displayed slope.

Run the following files with Python 3.10+ and assertions enabled. All tests are exact.

~~~text
python -B optimal.py
python -B affine.py
python -B staircase.py
~~~

The first file verifies the old graph, its filters and the original inequalities. The second checks the new graph inequalities, the 1,204-state scan, five infinite witnesses and a low-budget calculation. The third verifies the local data for the expanding constructions. Samples for $n=1,2,3,5$ in that file are additional checks. Transcripts are [here](affine-check.txt) and [here](staircase-check.txt).

## 2. Returns to a single phase

Use half-open zero-based slices. For $Q,H$ in [optimal.py](optimal.py) set
```math
 R=W_{16},\quad G=R\,R[:93]\,H\,R[93:],\quad
 P=R^2 R[:7],\quad M=Q[32:60],\quad Z=Q[32:177],\quad T_i=PM^iZ.
```
Lengths of $R,G,P,M,Z,T_0$ are $104,222,215,28,145,360$. A turn $T_i$ reverses the heading. The symbols $R,G$ restore it. Here $T_i$ labels a turn and is unrelated to the period 24 in the nine-letter analysis.

Use the reverse graph of 69,931 vertices in the earlier proof. From arbitrarily late on the true terminal tail we can start at phase 16. Cut whenever we visit that same vertex. In chronological order the resulting reading consists of a possibly incomplete initial part, full returns, and an infinite tail of $R$'s. A return word lists the newly added letters in chronological order. Each charge is evaluated using its right-hand continuation, including across a cut.

Use the integer charge $aX-bK$ with the following parameters. $C$ is the desired upper bound. The last columns report the counts from [affine.py](affine.py).

|$r$|$a$|$b$|$C$|full returns of charge $>-2C$|fail replay|positive incomplete paths|
|---:|---:|---:|---:|---:|---:|---:|
|175|13|1|3|10|0|237|
|176|13|2|6|10|0|234|
|177|13|3|9|43|32|231|
|178|23|8|12|11|4|152|

The retained returns have a particularly simple description.

* $R$ has charge zero.
* $T_i$ has charge $C-bi$. The retained indices are 0 through 8 in the first three tests and 0 through 4 in the last.
* $G$ has charge $a(r-176)-6b$. It is retained in the last two tests, with charges $-5$ and $-2$.
* Every other physical return has charge at most $-2C$. The incomplete part, when positive, is exactly $T_i[s:]$ with $C-bi>0$, $1\le s\le254-r$ and the same charge $C-bi$. A nonpositive incomplete part can be discarded.

To reproduce this finite calculation use destination weights $w(j)=a\mathbf 1_{\text{bad }r}-(28a+b)\mathbf 1_{\text{bad }14}$. On all vertices other than 16 impose upper labels
```math
 h(i)\ge w(j)+h(j)\quad(i\to j),\qquad h(16)=0.
```
First use $-\infty$ as an initial label off the hub and allow stopping only on reaching 16. Next start at zero everywhere and allow stopping anywhere, requiring $h\ge0$. Relax incoming edges until stable, always fixing 16. Check the inequalities again. A $-\infty$ vertex has no edge to a finite label. From 16 enumerate paths until the next hit of 16. At vertex $j$ discard a path if its accumulated charge plus $h(j)$ is at most the threshold, respectively $-2C$ or 0. Both enumerations terminate and compare the complete result with the literal descriptions above. In the second enumeration count only nonempty paths that have not returned.

## 3. A two-ended geometric lemma

Consider any string of retained returns with optional $R,G$ between turns. A first turn may be missing its first 79 or fewer letters. Include the infinite $R$ tail if it belongs to this string.

**Lemma.** For a full turn $T_i$ with a preceding turn in the string, assume that it either has a following turn there or is followed in this string by an infinite leg. If $g$ is the number of $G$'s between this turn and the next turn, or on that infinite leg, then
```math
 2i+g\ge6.
```

In particular this is not an assertion that the finite graph alone forbids three consecutive turns. The actual lattice positions are used.

**Proof.** To disprove the lemma one would need a center $i=0,1,2$ with at most $5-2i$ letters $G$ on its right leg. Extend outwards from the center on both sides, using $u=x+y,v=y$. At the start the left endpoint is at $(0,0)$ facing north and the right endpoint is at $(20+4i,2)$ facing south. When growing a leg backwards on the left or forwards on the right, $R,G$ increase the corresponding endpoint height $v$ by 2 and 7 respectively. The full state in [gate.py](gate.py) records

1. the right endpoint relative to the left, after putting the left endpoint at the origin,
2. the current $2i+g$,
3. at each retained site the first and last read colors of the word so far.

Choose the lower endpoint, left first on ties. Try each leg letter, and also try stopping that side with the neighboring turn. For a left stop it suffices to use $T_j[79:]$, since all allowed first turns contain that suffix with the same relative pose at their end. For a right stop use $T_j$. Test indices $0,\ldots,8$ on both sides. For a concatenation to be possible, the last color on the earlier side must differ from the first color on the later side at every common cell. Each individual piece is also replayed. This check is exact on retained cells. Forget every site strictly below the lower endpoint by more than four. No later attachment can visit it, as checked by the relative vertical minima of the four kinds of pieces. When one side stops, hold its old reference point fixed for this deletion rule. Only the other side may continue.

The queue closes after 1,204 distinct unfinished states. The relative horizontal coordinate ranges from 16 to 30. Following the first stop, at depths $0,1,2,3$ the respective numbers of states tested with multiplicity are $1960,1187,43,25$. No second stop works and no continuation survives another step. The left leg is finite by the hypothesis of a preceding turn. If the right leg is infinite, choosing the lower endpoint still forces the left stop eventually, since both leg heights grow strictly. This proves the lemma also for that case. $\square$

## 4. Summing the charges

Split the word at full returns of charge at most $-2C$. Within a remaining string, charge a turn together with the leg after it. The first turn costs at most $C$. Any full turn satisfying the lemma, together with its right leg, has nonpositive charge. At 175 and 176 all its leg letters are $R$, so $i\ge3$. At 177 use $9-3i-5g\le0$. At 178 use $12-8i-2g\le0$. Before each splitting return the final turn may cost one extra $C$. Thus a nonterminal string costs at most $2C$, paid by the splitting return. In the terminal string the last leg is infinite and the total is at most $C$. This proves the new upper line.

The five prescribed prefixes below are followed by $R^\infty$. Initialize their black first reads through one period at the cut. The translated symmetric-difference test checks the whole continuation.

|prefix|mass|$K$|$N_{175}$|$N_{176}$|$N_{177}$|$N_{178}$|
|:---|---:|---:|---:|---:|---:|---:|
|$T_0$|53|10|281|282|283|284|
|$T_1$|58|11|309|310|311|312|
|$T_0G$|64|16|448|450|452|454|
|$T_0R^3T_3$|107|23|646|648|650|652|
|$T_0R^{25}T_0G^6$|158|56|1564|1572|1580|1588|

Equality on the new line holds at $K=10$ as well as at $K=23$ for $r\le177$ or $K=56$ for $r=178$. Hence neither the intercept nor the slope of that line can be lowered holding the other fixed. Interpolation with the pure line and the same $K=10$ witness proves the exact tradeoff stated in Section 1.

For the second ratio, when $K\ge20$ the new line is already strictly below that ratio. For $0\le K\le19$ the routine **low_k** maximizes $N_r$ in the original reverse graph at each fixed $K$. Initialize only phase 16. Within each layer relax all steps not increasing $K$ until stable and verify all final inequalities. Pass the best incoming values of the steps increasing $K$ to the next layer. The complete 20 values in each test are printed as upper bounds on $X$. They leave the single indicated possibility for each of the first two ratios. The first three witness rows attain them.

## 5. Why neither of the two old asymptotic slopes suffices

Use $n\ge1$ pieces, indexed by $j=0,\ldots,n-1$ in chronological order. In either construction follow $A_j$ by $R^{128(j+1)}$, then continue the final leg by $R^\infty$. The two choices are
```math
 \text{I. }A_j=T_{4j},\qquad
 \text{II. }A_j=T_0G^{8j}.
```
Both restore the opposite heading. The following separation argument is included because a single isolated turn need not be repeatable.

In both cases put $u=x+y$, and take $v=y$ in I or $v=-7x-5y$ in II. Use a north-facing local frame for each $A_j$. Write $L_j=20+16j$. The following data are relative to the origin of that piece.

|family|end of $A_j$|read range in $u$|read range in $v$|$v$ after the following finite leg|
|:---|:---|:---|:---|:---|
|I|$(L_j,2)$|$[-1,L_j+4]$|$[-6,4]$|$258+256j$|
|II|$(L_j,-136)$|$[-1,L_j+4]$|$[-162,3]$|$376+512j$|

These enclosures follow from the checks in [staircase.py](staircase.py). In I the middle $M$ advances by four in $u$ at constant $y$ after $P$. In II each south-facing $G$ advances by two in $u$ at constant $v$. Write $a+bj$ for the last column. Since the coordinate frames alternate by a half turn, the start coordinates of pieces $2h$ and $2h+1$ in the original frame are
```math
 (-16h,-bh),\qquad (20+16h,a+bh).
```

The $A_j$'s are disjoint by height. The legs are disjoint by their $u$-coordinates. In fact each leg spans $[-9,1]$ about its fixed $u$ in the local frame. Legs of the same parity are separated by 16 or more, and legs of opposite parity by at least 20. For $A_i$ and the leg after $A_j$ with $j>i$, the latter lies beyond an endpoint of the former in $u$ by at least $16-9-4>0$. For $j\le i-2$, use height. Relative to the two successive starting heights, a finite leg extends by at most 3 in I or 139 in II. All earlier endpoints differ in height from $A_i$ in the inward direction by at least 256 or 376, respectively. This leaves room for the corresponding read margins 6 and 162. Thus only a piece and its immediately adjoining legs can meet. This argument includes the infinite last leg.

It remains to justify the local checks and the counts for unbounded indices.

* Four consecutive $R$'s cover the possible contacts of a single period with its predecessors. Each $R$ advances two in absolute $y$ with local range $[-3,3]$. The first needs 14 black cells and later copies need none. The incoming and outgoing legs of one turn cannot meet by $u$. In I only their closest three copies can interact with the turning piece by $y$.
* In I the middle copies of $M$ have $u$ ranges $[-1+4k,6+4k]$ for $0\le k<i$ in $T_i$. Only adjacent middle copies can meet. The incoming leg and $P$ reach at most 9. The end $Z$ reaches at least $-1+4i$ and the outgoing leg at least $11+4i$. Hence only the first three middle copies and the last one can interact with an end. Each extra interior $M$ adds five black first reads.
* In II the first south-facing $G$ starts at $(u,y)=(20,2)$. Subsequent ones advance by $(2,7)$ with local $y$ range $[-3,8]$. Only adjacent copies meet. The incoming leg misses all the $G$'s by $u$. At most the first $G$ can meet $T_0$, and only the last can meet the outgoing leg. By the vertical ranges it suffices to check the first three periods in that leg. At the common endpoint height 8 relative to the south-facing $G$, this $G$ visits $x=-6,-5$, whereas the third $R$ visits $x=-12,-11$. Each extra interior $G$ adds eleven black first reads.
* Tests of $R^4 T_i R^4$ and $R^4 T_0 G^i R^4$ through $i=11$ therefore check all possible joins and the first-read differences. For the first turn with no incoming leg, $T_0R^\infty$ was verified separately. In all later pieces the first-read cost is the cost with adjoining legs minus 14. For the window counts all pieces start with at least 180 standard letters, so each contribution can be computed with an $R^\infty$ continuation. The factors starting in an inserted $M$ more than 179 letters from the right boundary see only $M^\infty$. Once there are seven middle copies, inserting an earlier one adds its cyclic counts, since all starts at $P$ see the same future up to length 179. The same argument uses one full $G$ for family II.

Putting $t=n(n-1)/2$, the resulting masses are $14+39n+20t$ and $14+39n+88t$. The counts are
```math
\begin{array}{c|c|c}
&K&N_r\\ \hline
\mathrm{I}&10n+4t&28K+(r-174)n\\
\mathrm{II}&10n+48t&(r+106)n+8(r-8)t.
\end{array}
```
Family I rules out slope 28. In II one has $6N_r-(r-8)K=4(179-r)n$. Both excesses are unbounded at each of the four lengths, proving the strict claim in Section 1.
