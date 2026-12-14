# One extremal placement for every window length

*Supplement to “A five-bit test for unbounded defects in translated patches of Langton's ant”*

The ant starts at the origin facing north. It reads white as 0 and black as 1, turns right on 0 or left on 1, flips the cell, and moves one step. North is increasing $y$. Write $W$ for the 104-letter period of the blank orbit in the phase at time 9,977. Time starts at zero. The onset $E$ is the least starting time of a suffix equal to a cyclic phase of $W^\infty$. A defect of length $r$ is a start whose next $r$ letters are absent from $W^\infty$. Let $N_r$ count these starts with overlaps.

For integral $R\ge0$, maximize over nonempty initial black sets $b+S$ with $S\subseteq\{0,1,2,3\}^2$, $\min_S x=\min_S y=0$ and $\|b\|_\infty\le R$. Write $H(R)$ for the maximum onset and $F_r(R)$ for the maximum defect count. These are the square-domain maxima in the [main paper](paper/langton.tex).

## Simultaneous maximum theorem

The argument below uses only the original length-ten census for its finite upper bounds. An additional finite calculation in [SHARP.md](SHARP.md) establishes the optimal threshold of 1,664 in the main paper. The individual long-ray formulas derived here hold at every nonnegative index.

For every integer $R\ge26\,484$, put

```math
 Q=\left\lfloor\frac{R-164}{20}\right\rfloor.
```

The **unique** placement attaining $H(R)$ also uniquely attains $F_r(R)$ for **every** integer $r\ge5$. It has mask `0x4238` in bit order $x+4y$, with

```math
 S=\{(3,0),(0,1),(1,1),(1,2),(2,3)\},\qquad
 b=(-164-20Q,-135-20Q).
```

In particular,

```math
 H(R)=180588+6912Q.
```

For $5\le r<104$, take $g_r$ and $I_9(r)$ from columns `d_G` and `N_j9_q0` of [long-law.csv](data/long-law.csv). Then

```math
 F_r(R)=I_9(r)+Qg_r .
```

For $r\ge104$, let $A=\{6165,6925,6941,7501\}$ and $z_+=\max(z,0)$. Then

```math
 \begin{aligned}
 F_r(R)
 &= H(R)-\sum_{a\in A}(1040Q+a-r+1)_+\\
 &=153052+2752Q+\sum_{a\in A}\min(r,1040Q+a+1).
 \end{aligned} \tag{1}
```

Both formulas agree at $r=104$, where the CSV includes an extra check row. This proof gives a sufficient bound. At $R=26\,484$ the anchor is $(-26484,-26455)$, $H=9\,276\,780$ and $F_5=86\,900$.

**Two consequences.** For these radii the first length at which $F_r(R)=H(R)$ is exactly $1040Q+7502$. This follows from (1) and monotonicity of $N_r$ in $r$. Also, uniformly over all integers $R\ge1$ and $r\ge5$,

```math
 F_r(R)=\frac{g_rR}{20}+4\min(r,52R)+O(1), \tag{2}
```

where $g_r=2752$ for $r\ge45$. Indeed, $Q=R/20+O(1)$, and taking a minimum with $r$ cannot enlarge the error in its other argument. The shorter lengths form a finite set. For the finitely many smaller radii use $F_r(R)\le H(26484)$ and the boundedness of both terms on the right there. In particular, if $r\to\infty$ and $r/R\to\alpha$ as $R\to\infty$, the ratio $F_r(R)/R$ tends to $2752/20+4\min(\alpha,52)$.

## Inputs and scope

The proof uses the coverage, certified strip insertions and cycle types of the main paper. The new finite checks are in [longlaw.py](tools/longlaw.py). They use integer arithmetic and compare words and event sequences directly. They do not rerun the entire census.

* The finite list consists of the blank orbit representing all inactive placements, the directly enumerated near anchors, the individually treated ray prefixes and the certified branch roots. Throughout this list $E\le320197$ and $N_{10}\le173750$, using the [shape summaries](data/shapes.csv.gz) and the blank orbit.
* On a branch, let $n\ge0$ count added strips. The anchor advances by $k(-2,-2)$ per strip. Both initial coordinates are negative, so its radius increases by $2k$. Each strip has width $4k$ in the coordinate $h=-x-y$. There are $M=n+1$ copies of the root strip. A standard cycle carries a rotation of $W^k$. The $1\,832\,942$ ordinary square branches have $k=1$ and only standard cycles. Their onset increments are at most 624. The 17 short exceptional branches have $k=1$ and two cycles, one standard and one of length 116. Their root values satisfy $E\le49799$, $N_{10}\le20978$. Each additional strip increases $E$ by 220.
* The remaining ten branches belong to one ray of `0x4238`. They have $k=10$ and onset increment 6912. All 6,912 strip departures precede $E$. See the [branch profiles](data/cycles.csv) and [exceptional roots](data/exceptional-branches.csv).
* For a cyclic word $C$, let $d_r(C)$ count its $|C|$ cyclic windows of length $r$ missing from $W^\infty$. Write $\nu_r=d_r(V)$ and $g_r=d_r(G)$ for the [two nonstandard words](data/cyclic-words.csv). The 116-letter word $V$ appears in [Ke's six-cell construction](https://doi.org/10.5281/zenodo.23844674), and the 2,752-letter word $G$ in [imfinn's three-cell construction](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/WAVE.md). Finite comparison gives $g_5=63$, $g_6=250$, $g_{10}=1324$, $g_{11}=1509$ and $g_{45}=2752$. Every extension of a missing word is missing, so $g_r=2752$ thereafter. The short branches have exact increments $\nu_r$ for $r\le10$ by the recorded histories and the excursion formula in the paper.

## From a cycle to a contiguous word

We spell out how the chronological order changes when strips are inserted. A strip departure is an event. Index the copies from 0 to $M-1$ by increasing $h$. Every event in the root strip has one occurrence per copy. An excursion consists of all strip departures from one entry through the departure causing its exit. If that exit has crossing ordinal $j$, its successor in the neighboring copy is entry $j$, as the two boundary records agree in order. At an outer edge its successor belongs to the exterior instead.

Read one cycle of the excursion permutation starting at its least entry ordinal. Expand its excursions into $L$ individual events numbered $0,\ldots,L-1$. Let $\delta_i$ be the change of copy index on following event $i$ to its successor in an infinite array. It is zero within an excursion and $+1$ or $-1$ on exit. Put

```math
 s_j=\sum_{i \lt j}\delta_i,\qquad
 \epsilon=s_L,\qquad
 D=\max_{0\le j \lt L}s_j-\min_{0\le j \lt L}s_j .
```

The [cycle checker](cycles.cpp) verifies $|\epsilon|=1$ for every cycle. The lifted events, in order, have labels

```math
  (\epsilon z+s_j,\ j),\qquad z\in\mathbb Z,\quad 0\le j<L, \tag{3}
```

ordered first by $z$ and then by $j$. Indeed consecutive labels obey the successor rule including the last edge of each period. Each pair of a copy and an event occurs exactly once, since $\epsilon=\pm1$.

Keep indices in $[0,M-1]$. The $z$ for which every event of a period remains form an interval of $(M-D)_+$ integers. These full periods give **one contiguous subword** in the actual walk, since all their internal successor edges stay in the array. Call it the core. At most $DL$ events of this cycle lie outside the core. Each cycle consists wholly of pre-onset or wholly of periodic events. Within the strip the phase status cannot change, since the last mismatch at $E-1$ lies outside, and the matching boundary tags preserve status at the paired edges.

**Fixed gaps when $D=1$.** For $M\ge2$, each cycle has $M-1$ full periods and two partial periods in (3). To see the latter, let $s_{\min}=a$, so every $s_j$ is $a$ or $a+1$. The partial periods have $\epsilon z=-a-1$ or $\epsilon z=M-1-a$. The former retains exactly the events with $s_j=a+1$ in copy zero. The latter retains exactly those with $s_j=a$ in copy $M-1$.

Contract each consecutive core to one labelled vertex. In either partial period, adjacency of retained consecutive events depends only on the offset list. A missing neighbor sends the path to or from the corresponding exterior by its original crossing ordinal. At the end facing a full period, the edge is attached to the contracted vertex if the adjacent event survives, and to the exterior at that crossing otherwise. These descriptions include the case of a core entered directly from an exterior. Thus all edges after contraction are independent of $M$ when every cycle has $D=1$. The exterior logs are fixed up to translation by strip insertion. Following the resulting path from its fixed initial event gives the same order of cores and the same intervening words for every $M\ge2$. Increasing $M$ by one inserts one full turn of each cycle inside its own core.

## Exact counts on the ten long branches

For $q\ge0$ and $0\le j\le9$, write $t=10q+j$ and let $X_{j,q}$ denote the placement of `0x4238` at $(-146-2t,-117-2t)$. Its radius is $146+2t$. The onset is $e_j+6912q$, with

```math
 (e_0,\ldots,e_9)=(142388,125481,141339,128776,125320,
 143616,137776,149312,138972,180588).
```

Each branch begins at $q=0$ except $j=7$, whose first certified strip occurs at $q=1$. Thus $M=q+1-\mathbf 1_{\{j=7\}}$ on certified placements. The isolated $X_{7,0}$ is checked directly.

For each root, the two cuts are at 65 and 105. The finite calculation finds 145 matching crossings per cut and verifies $D=1$ on all five cycles. Four carry rotations of $W^{10}$, with two windings each way, and the fifth carries a rotation of $G$ with positive winding. By (3) and the fixed-gap argument, for $M\ge2$ the pre-onset word is

```math
 P_0 C_1^{M-1}P_1 C_2^{M-1}P_2 C_3^{M-1}P_3
 C_4^{M-1}P_4 C_5^{M-1}P_5,
```

with the $C_i$ in chronological order and the $P_i$ fixed for that residue. The suffix is unchanged as a word from onset.

### Counting by maximal matches

All 104 cyclic length-20 factors of $W$ are distinct. A matching interval of length at least 20 has a unique phase and thus a unique maximal extension in both directions. Distinct maximal matches overlap in at most 19 letters. A finite maximal match starting before $E$ extends at most 19 letters into the infinite suffix. Otherwise its alignment there would force agreement at $E-1$. Hence every matching start before $E$ at length $r\ge20$ belongs to exactly one such finite maximal interval, and every start of a window of length $r$ contained in a finite maximal interval is before $E$. If $\mathcal L$ is the multiset of their lengths, then

```math
 N_r=E-\sum_{\ell\in\mathcal L}(\ell-r+1)_+ . \tag{4}
```

A finite scan through $E+19$ suffices to identify these intervals. At each start up to and including $E$, look up the phase of its 20-letter window, if any. Consecutive hits belong to the same match exactly when the phase advances by one modulo 104. This also detects distinct matches overlapping in 19 letters.

### The four growing matches

For every $X_{j,q}$ the members of $\mathcal L$ of length at least 104 are

```math
     \{5229,5989,6005,6565\}+104(10q+j), \tag{5}
```

meaning that the same quantity is added to each entry. For $j=2$ there is also one match of length 241.

**Proof.** The checker verifies (5) on $0\le q\le6$ for every residue. At $q=5$ it locates the complete cores in the chronological word by (3). Each of the four standard cores lies in a different one of the four long matches. The checker compares the entire normalized event log of every copy against the root and verifies that the event indices of each core form an unbroken interval in time. It also compares the core order and all gap words across the tested arrays with $M\ge2$.

To pass from $q\ge5$ to $q+1$, insert one period within each core, with at least one complete period left on either side. This is possible since $M-1\ge4$. Inserting a standard period adds 1,040 letters to the maximal match containing that core. Its endpoints remain maximal because the added length is divisible by 104 and the flanking letters do not change. Any match of length at least 104 meeting the insertion site shares at least 20 letters with the core and hence belongs to this same maximal match. In the $G$ core every internal length-45 factor is absent from $W^\infty$. No match of length at least 104 can touch a site this far inside that core, before or after insertion. All other maximal matches of length at least 104 keep their lengths. The four distinct extensions persist, proving (5) by induction.

It follows from (4) and (5) that, for all $r\ge104$,

```math
 N_r(X_{j,q})=e_j+6912q-
 \sum_{a\in\{5229,5989,6005,6565\}}
 (a+104(10q+j)-r+1)_+
 -\mathbf 1_{\{j=2\}}(242-r)_+. \tag{6}
```

### The shorter windows

Let $I_j(r)=N_r(X_{j,0})$. For $5\le r\le104$,

```math
 N_r(X_{j,q})=I_j(r)+qg_r. \tag{7}
```

For $0\le q\le6$ this is a finite check. From $q=5$ onward, the same insertions used in (5) preserve the window at every old starting position, when positions after an insertion are identified by their translated times. Even the windows straddling the insertion see the same periodic continuation, since the shorter of the inserted periods has length 1,040. The newly inserted starts contribute exactly their cyclic defect counts. Only $G$ makes a nonzero contribution, proving (7).

The checker counts lengths 5 through 19 by looking up each start's longest matching prefix up to length 19, and uses (4) from length 20. The saved CSV lists $I_j(r)$, $\nu_r$, $g_r$ and the margin $I_9(r)-\max_{j<9} I_j(r)-g_r$. Its minimum is 746 at $r=5$.

## Comparison over the square

Let $R\ge26484$ and $Q=\lfloor(R-164)/20\rfloor$, so $Q\ge1316$ and $20Q\ge R-183$. Write $T=\min(r,52R)$.

**The ten residues.** For each residue the counts increase strictly with $q$. This follows from (7) at short lengths, and from (6) at large lengths since each unit increase in $q$ adds 6,912 to $E$ and at most $4\cdot1040$ to the subtracted terms. The best possible $q$ for $j=9$ is $Q$. For every $j<9$ the largest available $q$ is at most $Q+1$. Even allowing the latter value, $X_{9,Q}$ wins by the positive CSV margins through length 104. For (6), the onset advantage is at least

```math
 e_9-\max_{j<9}e_j-6912=24364.
```

At $q=Q+1$ each of the four match lengths for $j<9$ is larger than its counterpart for $(9,Q)$, so no corresponding loss in (6) can be smaller. The extra loss for $j=2$ can only increase the advantage. This proves strict dominance of residue $j=9$ for every $r\ge5$ and also for the onset.

**Onsets elsewhere.** The onsets on ordinary and short branches, and on all finite cases outside the long ray, are bounded by $320197+312R$. This uses $n\le R/2$ and the increment bound 624. At $X_{9,Q}$ the onset is at least $180588+6912(R-183)/20$, which is strictly larger throughout the range under consideration.

**Bounds from standard cores.** For any standard cycle of length 104, $D\le104$ since each step changes the copy index by at most one. It has a contiguous run of at least $(n-104)_+$ full periods by (3). From any such run of length $l$, at most $\min(r,l)$ defect starts are possible, since a window contained in the run matches. Outside the pre-onset part no starts need be counted.

On an ordinary branch let $p$ count the standard cycles before onset. Then $p\le6$ and the onset increment is $104p$ because each cycle has constant phase status. Taking $(n-104)_+$ complete periods in each such cycle leaves at most $E(0)+104\cdot624$ other pre-onset starts. Each selected run has length at most $104n\le52R$. Thus throughout the ordinary branches, including the finite cases by their smaller bound,

```math
 N_r\le320197+104\cdot624+6T. \tag{8}
```

On a short branch the one standard cycle precedes onset. Removing its $(n-104)_+$ full periods leaves at most $49799+104^2+116n$ pre-onset starts, by the onset increment 220. Thus

```math
 N_r\le49799+104^2+58R+T. \tag{9}
```

**Lengths 5 through 10.** For ordinary branches and finite cases $N_{10}\le173750$, using the vanishing ten-letter increment. The only possible five-letter defect on an ant orbit is `01010`, as in the [minimal-marker table of imfinn](https://github.com/imfinn/langton-two-black/blob/55d4e6d3c6ecb99f4271d34cc05aea12e2f1e8ae/positive_speed/MARKERS.md) and the main paper. Its starts differ by at least two. If the starts are $i_1<\cdots<i_s$ with $s>0$, then the ten-letter windows starting at $i_1$ and at both $i_j-1,i_j$ for $j\ge2$ are distinct defects. Therefore $N_{10}\ge2N_5-1$, so $N_5\le86875$. The long candidate has $N_5\ge3992+63\cdot1316=86900$. For $6\le r\le10$ its count is at least $N_6\ge16214+250\cdot1316>173750$.

For a short branch at $5\le r\le10$, the exact increment gives $N_r\le20978+\nu_r R/2$. The long candidate has $N_r\ge g_r(R-183)/20$. The difference is strictly positive since $g_r-10\nu_r\ge53$, $g_r\le1324$, and $53R-183\cdot1324>20\cdot20978$.

**Lengths 11 through 103.** The long candidate has $N_r\ge1509(R-183)/20$ by monotonicity and (7). At $R=26484$ this exceeds both (8) and (9) with $T\le103$, and its slope exceeds 58.

**Lengths at least 104.** At $X_{9,Q}$, (6) gives (1). Using $1040Q\ge52(R-183)$ in its second line yields

```math
 N_r(X_{9,Q})\ge \frac{2752}{20}R+4T+89807 .
```

Indeed, replacing each minimum by $T-52\cdot183$ gives constant term $153052-6912\cdot183/20>89807$. The difference from (8) is at least $(2752/20-104)R+89807-320197-104\cdot624>0$. The full short-branch onset bound $49799+110R$ is smaller as well. This completes the proof.

## Reproduction

Run from the project root using Python 3.10 or newer. The default check reads the published inputs and compares the reconstructed CSV with the saved one. The second command also evaluates the maximum at a specified radius and length. The third writes only the long-window table.

```sh
python tools/longlaw.py
python tools/longlaw.py --at 26484 5
python tools/longlaw.py --save
```

The script replays 70 placements independently of the C++ trajectory engine. For each one it checks the mismatch at $E-1$ and the translated-field condition of the paper on the entire future read set from $E$. A single period suffices to specify those future rays. For the ten strip roots it checks both complete crossing records, forms the permutation and measures each lifted span. The verification of actual insertions compares all core positions, all intervening words and the membership of the standard cores in the four long matches. The finite replays supply base cases and cross-checks. The lifted-path and maximal-match arguments extend the formulas to every translation on this ray. Exclusion of other shapes uses the main paper's finite census and certified cycle profiles.
