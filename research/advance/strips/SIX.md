# Independent check of the large-window transition

This note cross-checks the budget transition and specifies the scope of [check_six.py](check_six.py). The definitions, permanent-tail test, fixed-gap lemma and short-branch data are in [STRIPS.md](STRIPS.md). This argument uses the full square census to exclude other rays and finite representatives. It does not claim independent enumeration of all initial states.

For integer $B\ge3823$ and $r\ge104$, the exact maximum for the square domain under $N_5\le B$ is
```math
 M_r(B)=\max\{116B+r-14489,\ 6r+149078\}. \tag{1}
```
Writing $t=(116B-163567)/5$, the unique winner for $r<t$ is $X_B$ in the linked note. For $r>t$ the whole set of maximizers consists of
```math
 Y_n=\bigl(\texttt{0x597F},(-140,-123)+n(-2,-2)\bigr),
 \qquad n\ge \max(0,\lceil(r-1888)/104\rceil).
```
For $r=t$ take the union of the two lists. Ties are possible exactly for budgets congruent to 2 modulo 5 in this range.

## The six-cycle ray

The independent finite verifier checks all the data below by replaying $n=0,\ldots,7$. Each replay includes the mismatch at $E-1$, the entire future-ray field check, and the eventual location to the lower side of all the strip copies. The cuts at $80,84$ each have 158 crossings. The six cycles have standard words of length 104 and the following entries, signs and spans. Each start is chosen at the least entry ordinal in the cycle, counted from one.

| First entry | Shift | Span |
|---:|---:|---:|
|1|1|2|
|22|−1|3|
|55|1|2|
|86|−1|2|
|105|1|2|
|126|−1|3|

All 624 departures of the strip occur before onset. Thus $E(Y_n)=174156+624n$, with $N_5(Y_n)=3823$. For $n\ge3$ each cycle has at least one full turn in the lifted path. The checker compares the exterior gaps, copy logs, consecutive core intervals, and their distinct membership in maximal matches for each tested $n\ge3$. At $n=6$ there are at least four full turns on each cycle. Insert one turn inside each core, using one whole turn on either side as a margin. Each corresponding maximal match grows by 104. No other match of length at least 104 is changed, since one common subinterval of length 20 fixes a phase. This extends by induction the following list of lengths for all $n\ge0$:
```math
 104,\qquad a+104n\quad (a\in A),\qquad
 A=\{1887,3078,3792,4949,4951,6415\}.
```
The isolated length 104 must not be dropped at $r=104$. The length-count formula gives, for $r\ge104$,
```math
 N_r(Y_n)=149078+6r-(105-r)_+
              -\sum_{a\in A}(r-a-104n-1)_+.
```
This follows directly from $174156-\sum_{a\in A}(a+1)=149078$. At $r\ge105$ the cap $149078+6r$ is attained precisely when $r\le1888+104n$.

## Crossing and exclusion

Put $S=116B+r-14489$, $T=6r+149078$. Their crossing satisfies
```math
 105<t<104B-23164 .
```
Both inequalities hold at $B=3823$, when $5t=279901$, and persist since $0<116/5<104$. The right side is where the positive-ray maximum first saturates at its onset. Hence below $t$ it is exactly $S$. Above $t$ it is at most $S<T$, and at the crossing both lists attain equality. The one-unit correction to $T$ at 104 lies strictly below $S$.

Finite cases have $N_r\le320197<S(B,104)$, so they never interfere. Every remaining ordinary branch has $p=1,\ldots,5$ standard cycles before onset. The source of the final mismatch lies outside the strip and all crossing records preserve phase status. Each whole cycle therefore has the same status throughout. An ordinary turn of 104 steps changes $h$ by $\pm4$. In one period at most 54 moves go in either one direction, so its range in $h$ is at most 54. Its copy index has range at most $\lceil54/4\rceil=14$. Thus after $n$ insertions each of the $p$ cycles supplies a disjoint continuous standard word of at least $104(n-14)_+$ letters before onset. Allowing up to $r$ covered starts to be defective in each such interval and using the onset at its root, we have
```math
 N_r \le U_p+p(1456+r).
```
Here $U_p$ is the maximum onset at a root of the given type. For $p\ge1$ the difference between $\max(S,T)$ and this last bound is minimized at $r=t$, since $1\le p<6$. The table gives five times that difference at $B=3823$. Increasing $B$ by one increases the displayed difference by $116(6-p)>0$.

| $p$ | Roots | $U_p$ | Five times the gap |
|---:|---:|---:|---:|
|1|1740216|267238|801425|
|2|84866|180936|945754|
|3|7435|303350|46503|
|4|410|248584|33152|
|5|14|195472|11531|

The count for $p=6$ is exactly one, the $Y_n$ ray. This proves (1) and the list of maximizers. At $B=3822$ that ray is infeasible. For sufficiently large $r$ the positive-ray counts are bounded by their onsets at this fixed budget, finite counts are bounded, and all other ordinary rates are at most $5r+O(1)$. Thus (1) fails there, and 3823 is sharp for simultaneous validity over all $r\ge104$.

## Reproduction

From this folder run `python -B check_six.py --census ../../data`. Omitting the last two arguments uses the stated census bounds and performs just the eight replays and inequalities. The reaggregation loads only the tables for the shapes and branches, not the primary simulator or any prior verifier.

