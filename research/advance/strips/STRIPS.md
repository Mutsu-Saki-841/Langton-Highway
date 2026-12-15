# One shape wins every window on the positive rays

This supplement proves a budget comparison on all the branches where the five-letter count grows. It uses the reader's suggestion to compare defect counts at a fixed five-letter budget. The simultaneous comparison below covers **all** lengths $r\ge6$ and all budgets $B\ge225$ on the specified rays. It makes no exclusion claim about cases not on these rays. In particular a sufficiently long window may reward a much more distant ordinary placement whose five-letter count is constant.

## Statement

The head starts at the origin facing north. A white read (0) turns it right and a black read (1) turns it left. It flips the cell and takes a unit step. East and north are positive. A mask $m$ has initial black cells $b+(x,y)$ for its set bits at positions $x+4y$, with $0\le x,y<4$. Set $v=(-2,-2)$. Let $W$ be the 104 reads on the blank grid from $t=9977$. The checker verifies that this is the first permanent onset and that the 104 length-20 factors have distinct phases. Write $E$ for the earliest time from which the reads follow a cyclic phase of $W^\infty$ forever. For any $r\ge1$, let $N_r$ count starts of length $r$ windows absent from $W^\infty$, with overlaps. The corresponding count over one turn of a cyclic word $C$ is $d_r(C)$.

The finite-support families considered here are as follows.

* The 17 short branches have the masks and base anchors in the constant table `SHORT` of [check_strips.py](check_strips.py). They move by $nv$ from those anchors for integers $n\ge0$.
* On the long ray the mask is `0x4238` at $(-146,-117)+(10q+j)v$ for $0\le j<10$ and $q\ge0$. The first placement at $j=7$ is treated separately from its ray certificate.
* We include 60 earlier placements on the short branch of `0x453A`, with $-60\le n<0$.

Call their union $\mathcal P$. The first two items are the positive rays of the square census, including the isolated $j=7$ point. Outside this explicit list there are other placements of the same masks, so claims about $\mathcal P$ should not be extended to every translation of these 18 masks without further proof.

**Theorem.** For every integer $B\ge225$, one placement uniquely maximizes $N_r$ among $X\in\mathcal P$ with $N_5(X)\le B$, simultaneously for all $r\ge6$. It is
```math
 X_B=\bigl(\texttt{0x453A},\,(-25,4)+(B-225)v\bigr).
```
It satisfies $N_5(X_B)=B$, $E(X_B)=220B-37653$, and
```math
 A_r(B):=N_r(X_B)=
 \begin{cases}
 d_r(V) B + C_r, &6\le r\le104,\\
 \min\{220B-37653,\ 116B+r-14489\}, &r\ge104.
 \end{cases} \tag{1}
```
The columns `dV` and `intercept` of [budget-coefficients.csv](budget-coefficients.csv) give the first line. Both lines agree at $r=104$. The first length attaining $E(X_B)$ is $104B-23164$. The formula holds already at the early anchor $(-25,4)$ with $E=11847$, $N_5=225$, $N_{10}=5112$ and first saturating length 236. The next earlier point $(-23,6)$ is not part of the assertion.

### The ordered strip argument

We detail the finite certification to make the quantifiers explicit. Each checked placement is simulated to $E+104$. Let $F$ be the set of read sites during the last 104 moves, $A,A'$ the black sets immediately before and after those moves, and $u$ the head displacement. The checker tests equal headings, $|u_x|=|u_y|=2$, a cyclic phase of $W$, and
```math
 \bigl(A\mathbin\triangle(A'-u)\bigr)\cap\bigcup_{i\ge0}(F+iu)=\varnothing .
```
The union is represented by its initial point along each forward ray modulo $\mathbb Z u$. Two points are equivalent exactly when their determinants with $u$ and their horizontal parities agree. The dot product with $u$ orders each class. These tests reproduce the same 104 steps translated by $u$, and preserve the field comparison on a forward-invariant domain. Induction proves permanence. The mismatch at $E-1$ versus $E+103$ proves minimality.

Write $h=-x-y$. At a short root take the strip $22\le h<26$, at a long root $65\le h<105$. Its width is $4k$ with $k=1$ or $10$. At both cuts the checker lists each crossing by the transverse coordinate $x-y$ at arrival, the arrival heading and the preceding nine bits. The first crossing comes after nine reads. All crossings, including repeated visits to a cut, are retained in chronological order. Every root has both complete logs equal. From $E-1$ on, the path stays wholly in one exterior, by the finite final block and the sign of $h(u)$. Initially the head is in the low exterior, all black cells in the high exterior, and the strip is white.

Keeping both the lower exterior with the old strip and a translated copy of the old strip with the upper exterior gives a trajectory for the anchor advanced by $kv$. At the common boundary the arrival heading fixes the direction of crossing, so the matched transverse coordinate determines the same arrival site. At each successive crossing the opposite side is resumed exactly where it was interrupted. Induction on the ordered crossings preserves local visits, colours and all reads. The two outside logs are retained once, and the strip log twice. Repeating this operation gives $M$ copies. The final mismatch occurs in the same exterior and remains the last mismatch relative to the unchanged infinite tail. Every added strip thus increases $E$ by its exact number of departures. The short increment is 220, the long increment 6912.

Each crossing ordinal at the two cuts represents one entry and one exit. Sending an entry to the exit ordinal of its excursion is a permutation. The exit goes to the entry of the same ordinal in the adjacent copy unless it meets an exterior. The cyclic words are read along the permutation. The short roots have two cycles of lengths 104 and 116, the first a phase of $W$ and the other a phase of one common word $V$. The long roots have four cycles carrying rotations of $W^{10}$ and one carrying a rotation of a common word $G$ of length 2752. Their counts are checked from the words themselves.

### Fixed gaps for arbitrary finite span

In this ordered two-cut setting, unit winding follows from time order alone. The [order theorem](WINDING.md) identifies every cycle as one consecutive run of ordinal labels and proves that starting at its least label minimizes the span. This removes the need for a separate winding hypothesis on such logs. The numerical checks below still compute winding directly.

The following argument works for every cycle whose signed winding has magnitude one. Fix a starting event for each cycle. For the data here it is the first read after the least-numbered entry of the cycle, with entries numbered from one. Write $s_i$ for the cumulative change of copy number preceding event $i$ on the lifted cycle, where $i=0,\ldots,L-1$ and $s_0=0$. Put $\varepsilon=s_L$, $a=\min_{i<L}s_i$, $D=\max_{i<L}s_i-a$, and $t_i=s_i-a$. The extremal offsets exclude the repeated starting event at $L$. Changing the start can change the span $D$.

With $\varepsilon=\pm1$, the infinite lifted path in the infinite strip array has events $(\lambda+t_i,i)$ where $\lambda$ ranges over the integers in steps of $\varepsilon$. Inside each turn $i$ increases by one. Every pair of a copy and an event occurs exactly once because $\lambda$ is determined by that pair. Restricting to copies $0,\ldots,M-1$, for $M\ge D+1$ the turns split into three ranges.

| Turn parameter | Retained events |
|---|---|
| $-D\le\lambda<0$ | $t_i\ge-\lambda$ |
| $0\le\lambda<M-D$ | all |
| $M-D\le\lambda<M$ | $t_i<M-\lambda$ |

Other turns are empty. The complete turns form a single contiguous word $C^{M-D}$. Contract this nonempty word to one vertex. In the first and third ranges, using respectively $\lambda$ and $\lambda-M$ as labels, the surviving events and their internal adjacencies are independent of $M$. A missing adjacent event connects to the exterior by the original boundary ordinal. Edges immediately before and after the contracted word are determined by the two events at the ends of a complete turn and their neighbors. Their connections to the partial turns or to the exterior are also fixed, including the case $D=0$. These rules hold in either traversal direction. The exterior logs stay fixed up to translation. Thus for $M> \max_C D_C$ the compressed path from the initial site has an invariant order of cores and invariant gap words. Increasing $M$ by one inserts a full turn into each core. This reasoning does not require $D=1$.

For each short root the least entry ordinals are 1 and 32 and both spans are 2. The windings are $+1$ for $W$ and $-1$ for $V$. For each long root the least ordinals are 1, 20, 51, 84 and 115, with all spans 1. The four standard cycles have two windings each way and the nonstandard cycle has winding $+1$. In the short families $M=n+1$, and in the long ones $M=q+1-\mathbf1_{\{j=7\}}$ whenever $M>0$.


### Matching intervals and exact formulas

For length at least 20, agreement with $W^\infty$ uniquely identifies the phase and the maximal matching extension. Distinct maximal intervals can overlap by at most 19 bits. Any finite one beginning before $E$ ends before $E+20$, since a 20-bit overlap with the permanent tail would make the match infinite. Therefore, writing $\mathcal L$ for the multiset of finite maximal lengths at least 20, the count at $r\ge20$ is
```math
 N_r=E-\sum_{L\in\mathcal L}(L-r+1)_+ . \tag{2}
```
The sign convention counts every window start including the last possible one in a match. The checker finds each interval from a run of consecutive 20-bit hits advancing one phase each time.

At a short base $i$, let $e_i,f_i,L_i$ be the values in [short-roots.csv](short-roots.csv) for $E,N_5$ and the length of the only finite maximal match of length at least 104. Write $P_i(r)$ for $N_r$ at that base and $\nu_r=d_r(V)$. For all $n\ge0$ we have
```math
 \begin{aligned}
 E_i(n)&=e_i+220n,\\
 N_r(i,n)&=P_i(r)+\nu_r n &&(5\le r\le104),\\
 N_r(i,n)&=e_i+220n-(L_i+104n-r+1)_+ &&(r\ge104).
 \end{aligned} \tag{3}
```
The growing maximal interval starts at 9977. Its length is $L_i+104n$. For the winning mask the same equations are also valid at every $-60\le n<0$.

For a long residue $j$, let $`e'_j,f'_j,I_j(r)`$ denote its values of $E,N_5,N_r$ at $q=0$, including the isolated starting point for $j=7$. The corresponding equations, with $g_r=d_r(G)$ and $\mathcal A=\{5229,5989,6005,6565\}$, are
```math
 \begin{aligned}
 E'_j(q)&=e'_j+6912q,\\
 N_r(j,q)&=I_j(r)+g_r q &&(5\le r\le104),\\
 N_r(j,q)&=e'_j+6912q-\mathbf1_{\{j=2\}}(242-r)_+\\
          &\quad-\sum_{a\in\mathcal A}(a+104(10q+j)-r+1)_+ &&(r\ge104).
 \end{aligned} \tag{4}
```

**Proof of (3) and (4).** Finite playback verifies the counts, maximal intervals and permanent tails for indices from 0 to 6, including the exceptional $j=7,q=0$. It also verifies every claimed earlier placement. Whenever all cores are present it checks their chronological intervals, their normalized event logs against the root copy by copy, the equality of gap words and the separate ownership of the standard cores by distinct long above-threshold matches. At index 5 each core has at least four complete turns. Insert one more turn in its interior, leaving at least a full period on both sides. For $r\le104$ the old starts, shifted if necessary, retain their entire $r$-words and the new starts contribute precisely the cyclic defect count. For the standard core its maximal match grows by the added period. Its endpoints remain maximal, and uniqueness of phases prevents a different match of length at least 104 from touching the insertion. The nonstandard cycles have $d_{25}(V)=116$, $d_{45}(G)=2752$. A match of length at least 104 touching the interior insertion would contain a forbidden internal word of length 25 or 45, since even the shorter of the two surrounding periodic margins has length at least 116. No such match is changed or created there. All asserted match lengths thus persist by induction, and (2) proves the long-window equations.

### Comparison under the five-letter budget

The cyclic increments satisfy $\nu_5=1$, $g_5=63$. On a short branch, (3) makes $N_r$ strictly increasing with $n$ for $r\ge6$. For $r\ge104$ the increment is at least $220-104=116$ even at a corner. The farthest permitted point on each feasible short branch has $n=B-f_i$. For $6\le r\le104$, the intercept for this branch is
```math
 c_i(r)=P_i(r)-\nu_r f_i.
```
Checking these 99 rows, the unique largest intercept $C_r$ always comes from `0x453A`, with `0x1437` always second and a minimum gap of three at $r=6$. Long residues have $g_r<63\nu_r$, so even allowing nonintegral leftover budget their values are bounded by
```math
 \nu_r B+\max_j\{I_j(r)-\nu_r f'_j\}.
```
The last constant lies below $C_r$ by at least 6946 throughout this range. The earlier placements on the winning branch use the same intercept.

For $r\ge104$, taking $n=B-f_i$ gives
```math
 \min\big\{220B+(e_i-220f_i),\ 116B+r+(e_i-L_i-1-116f_i)\big\}.
```
In both parentheses the unique largest value is attained at `0x453A`. The two winning intercepts are $-37653$ and $-14489$. In particular these comparisons apply across every saturation corner. For a feasible long residue
```math
 N_r\le E'_j(q)\le\frac{6912B-9606024}{63}
```
because $\max_j(63e'_j-6912f'_j)=-9606024$. Its coefficient is below 116 and its constant is less than either winning intercept. This completes the comparison and proves (1). At $B=225$ the earliest available winner has anchor $(-25,4)$. The word until $E-1$ differs from the one at the census base. The 60 earlier finite checks justify this extension. At the next anchor backwards, $(-23,6)$, the independent replay gives $N_5=451$ and $E=19081$. Hence the extension cannot continue to $B=224$.

### Consequences and limitations

For every fixed $r\ge6$, the full-square budget maximum is eventually exactly $\nu_r B+C_r$ with unique winner $X_B$. For $r\ge104$ put $C_r=r-14489$. This consequence also uses the square census, namely finitely many direct cases and ordinary branches with no nonstandard cycles. By the excursion increment formula their fixed-length counts are eventually constant, and hence are bounded uniformly over those cases. It does not permit choosing a single budget threshold valid for every $r$.

For the positive subset alone one has the uniform approximation
```math
 A_r(B)=d_r(V)B+\min\{r,104B\}+O(1),\quad B\ge225,\ r\ge6.
```
In particular, when $r/B\to\lambda>0$ its limiting rate divided by $B$ is $116+\min(\lambda,104)$. Other branches may change the full-square answer in this scaling. For example, an ordinary branch with several growing standard intervals contributes approximately one $r$ per interval when its anchor is chosen far enough. The long ray is never competitive on this budget despite its advantage in the radius-constrained problem.

The earlier finite upper bounds also yield useful sufficient budgets. For $11\le r\le21$ the high-onset screen in the main paper gives the respective upper bounds $196778,216939,234978,248580,259451,267644,273958,279510,284069,287815,291063$ outside the positive rays. Each is strictly below (1) at $B=3517$. For $22\le r\le104$, even the loose upper bound $320197+6(1456+r)$ for ordinary and finite cases falls short by at least 26 at $B=3100$. Neither threshold is claimed sharp.

### Reproduction

Run `python check_strips.py` in this directory with Python 3.10 or newer. Only the standard library is required. The script recomputes its reference word from the blank grid, reconstructs the 27 root certificates, verifies 189 positive-ray placements and 60 earlier placements, and compares its tables with the accompanying CSV files. The optional `--write` switch regenerates both tables. It does not rely on the census code or its tabulated trajectory values beyond the stated input identities, positions and proposed onset times. The implication for the full square requires the separate census.

