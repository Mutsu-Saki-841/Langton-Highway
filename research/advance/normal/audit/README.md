# Independent audit of empty diagonal gaps

This note checks [the finite-template proof](../NORMAL.md), including the direction needed for rejecting a compressed seed. It gives optional improvements to the constants. The [local verifier](check_local.py) contains a literal copy of $W$ and imports only the Python standard library. It uses Cartesian directions and a queue of continuations, independently of the simulator and its ray decomposition.

~~~text
python -B check_local.py
python -B check_local.py --target 2027
~~~

[Reference output](verified.txt) is for the first command. The second adds the shortest geometric crossing for any specified threshold $T\ge23$. This is a local arithmetic check. The statements for arbitrarily many marks and arbitrary distances follow from the arguments below.

## 1. Visits, including the reverse direction

Write $h$ for the oriented diagonal height and $h(v)=4$. Let $c$ be a clear cut. Use margins $(\alpha,\beta)$ so that a mark is left at $h\le c-\alpha$ or right at $h\ge c+\beta$. The original margins are $(11,14)$. Section 4 gives a separate check for $(10,13)$.

For expansion by $j$ periods fix a **destination** cell $z$, choose the integer $q$ given by the folding rule, and put $y=z-qv$. The relevant implications are

$$
 q>0\Rightarrow h(y)\ge c,\qquad q<j\Rightarrow h(y)<c+4.
$$

The middle strip $[c,c+3]$ of the old seed is empty. The exterior sites are retained or translated and the new intervening sites are white. Thus the two initial colours agree, even for a destination with several other copies of its source.

For a positive crossing the two-sided periodic extension sends local time $t$ to $t+104q$. On a negative crossing use $t+104(j-q)$. These maps take every old visit to a legal new time at $z$. Conversely, if recovered $t<0$ on a positive crossing, $q>0$ and $h(y)\le h(\mathrm{start})+9<c$, a contradiction. If $t\ge L$ for a finite crossing then $q<j$ and $h(y)\ge h(\mathrm{end})-9\ge c+4$. On a negative crossing the same two tests give respectively $q<j,\ h(y)\ge c+4$ and $q>0,\ h(y)<c$. An infinite crossing only needs the start test. The unmodified infinite word already includes the required additional periods.

For contraction by four the first and last 104 visits give the following bounds.

| Crossing | First 104 old heights | Last 104 old heights |
| --- | --- | --- |
| Positive | $\le c-\alpha+13\le c+3$ | $\ge c+\beta-13\ge c$ |
| Negative | $\ge c+\beta-13\ge c$ | $\le c-\alpha+13\le c+3$ |

A new site below $c$ uses itself as old source. For a positive crossing its old visits lie in $[0,L-104)$, for a negative crossing in $[104,L)$. A new site at or above $c$ uses its old translate by $v$, hence an old height at least $c+4$. Its intervals are the reverse. Periodicity gives bijections on these intervals, and for an infinite crossing the upper bounds are dropped. The old sites in $[c,c+3]$ need no images. Their initial whiteness ensures that omitting them cannot discard a seed cell.

A noncrossing piece stays below $c$ or at least $c+4$ in the old coordinates. Thus its visits to any fixed destination have the claimed correspondence by identity or translation. All maps for one site preserve order within each piece and the pieces stay in their original order. This proves equality of the whole list of reads at that site. In conjunction with initial colours, alternation and deterministic turning, this proves physical replay in both directions. The fold need not be an injection on the plane.

## 2. Mark preservation and exact match lengths

A changed piece retains at least 21 letters, with the same initial and final 20. A window of length at most 21 crossing a joint therefore keeps its letters even if it meets several short pieces. It cannot span a changed piece and both its joints. In particular each bad 21-start stays exactly two positions before its joint. New interior windows are standard. If there is a fault, the last mark is at $E+1$ because all 104 phases are distinguished by their first 20 letters. If there is no fault there are no finite crossings and the stream stays standard.

A crossing piece $[a,b)$ lies inside a finite maximal standard match. Indeed the last good 21-start at $b-3$ forces agreement **through $b+17$**. If $a>0$, the good start $a-1$ forces one more letter at the left. All these good starts form one linked run by 20-bit uniqueness. Neither another whole crossing piece nor the infinite run can be part of the same match. The fault at $b-2$ prevents extension to $b+18$. For a noninitial piece the fault at $a-2$ likewise forbids extension one position farther left.

Maximal matches may overlap as **letter intervals**, but their sets of legal 20-starts are disjoint. For any $r\ge20$ the legal starts before entry are precisely the disjoint contributions $\max(0,L_i-r+1)$ from finite matches. Inserting periods adds legal 20-starts to the interior of one linked run at a time, with every adjacency at the joints preserved by the 21-test. The contribution to $N_r$ of lengthening match $i$ by $T_i$ is therefore $\min(T_i,\max(0,r-1-L_i))$. This also handles a single piece crossing several cuts.

## 3. How short can a crossing be?

For a rotation of $W$ at phase $p$, start north. Its displacement $d$ has coordinates $\pm2$. Project onto the signed axial height $h(z)=d\cdot z/2$ and denote its first 104 values by $u_{p,i}$ for $0\le i<104$. The transverse projection has range at most 10. Negating either height and rotating the starting pose covers all choices. In the axial direction the height at $104k+i$ is $4k+u_{p,i}$, with $-9\le u_{p,i}\le13$. Thus for $T\ge23$ the shortest possible rise of at least $T$ within a standard piece is

$$
 G(T)=\min_{p,i}\left(i+104\left\lceil\frac{T-u_{p,i}}4\right\rceil\right),
 \qquad G(T+4)=G(T)+104.
$$

| Required height $T$ | $G(T)$ | Minimizing phase | Minimum with terminal fault test |
| ---: | ---: | ---: | ---: |
| 23 | 361 | 101 | 369 |
| 24 | 370 | 101 | 372 |
| 25 | 371 | 101 | 447 |
| 26 | 452 | 20 | — |

The last column uses only a necessary local test. For each length $L$ in increasing order from $G(T)$, keep every phase that achieves the height. Test the $L+18$ standard letters beginning at that phase followed by the opposite of the next prescribed bit. Section 2 shows why this is forced. At each site the reads have to alternate. The verifier tests every shorter length and gives the first surviving fragment, even checking that a left fault can be appended in reverse. These are minima for the stated local tests. No existence claim about a globally clear marked trajectory attaining them is needed.

With the original margins, the geometric bound alone preserves all $N_r$ through $r=372$ under expansion from the clear representative. The terminal test and the 18 extra letters give $L_i\ge447+18=465$, so **all $N_r$ through $r=466$ are unchanged**. In particular, a compressed screen using $s=\min(k,466)$ can use the same cut budget as the 21-screen for $s\ge21$, since $N_{21}\le N_s$. To justify rejection first compress a hypothetically successful input using just the 21-screen, then expand back from the representative. One need not assume a shortened cut is still clear.

## 4. Optional smaller margins

Keep the candidate cuts $a+11\le c\le b-4$, so $c\ge11$. Use $(10,13)$ at marks. The contraction table still holds with its weak inequalities. For noncrossing pieces with axial drift the excursion toward the cut is at most 9 from the relevant endpoint. The transverse case requires more care since the full width 10 would reach a forbidden level.

At time zero there is enough room since $c\ge11$. A piece of one bit cannot reach the strip. At a noninitial mark $a=i+2$ with piece length at least two, the 21-start $i+1$ is legal. Take phase $p$ at $a$ from that good word. The 21-start $i$ is bad, so the letter at $i$ is the opposite of the prescribed letter at phase $p-2$. Otherwise its whole window would be standard. The local verifier finds just four phases at which a transverse height can depart by 10 from its starting value. For $p=15,29$ the forced first five bits from $i$ are 10001, and for $p=71,89$ they are 00000. In either case the fifth read revisits the first site with the same colour. Both are impossible. Thus every transverse noninitial piece has excursion at most 9. The smaller margins now suffice.

Single-endpoint phase tests on 125-step pieces leave 22 initial and 22 terminal phases, including 99 and 101 at both ends. These two phases still permit the axial height 13. These tests alone do not justify reducing both margins by another unit.

A noninitial crossing now has height change at least 23 and hence lies in a match with at least $369+19=388$ letters. An initial crossing starts at zero below a cut $c\ge11$, so it must gain at least 24 and its match has at least $372+18=390$ letters. The smaller margins preserve all counts through **$r=389$**.

## 5. Optional smaller cut budgets

Use the grouping in [the main proof](../NORMAL.md). A mark at height $z$ with margins $(10,13)$ excludes $[z-12,z+9]$, a total of 22 integers. In one group let $l$ be the first bad 14-start, $l+d$ the last, $M$ the number of its bad 14-starts and $K$ the number of assigned bad 21-starts. The 52 terminal words found by breadth-first extension reproduce the initial height range at most seven. Thus the exclusion count is at most $29+d$. If $l<7$, the bound $l+d+2$ on admissible excluded cuts is already sufficient, since $K\ge l+d+1$ and $d\le8(M-1)$. In what follows $l\ge7$, and $K\ge8+d$.

Call an assigned start before $l-7$ extra. If there is none, the two 14-windows at $l-5$ and $l+d+1$ are good. For $d=0,1,2$ join every such pair with the required overlap and check the five preceding good starts, the bad starts at both ends, and alternating visits. The marks are at all offsets $0,\ldots,7+d$ from $l-5$.

| $d$ | Candidates | Maximum height range | Excluded cuts |
| ---: | ---: | ---: | ---: |
| 0 | 2 | 3 | 25 |
| 1 | 4 | 5 | 27 |
| 2 | 2 | 4 | 26 |

For $d=0$ with extras, the bad 14-word has both 13-faces legal because the adjacent 14-starts are good. Only one of the 52 terminal words ends in such a word. Its assigned marks are at offsets $2,4,5,6,7,8,9,10,11$ from the earliest extra, with range three. The same bound of 25 cuts follows. For $d=1$ with extras, $K\ge10$ and $29+d=30$. For $d\ge2$, $29+d\le25(8+d)/8$. Whenever $M\ge2$ we have $29+d\le29+8(M-1)\le25M$. Summation proves that **uniform margins $(10,13)$** allow the budget

$$
 C=\min\bigl(25N_{14},\lfloor25N_{21}/8\rfloor\bigr).
$$

One further variant uses a different guard only for a mark immediately preceded and followed by marks one time step away. Its two pieces each have length one. Require just $h\le c-1$ or $h\ge c+4$. A single step cannot cross the strip between the two allowed sides, and these pieces have only one read each. Such marks therefore exclude just $[z-3,z]$. This test persists under expansion because the neighboring one-step pieces cannot be crossings of any cut.

For $d=0$ without extras the end marks differ by at most one height level on both diagonals. Interior marks have relaxed guards and their excluded intervals lie in the first end mark's ordinary excluded interval. With extras the only ordinary guards needed are at offsets $2,4,11$, whose height range is at most two. All interior relaxed exclusions fit inside the ordinary exclusion at offset 4. Thus at most 24 cuts are excluded for $d=0$. For $d=1,2$ use the preceding table if there is no extra, and $29+d\le3(9+d)$ if there is one. For $d\ge3$, $29+d\le3(8+d)$. This variant gives

$$
 C=\min(24N_{14},3N_{21}).
$$

The optional budgets require their matching cut tests. They cannot be substituted unchanged into a program that still enforces the original margins.

## 6. Other checks

* For two cuts on the same axis, expansion at the lower cut either translates both a higher cut and a mark or increases their separation. For cuts on opposite rays the separation cannot decrease. An expansion on the other diagonal leaves every height on this axis unchanged. Mark order and crossing indicators survive. The representative determines all coefficients once.
* A failed representative test is decisive only at the guaranteed cap. Starting from a successful original, each individual contraction keeps $N_{21}$ and the smaller counts fixed, and admits a new cut whenever another contraction is necessary. Every diagonal gap preserves its residue modulo four. Inverting the two diagonal coordinates therefore preserves integer points and all ties.
* For the simulator's infinite-tail test one residue class contributes the contacts at times $104(n-j)+i$ with $j\le n$. Their order is descending $j$, then ascending $i$. The full list alternates beginning in white. A truncated list is a suffix, so its first bit alone determines the required initial colour. A skipped test after a predicted disagreement does not skip any simulated read or any budget charge.
* The ray argument requires only one successful cut separating the entire seed from zero. Repeated expansion at that cut gives affine entry and eventual constancy for each fixed length separately. If no such cut exists, the nine-letter control bound forces the stated linear alternative. This does not decide entry for every seed.
