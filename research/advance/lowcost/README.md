# Exact low costs and all equality cases of the affine bound

This audit classifies the square placements with $f=N_5\le3$ from the ant rule alone. In particular, it obtains their entry times without a prior bound on entry. The final section explains the additional inputs used to exclude higher costs in the global affine problem.

## Results

The ant starts at the origin facing north. White gives a right turn, black a left turn. Flip the color and move one unit after turning. The initial black set is nonempty and fits in a translated $4\times4$ square. Use its coordinatewise minima $(x,y)$ as anchor. Bit $i+4j$ of its mask means that $(x+i,y+j)$ is black, for $0\le i,j<4$. Thus the bottom row and the left column each contain a black cell. Placements are counted as actual sets in this fixed frame.

Write $W$ for the standard 104-letter highway word, $N_r$ for the number of overlapping starts whose $r$ letters are absent from $W^\infty$, and $E$ for the first time from which the reading is a phase of $W^\infty$. Put $V_f(r)=\max_{N_5=f}N_r$.

| $f$ | Placements | Largest $E$ | Its unique placement | First $r$ with $V_f(r)=\max E$ | First $r$ from which that placement always wins uniquely |
|---:|---:|---:|---|---:|---:|
| 0 | 409 | 678 | 0x1955 at $(-7,-7)$ | 79 | 9 |
| 1 | 3,196 | 717 | 0x2C0F at $(4,-8)$ | 79 | 22 |
| 2 | 20,084 | 911 | 0x18EC at $(1,-5)$ | 79 | 8 |
| 3 | 41,465 | 1,330 | 0xCEEB at $(-5,0)$ | 100 | 18 |

Let $Z$ and $C$ denote the placements in rows 0 and 3. For real $\alpha\ge116,\ \beta\ge6$, consider the maximum of $N_r-\alpha f-\beta r$ over placements and integer lengths $r\ge s$, where $s=1$ or $s=5$. Define

$$
 H_f(\beta)=\max_{s\le r\le100}(V_f(r)-\beta r),\qquad
 A(\beta)=\frac{H_3(\beta)-H_0(\beta)}3.
$$

The maximum is $\max(H_0,H_3-3\alpha)$. The following rules describe **all** maximizing placements.

* If $\alpha>A(\beta)$ use only cost zero. If $\alpha<A(\beta)$ use only cost three. Equality gives the union.
* At cost three the placement is always $C$.
* At cost zero the only placement is $Z$ for $\beta<b_s$. For $\beta\ge b_s$ all 409 cost-zero placements maximize whenever this cost wins.
* The values $(b_1,b_5)$ are $(388/15,297/8)$. The last $\beta$ for which cost three can win at some allowed $\alpha$ is $585/22$ for $s=1$ and $198/7$ for $s=5$.

For $s=1$ the possible numbers of maximizing placements are 1, 2, 409 and 410. They occur respectively at $(\alpha,\beta)=(116,6),(472/3,6),(200,40),(361/3,26)$. For $s=5$ the first three examples still work. The last possibility disappears since $297/8>198/7$.

At $(116,6)$, equality in $N_r\le116N_5+6r+559$ occurs **only at $C$ and only for $41\le r\le46$**. The counts there are $1153,1159,1165,1171,1177,1183$. For other placements with the same cost the respective maxima are $1103,1105,1107,1109,1111,1113$.

## Independent finite reduction

1. Generate the blank trajectory and verify its phase at time 9977 by the periodicity test below. The five missing binary words are 00000, 01010, 01110, 10001 and 11111. The scanner counts the entire missing set. The first four occurrences of 01010 on the blank trajectory end at times 230, 275, 277 and 322, with zero-based indices.
2. Any seed of cost at most three meets a blank read position by time 322 inclusive. Otherwise the first 323 readings agree with the blank readings by induction, giving four bad starts. Subtract each of the 16 square offsets from those blank positions. The union contains 195 possible anchors. Each has $2^{16}-2\cdot2^{12}+2^9=57,856$ normalized masks. Of the 11,281,920 pairs, 10,302,335 actually meet the blank prefix. All remaining pairs have already failed the test.
3. Simulate those 10,302,335 pairs separately from time zero. Stop on the fourth bad start or after 1536 readings. Require a proof of periodicity for **every** surviving pair. An inconclusive test would abort the scan. The scan takes 3,365,495,501 ant steps and 13,686,497 future comparisons, excluding the preliminary blank run. All 65,154 survivors pass.
4. For periodicity, let $S$ be the start of the final 104 letters. Check a cyclic copy of $W$, restored heading and a displacement $d$ with $|d_x|=|d_y|=2$. Let $B$ be the black set at $S$ and $B'$ that at $S+104$. For each position $z$ read in this tile, verify
   $$
   \mathbf1_B(z+jd)=\mathbf1_{B'}(z+(j+1)d)\qquad(j\ge0).
   $$
   The program reconstructs $B$ by reversing the parity of the tile visits on $B'$. The seed square and all visits so far fit in one recorded rectangle. Once $z+jd$ has left this rectangle both colors are white for this and every larger $j$. These comparisons give agreement with the shifted initial tile state on every future read. Induction on updates proves the infinite continuation. The scanner uses an array with coordinate range $[-2048,2047]$ on each axis. The 1536-step walks stay in range by unit speed. The blank walk and each comparison rectangle have explicit margin checks.
5. Extend the periodic suffix backwards while the letters 104 positions apart agree. At the first disagreement no earlier periodic suffix is possible. This gives the exact $E$. For each start before $E$ traverse the trie of the 104 cyclic shifts through at most 104 letters. The number of matched letters is at least $r$ exactly at a good start of length $r\le104$. Every start from $E$ onwards is good. This also checks the streaming count at length five. Since $N_r$ is nondecreasing in $r$ and bounded by $E$, the checked saturation and unique maximizer of $E$ prove the table for every larger length.

## Exact real slopes and nonredundancy

The proof for costs zero through three uses only [records.csv](records.csv). The saturation table permits the cap 100. For $f=1,2$ the respective minima over $s\le r\le100$ of

$$
 \max_{s\le t\le r}(V_0(t)-6t)-V_f(r)+116f+6r
$$

are 74 and 34 for either $s$. The cheaper competitor also has length at most $r$, so the strict gaps persist as either slope increases.

At fixed $f=0$ or $3$, the values of $\beta$ admitting a specified length $r$ form a closed interval. Its lower endpoint is the maximum of 6 and the slopes $(V_f(t)-V_f(r))/(t-r)$ for $t>r$. Its upper endpoint is the minimum of the same slopes for $t<r$, or $+\infty$ for an empty set. Empty intervals contribute nothing. Between successive finite endpoints $H_3-H_0$ is affine. It decreases weakly from 472, crosses 348 once at the stated rational cut and is constant on the final interval where both lengths equal $s$. These tests use exact fractions. Intersect the cost-three intervals with the range through that cut.

The remaining intervals of positive width are necessary. At an interior value $\beta>6$, take $\alpha=200$ for cost zero, or $\alpha=(116+A(\beta))/2$ for cost three. Each choice gives a unique winning triple $(f,r,N_r)$, even when many placements realize the triple. The following lengths describe the 21 necessary planes for $s=1$.

| Cost | Lengths | Placements for each triple |
|---:|---|---|
| 0 | 1 | All 409 of cost zero |
| 0 | 16, 17, 18, 21, 22, 23, 24, 25, 28, 29 | Only $Z$ |
| 3 | 23, 24, 25, 26, 28, 29, 31, 32, 34, 41 | Only $C$ |

For $s=5$, replace 1 by 5 and add 13, 14, 15 at cost zero and 22 at cost three. In both cases 17 additional triples can only tie at individual values of $\beta$. Their lengths are 19, 26 and 27 at cost zero, and 27, 30, 33, 35 through 40 and 42 through 46 at cost three. All have unique placements $Z$ or $C$ according to cost. [planes.csv](planes.csv) lists every interval, multiplicity and exact sample pair. The endpoints are inclusive. The column essential distinguishes strict exposure from a tie.

## Passage to the full square

This step uses the global coverage theorem for [the compact profiles](../global/data/) and the [positive-ray comparison](../strips/STRIPS.md). The independent scan itself uses neither. For nonnegative $\alpha$, subtracting $\alpha B$ from an at-most-budget optimum cannot improve the score obtained by charging the actual cost $f\le B$. Conversely each placement may be charged its own budget $B=f$. Thus the two suprema agree. For strictly positive $\alpha$ a lower-cost replacement with equal or greater count excludes equality for the discarded placement.

At $6\le r\le100$ the retained rows of cost at least four have $N_r-116f$ below $\max(V_0(r),V_3(r)-348)$ by at least 156. At $r\ge100$ each residual profile is bounded by an affine line $a+pr$. The maximum intercepts $a-116f$ in order $p=0,\ldots,6$ are

$$
 982,\ -12580,\ -14672,\ -21103,\ -36649,\ -106005,\ -294390.
$$

Hence $N_r-116f-6r\le382$ on this range, below 559 at $(f,r)=(3,41)$. These comparisons exclude all retained higher costs also at larger slopes. Any discarded row is covered at the same or a cheaper cost. A strictly cheaper replacement precludes equality, and a replacement of the same high cost has already lost. The lengths through five follow from the dictionary and $N_5=f$. The positive rays are bounded by the winning ray $X_f$ at the same cost. For $6\le r\le104$ its slope in $f$ is at most 116 and its intercept is negative. For $r\ge104$ it is bounded by $116f+r-14489$. These also lose strictly.

The slope restrictions for the full square are necessary. At $r=104$ the family $X_f$ has $N_{104}=116f-14385$ for all $f\ge225$. At cost 3823 the six-pass ray attains $6r+149078$ for every sufficiently large $r$ by choosing the placement far enough along the ray. The first family rules out $\alpha<116$, and the second rules out $\beta<6$.

For the separate fixed-length least-slope problem, the optional comparison also checks $7\le r\le104$. The top cost is three. The retained rows of costs at least four fall short by at least 15 and the lower costs by at least 20. At lengths 7 and 11 the two tied masks are 0xB2BD and 0xBEB9 at $(3,-4)$. The latter wins alone at lengths 8 through 10, the former at 12 through 17, and $C$ at 18 through 104. At longer lengths the $p=1,2$ lines and $r-14489$ all lie strictly below 982 at the **real** intersection $r=22085/3$ of 982 and $3r-21103$. Their slopes lie between zero and three, so none ever exceeds the maximum of those two lines. This argument is independent of integer rounding.

## Reproduction

Run in this folder with a C++17 compiler and Python 3.10 or newer. Only standard libraries are needed.

~~~sh
c++ -std=c++17 -O3 scan.cpp -o scan
python -B audit.py --run ./scan
python -B audit.py --global-tables
python -B audit.py --slopes 116 6
python -B audit.py --slopes 361/3 26
python -B audit.py --start 5 --slopes 116 198/7
~~~

The first audit compares both output streams with [records.csv](records.csv) and [run.txt](run.txt). Omitting the executable checks just the tables. The optional global comparison reads the two files short.csv and profiles.csv in the sibling global/data directory, and budget-coefficients.csv in the sibling strips directory. It checks the arithmetic conditional on the stated coverage and ray results. It makes no calls to the global query implementation.

In records.csv, kind best gives the top value, multiplicity, largest strictly smaller value (or $-1$ if absent) and the first winning placement in lexicographic order of mask, $x$, $y$. The row $r=0$ denotes $E$. Rows of kind owner list all winners for $6\le r\le104$ and the 409 cost-zero placements at lengths 1 and 5. Masks are decimal in this file. To regenerate the two scan outputs redirect its standard output to records.csv and standard error to run.txt as plain text. The switch --write-planes regenerates planes.csv.

