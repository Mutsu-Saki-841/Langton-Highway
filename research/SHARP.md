# Sharp radius for a common maximizer

This note strengthens the sufficient bound in [LONGWINDOWS.md](LONGWINDOWS.md). It uses a second set of **finite** window maxima to reduce the radius to its exact threshold. All definitions and conventions agree with the [paper](paper/langton.tex). The domain here is the 57,856 normalized nonempty shapes in a $4\times4$ square, with the ant initially at the origin facing north. The radius bound $\|b\|_\infty\le R$ applies to the lower left corner of the tight bounding rectangle. It does not constrain the individual cells or the head relative to the rectangle.

## The result

Put $Q=\lfloor(R-164)/20\rfloor$ for an integer radius $R$. At **every** $R\ge1664$, the unique maximizer of onset $E$ and of each defect count $N_r$, $r\ge5$, is the same placement

$$
 S=\{(3,0),(0,1),(1,1),(1,2),(2,3)\},\qquad
 b=(-164-20Q,-135-20Q).
$$

In the bit order $x+4y$ this is `0x4238`. Its onset is $180588+6912Q$. The exact counts on this placement, proved in [LONGWINDOWS.md](LONGWINDOWS.md), are

$$
 L_r(Q)=
 \begin{cases}
 I_9(r)+g_r Q,&5\le r<104,\\
 180588+6912Q-\displaystyle\sum_{a\in\{6165,6925,6941,7501\}}(1040Q+a-r+1)_+,&r\ge104 .
 \end{cases}
$$

Here $x_+=\max(0,x)$, and $I_9(r),g_r$ are the columns `N_j9_q0` and `d_G` in [long-law.csv](data/long-law.csv). The expressions agree at 104. The saturation length is $1040Q+7502$. The residue comparison in that note applies whenever $Q\ge0$. Its proof compares $Q$ with the hypothetical $Q+1$ on every competing residue and uses the positive margins in the CSV. The placement above is therefore the unique winner **on the long ray**. For $R<164$ only the first placements on other residues of this ray can occur.

The paper proves that $H(R)=180588+6912Q$ for all $R\ge864$, with strict inequalities against the other placements. For clarity, the bounds $C_A+AR/2$ on the step-one branches are strict at the top of the first interval $864\le R\le883$ compared with the winning onset at its bottom. On increasing $R$ by 20 the bounds gain at most 6,240, less than 6,912. The finite cases have $E\le320197$.

## Lengths 5 through 10

The finite replay list consists of all active near placements, individual ray prefixes and certified roots. Let $P_r$ denote its largest $N_r$. The inactive placements give the blank word, whose $N_r\le4542$ through length ten. For $r=5$ the blank count is 199. The table gives the first radius at which $L_r(Q)$ exceeds $P_r$ and the values before and after that step.

| $r$ | $P_r$ | $I_9(r)$ | $g_r$ | Last value below $P_r$ | First value above $P_r$ | Radius |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 8,630 | 3,992 | 63 | 8,591 | 8,654 | 1,644 |
| 6 | 34,715 | 16,214 | 250 | 34,714 | 34,964 | 1,664 |
| 7 | 67,408 | 31,785 | 521 | 67,213 | 67,734 | 1,544 |
| 8 | 109,416 | 51,515 | 817 | 108,705 | 109,522 | 1,584 |
| 9 | 145,469 | 68,447 | 1,096 | 145,167 | 146,263 | 1,584 |
| 10 | 173,750 | 81,873 | 1,324 | 173,229 | 174,553 | 1,564 |

The finite witnesses are `0x0CA3` at $(20,-5)$ for length five and `0xB2F3` at $(-92,-75)$ for lengths six through ten. See [maxima.csv](data/maxima.csv) and the per-shape [windows.csv.gz](data/windows.csv.gz). Every ordinary branch, meaning a step-one branch carrying only standard cycles, has constant $N_r$ at these lengths by the history test and the excursion formula. On the 17 short exceptional branches, $N_r\le B_r+d_r(V)R/2$ with $B_5=976$ and $B_r=20978$ for $6\le r\le10$. At $R=1683$ all six bounds are below $P_r$. For each subsequent increase of 20 they gain $10d_r(V)<g_r$.

Consequently for $R\ge92$ and $5\le r\le10$ the exact maximum is

$$
 F_r(R)=\max\{P_r,\ I_9(r)+g_r Q\}.
$$

If $Q<0$, the second term is merely a lower number and the first is attained. At $R=1663$ the unique onset maximizer gives $N_6=34714$ and loses to `0xB2F3` by one. Thus 1664 is necessary. For the remaining proof let $Q\ge75$, so $164+20Q\le R\le183+20Q$.

## Bounding standard excursions

Use the lifted event order in [LONGWINDOWS.md](LONGWINDOWS.md). Every cycle winds by one copy in one direction. Each standard cycle of a step-one branch makes 104 unit changes in $h=-x-y$ and ends four units above or below its initial level. Hence at most $(104+4)/2=54$ of these changes have either given sign. Its span in $h$ is at most 54. The copy index is the integer part of $(h-c)/4$, so its span $D$ is at most $\lceil54/4\rceil=14$. If $n$ strips were added, $M=n+1$ copies provide a single contiguous standard run of at least $(n-14)_+$ periods per standard cycle. This rounds the lower bound down by one period for simplicity.

The pre-onset status is constant along a cycle. The transition into the standard suffix is outside the strip and the crossing tags agree. On ordinary branches, $p=A/104$ is the number of pre-onset cycles, $1\le p\le6$. Removing $(n-14)_+$ full periods per such cycle leaves at most $E(0)+1456p$ other pre-onset starts. Inside each removed run only the last $r-1$ starts could be defective. On a short branch the same estimate removes one standard run and leaves $116n$ extra possible starts. Since $n\le R/2$, we get

$$
 \begin{aligned}
 N_r &\le E(0)+p(1456+r) &&\text{on ordinary branches},\\
 N_r &\le49799+1456+58R+r &&\text{on short branches}.
 \end{aligned}
$$

The latter have the further bound $N_r\le E\le49799+110R$.

## Lengths 11 through 103

At $Q=75$, $L_{11}=206038$ and $L_{22}=324017$. Both increase with $Q$, and $N_r$ is nondecreasing in $r$.

* On short branches, even $49799+1456+58\cdot1683+103<206038$. Each additional 20 in radius adds 1,160 to the bound and 1,509 to $L_{11}$.
* At lengths 22 through 103 the ordinary bound is at most $303350+6(1456+103)=312704$. Here 303,350 is the largest ordinary root onset in [radius.csv](data/radius.csv). All finite onsets are at most 320,197.
* At lengths 11 through 21, consider first individual cases and ordinary roots below 190,000. On each ordinary branch the count stabilizes by index nine as shown below. Hence $N_r\le190000+9\cdot624=195616$. For the remaining candidates we use the following finite calculation.

The [shape table](data/shapes.csv.gz) gives 270 masks with maximum finite onset at least 190,000. Replaying their 983,652 near placements and 136 individual prefixes gives respectively 801 and 11 above or at the cutoff. For ordinary branches the [branch table](data/branches.csv.gz) gives 31 roots at or above the cutoff. Their counts are constant from $n=9$ for all the lengths in this range. Indeed $n+1\ge 2\lceil(21-1)/4\rceil=10$ suffices by the excursion formula, and the increment vanishes. It suffices to test $n=0,\ldots,9$ on each branch. Those 310 tests use the exact predicted onset as a cross-check.

The [trie calculation](peaks.cpp) takes the longest matching prefix at each start, capped at 21. It also checks the six smaller lengths against the online census counters. The maxima over the three groups of screened candidates are as follows. Their smallest margin to the winning value is 9,260.

| $r$ | Screened maximum | $L_r(75)$ | $r$ | Screened maximum | $L_r(75)$ |
|---:|---:|---:|---:|---:|---:|
| 11 | 196,778 | 206,038 | 17 | 273,958 | 297,319 |
| 12 | 216,939 | 229,014 | 18 | 279,510 | 304,612 |
| 13 | 234,978 | 249,078 | 19 | 284,069 | 310,122 |
| 14 | 248,580 | 265,262 | 20 | 287,815 | 315,122 |
| 15 | 259,451 | 278,500 | 21 | 291,063 | 320,015 |
| 16 | 267,644 | 289,131 | | | |

## Lengths at least 104

The finite bound 320,197 and the short bound $49799+110R$ are smaller than $L_{104}=153468+2752Q$. Compare at $Q=75,R=1683$ and use $2200<2752$ for each additional block. For ordinary branches put $U_p=320197$ for $1\le p\le4$, $U_5=195472$ and $U_6=174156$, using the largest roots with $A=520,624$.

On $[104,1040Q+7502]$, the exact $L_r(Q)$ is concave in $r$. Its difference from $U_p+p(1456+r)$ is concave too, so check both endpoints. At $Q=75$ these are $r=104$ and $r=85502$, with $L_r=359868$ and 698,988. The smallest differences over $p$ are 33,431 and 3,084. They remain positive because the left difference increases by 2,752 and the right by $6912-1040p\ge672$ per increment of $Q$. At all larger lengths the candidate already has $N_r=H$, and strict onset dominance proves uniqueness. This completes the proof for every $r$.

## Checking the calculation

Run the following from the project root. The second command additionally replays the two finite witnesses and the long placements immediately on each side of the threshold, without strip insertion. It checks the latter two against the full spectrum through 104 and the four long match lengths.

```sh
python tools/sharp.py --at 1663 6
python tools/sharp.py --at 1664 6 --replay
python tools/sharp.py --at 1000000000000 1000000000
```

The [saved checks](data/sharp.json) record the constants and endpoint differences. The summaries are inputs to this checker. To regenerate the finite evidence, follow [REPRODUCE.md](REPRODUCE.md), including the full census, cycle classification, long-branch and high-onset calculations.
