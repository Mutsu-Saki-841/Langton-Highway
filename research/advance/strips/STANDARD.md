# Ordinary branches, from three copies down to the root

This note concerns the square census and the ordinary branches carrying only rotations of the 104-letter standard word $W$. Use the head, height and onset conventions of [STRIPS.md](STRIPS.md), the crossing tags of the [original paper](../../paper/langton.tex) and the ordinal-order strip construction there. All times of departures are integral. The index $n$ counts inserted strips, so the array has $M=n+1$ copies.

## 1. A direct geometric proof from $n=2$

The following lemma works for every certified array of width four whose cycles carry rotations of $W$, wind by one copy in absolute value and have constant pre-onset or periodic status. It does not require the square census to have any particular number of such cycles.

**Lemma.** For every $M\ge3$ each lifted cycle has one uninterrupted passage from one exterior to the other, of length at least $58+104(M-3)$. Increasing $M$ by one inserts exactly 104 consecutive letters of the corresponding periodic sequence into the middle of each passage. The chronological order of all passages and the intervening words are fixed. Periodic passages after onset leave the infinite tail unchanged as a word.

**Proof.** Extend a single cycle to the infinite array and choose its first phase to be phase zero of $W$. The copy label changes by signed unit winding over a turn. Each pair of event and copy is therefore reached once in the lift. The actual heights of these events change by the unit steps prescribed by the headings. At a seam this uses the matched arrival coordinate and heading. Write $u$ for height $h=-x-y$ relative to the lower cut. The strip array retains exactly $0\le u<4M$.

When the winding is negative replace $u$ by $4M-1-u$. This reverses the two exterior names and makes the height gain positive. Its unit steps are realized by rotating the headings by two quarter turns, which preserves the binary turning rule. In either case one period has net height gain 4. At phase zero the four starting headings north, east, south, west give net heights $0,-4,0,4$, so the normalized heading is west. Let $H(t)$ be the height from that heading and $H(0)=0$ for $0\le t<104$. After shifting the lift by whole periods we have
```math
 u(t+104k)=s+H(t)+4k,\qquad s\in\{0,1,2,3\},\quad k\in\mathbb Z .
```
The residue $s$ does not depend on $M$. A whole-period shift does not change any excursion label.

Put
```math
 i=1+\max\{t:u(t)<0\},\qquad j_M=\min\{t:u(t)\ge4M\}.
```
The two extrema exist by the positive drift. Taking the last or first solution in each of the 104 phase classes gives the complete four-row table.

| $s$ | $i$ | $j_3$ | $j_3-i$ |
|---:|---:|---:|---:|
|0|0|150|150|
|1|$-1$|149|150|
|2|$-2$|56|58|
|3|$-83$|55|138|

By periodic drift $j_M=j_3+104(M-3)$, hence $j_M>i$ for $M\ge3$. All the events from $i$ through $j_M-1$ lie inside the array. The preceding event has height $-1$ and the following event has height $4M$. Before $i$ every retained component returns to the same low exterior. After $j_M$ every retained component returns to the same high exterior. The ordering here is in the infinite lifted cycle.

When $M$ increases, the first group of components is unchanged and the final group is translated by 104 in lifted time and one copy in normalized height. Their attachment ordinals on the respective exterior boundaries stay fixed. The only growing component is the passage $[i,j_M)$, whose two boundary ordinals also stay fixed. The exterior logs are fixed up to translation. Contracting each passage therefore leaves the same labelled successor graph and the same path from the initial event, even when the chronological path visits different lifted cycles in an interleaved order. In the lengthened passage one may regard the 104 letters as inserted at any one interior cut by periodicity. The center gives at least 29 old letters on either side. This proves the lemma.

The lower bound on $M$ is needed by this particular argument. For $s=2$ one has $j_2=-48<i=-2$. The single-passage proof alone cannot infer stabilization at the root.

### Counting consequences and shared matches

Every pre-onset passage lies in one finite maximal interval matching $W^\infty$. It cannot share 20 letters with the permanent tail because phase is unique and there is a mismatch at $E-1$. The 29-letter margins ensure that every old or new match of length at least 20 meeting an insertion shares at least 20 letters with that same passage. Its phase is thereby fixed. The maximal interval containing the passage is extended by 104, with its endpoint mismatches unchanged. The same conclusion holds at a boundary of the one-sided word with the obvious one-sided maximality condition. Insertions in periodic passages leave the infinite suffix unchanged as a sequence from the new onset.

If one finite maximal interval contains $m$ distinct pre-onset passages, it grows by $104m$ in total. No other finite maximal interval changes length or chronological rank. In particular the number of growing maximal intervals need not be assumed to equal the number $p$ of pre-onset cycles. Through length 19 the corresponding old windows are unchanged and all inserted starts are standard. For $r\ge20$, if $A_\ell$ are the lengths of the finite maximal matches at $n=2$ and $m_\ell$ their numbers of passages, then
```math
 N_r(n)=E(2)+104p(n-2)-
 \sum_\ell (A_\ell+104m_\ell(n-2)-r+1)_+,\qquad n\ge2. \tag{1}
```
Here the indices are in chronological order, including intervals with zero passages. The observed lengths at $n=2,3$ determine the $m_\ell$ by subtraction. Equally well one may use any pair of successive indices starting at $n\ge2$.

For example, the uniform choice
```math
 n\ge 2+\max(0,\lceil(r-59)/104\rceil)
```
is sufficient to reach the eventual upper plateau at length $r$. Indeed every growing interval then has length at least $r-1$. Until that plateau the value is nondecreasing in $n$, since each added period can subtract at most 104 covered starts. A further consequence valid even for $n=0,1$ is
```math
 N_r(n)\le E(0)+p\min(104n,149+r).
```
For $n\ge2$ use $p$ disjoint passages of length at least $104n-150$ and count the contained windows. For the first two indices $104n\le149+r$ suffices. The earlier supplements used a looser bound that remains valid independently.


## 2. A certificate applicable already at the root

A second argument can avoid replaying the early insertions. It uses a cut chosen anew at each root. Suppose the initial head lies below the strip $c\le h<c+4$, all initial black cells lie above it, and **every departure inside that strip**, at time $t$, is centered in a matching 249-letter window
```math
 [t-124,t+125).
```
Here and below, interval endpoints denote times and the right endpoint is excluded. The condition applies also to the permanent orbit, where it holds automatically from $E+124$. It excludes visits at $E-1$ and at $E$.

Every strip departure belongs to a unique maximal match with at least 124 surrounding letters on either side. Distinct maximal matches overlap in at most 19 letters. In particular any match overlapping a strip departure and containing at least 20 letters must be the assigned one. This yields the following stronger form of the insertion rule.

**Interior-period criterion.** A finite maximal matching interval visiting the strip has exactly 104 strip departures. Inserting a strip preserves all maximal lengths of at least 20 except for these intervals, each of which gains 104. Their order and identities persist under every number of insertions.

**Proof.** On such an interval, positions 104 times apart differ by a fixed vector of the form $(\pm2,\pm2)$, with identical headings. This follows by following the prescribed turns for a period. Changing the start phase along this same interval simply cycles the 104 steps. The net height is $-4,0$ or 4. Net height zero is impossible, because the first strip departure would then have an earlier strip departure 104 positions back in the same interval.

Consider first net height 4. There is a first strip visit, and 104 positions before it the head lies below the strip. There is a last visit in a finite interval, and 104 positions after it the head lies above. Since the first and last 104 letters contain no visits, they lie wholly in their respective exteriors. In each residue class modulo 104 the successive heights proceed in steps of four. Exactly one height in the class belongs to the strip. For drift $-4$ exchange the two ends. The infinite matching tail, if it visits the strip, has a first visit and nonzero drift, and the same conclusion follows with the final side determined by the drift.

Each crossing of the lower cut in a matching interval of positive drift corresponds to a crossing of the upper cut 104 steps later. The converse shifts by $-104$. For negative drift the roles reverse. To see that all such translated crossings exist within the interval, take the adjacent strip departure. The 124-letter margins allow translation by 104 with at least 20 letters left on both sides of the translated departure. If a translated event is in the strip, the uniqueness of matching phase forces its 249-letter window to belong to this same maximal match. At the translated crossings the transverse coordinate $x-y$, arrival direction, nine preceding letters and phase modulo 104 agree. In particular the ordered logs agree separately on each such matching interval.

These interval-wise log comparisons imply the complete crossing-log comparison. The crossing events on a given interval belong to its central part, so the possible 19-letter overlaps do not mix their ordering. The periodic tail eventually stays wholly on one side. It has finitely many crossings in the nonzero drift case, and if its drift is zero there are no visits. The ordered strip insertion argument thus applies.

For completeness, mark the central portion of each visited matching interval, discarding the first and last 20 letters, with its own identifier and advancing phase. In the infinite interval discard only the first 20 letters. These marked portions are disjoint. Every crossing in such an interval and the two adjacent departures are well inside its marked portion. At a seam the matched arrivals retain their identifier and phase. All changes of identifier or between marked and unmarked portions occur outside the strip, where the original path is used once. Consequently each marked portion remains a contiguous block with the correct periodic phase and gains exactly its number of strip departures, namely 104. The infinite tail adds a period without any change to its infinite word. Unmarked letters remain in their original order. As a word, the extra period in a finite visited interval can be placed at an interior cut with at least 20 letters to either side. The same uniqueness reasoning as for (1) proves persistence of every endpoint and of all other finite maximal lengths. Repeating the strip gluing, with identifiers carried by each copy, proves the criterion for arbitrarily many insertions.

Each qualifying finite interval has length at least $124+104+124=352$, since it contains 104 distinct strip departures with the two outer margins. Its count of covered starts is therefore unaffected by saturation at every length up to 353 when a period is inserted. More precisely the extra 104 covered starts cancel the 104 units of onset increase for all these lengths. At $r=353$ this includes the possibility of an interval of length exactly 352 with no covered starts before insertion.

## 3. Checking the square census

The C++ verifier [check_ordinary.cpp](check_ordinary.cpp) uses the first-contact simulator and the future-ray field test of the original independent audit. It verifies each ordinary root's $E$, aligned tail start, $N_{10}$ and displacement. It uses neither the ordinary-ray profiles nor the budget solver's computed maxima.

For a root with black cells at heights at least $H$, the verifier tries $22\le c\le H-4$. Before time $9977+124$ the blank orbit has height below 22. Up to the earlier of the first contact and nonblank onset the reads coincide with the blank orbit. Every centered window lying entirely inside its periodic part agrees with $W$. The checker reuses the corresponding exact prefix heights and counts. It then scans through $E+247$, sufficient for the last center at $E+123$. The continuing word after $E$ is supplied by the checked tail phase.

The verifier maintains the longest matching suffix whenever it is at least 20, using distinct 20-letter phases. A hit continuing the previous phase extends the suffix, and a new hit begins one of length 20. Marking the height of each center whose suffix length at its right endpoint is below 249 excludes precisely the ineligible strips in the tested range. At each surviving cut the script also checks the pre-onset strip mass $104p$. The first successful cut suffices for the criterion of Section 2.

When no cut passes, the verifier uses the original certified strip. It replays $n=0,1,2,3$ and checks the same $N_r$ for $5\le r\le19$ and the full chronological list of finite maximal matches of length at least 20. Exactly $p$ entries must gain 104 at each increment, with all others unchanged. Section 1 extends those equalities from indices 2 and 3 to all larger indices. In this step the count $p$ refers to pre-onset cycles only. Some original certificates have an additional periodic cycle. The following table lists their incidences.

| Pre-onset cycles $p$ | Total cycles $p$ | Total cycles $p+1$ |
|---:|---:|---:|
|1|1723802|16414|
|2|50254|34612|
|3|7201|234|
|4|410|0|
|5|14|0|
|6|1|0|


### Full result

Of the 1,832,942 ordinary roots, **1,832,738** satisfy the interior-period criterion for at least one of the tested cuts. The remaining **204** require the four-index check and all pass it. In increasing order of $p$ their counts are $1,195,7,0,1,0$. The shortest growing match at index zero among those 204 roots has length 2926. There are no unresolved rows. See the [complete run summary](ordinary-run.txt), including the distribution of the first successful cuts.

At a successful cut the finite matching intervals that visit the strip are exactly the intervals of length at least 249 whose first and last departure heights are in opposite exteriors. Necessity follows from the criterion, and sufficiency from unit height steps. The native check counts these intervals, confirms there are $p$ of them and records the shortest length. Together with the four-index comparisons this gives the sharp minima below. Each example is replayed independently in Python at indices zero and one.

| $p$ | Shortest growing length | Roots at minimum | Example mask | Anchor | Onset | First increasing window |
|---:|---:|---:|:---:|:---:|---:|---:|
|1|6389|68867|0001|$(-139,-117)$|18266|6391|
|2|671|1|EF75|$(-141,-123)$|150038|673|
|3|1309|1|CCF8|$(-143,-119)$|100032|1311|
|4|2048|1|B5EA|$(-145,-120)$|102438|2050|
|5|2567|1|4F5E|$(-145,-119)$|195472|2569|
|6|1887|1|597F|$(-140,-123)$|174156|1889|

## 4. A single expression on every ray

**Root law.** For every square branch there are $p$ designated matching lengths $\ell_1,\ldots,\ell_p$ at its base, and the common formula
```math
 N_r(n)=N_r(0)+n\,d_r(C)+
 \sum_{i=1}^{p}\min\!\bigl(104kn,(r-\ell_i-1)_+\bigr)
 \qquad(n\ge0,\ r\ge1). \tag{2}
```
Use the following parameters.

| Branch | $k$ | $C$ | $p$ | Designated lengths |
|---|---:|---|---:|---|
| Ordinary | 1 | $W$ | 1 through 6 | The distinct growing matches found above |
| Short | 1 | $V$ | 1 | $L_i$ in [STRIPS.md](STRIPS.md) |
| Long residue $j$ | 10 | $G$ | 4 | $5229,5989,6005,6565$ each increased by $104j$ |

The growing intervals are distinct, but repeated numerical lengths are counted with multiplicity. For the long family $n$ means $q$ and the base is taken at $q=0$, including the directly checked point of residue 7. For a certified start at $q=1$ one instead adds 1040 to the designated lengths and resets the index there. For the extended short 453A branch one may likewise start at $(-25,4)$ with length 235. The ordinary increment $d_r(W)$ vanishes. The fixed match of length 104 on the ordinary 597F ray and the fixed match of length 241 at long residue 2 have no term in the sum, because they are already accounted for by $N_r(0)$ and do not grow.

To derive (2) for ordinary branches at $r\ge20$, subtract the maximal-match formula at the base from that at the new index. Each growing length $\ell_i$ gains $104n$ and all other lengths stay fixed. Use
```math
 x-(u+x)_++u_+=\min(x,(-u)_+)\qquad(x\ge0)
```
with $x=104n$ and $u=\ell_i+1-r$. At $r<20$ the finite or direct insertion checks give constancy, and all correction terms vanish. The same subtraction in (3) and (4) of [STRIPS.md](STRIPS.md) proves the formula for the positive families from length 104 onward, where the cyclic increments equal 116 and 2752. Through length 104 the corrections vanish and the direct cyclic formulas apply. All four-letter words occur, so the shorter cases also follow.

In particular **every window count on every square branch is nondecreasing from its root**. The nonstandard branches increase strictly from length five onward. For an ordinary branch let $\ell_{\min}=\min_i\ell_i$. The first index on its infinite plateau at length $r$ is
```math
 n_{\mathrm{flat}}(r)=
 \max\{0,\lceil(r-\ell_{\min}-1)/104\rceil\}.
```
The count increases strictly up to this index. Under a finite radius, if $n_{\max}$ is the largest allowed index and the root is feasible, all and only the indices $\min(n_{\max},n_{\mathrm{flat}})\le n\le n_{\max}$ maximize on this branch. For 597F the minimum length is 1887, giving the cutoff $r-1888$ in the ceiling. The expression vanishes at $r=1888$ and first increases at $r=1889$.

For every ordinary branch, $N_r(n)=N_r(0)$ through length **672**, and for every length
```math
 N_r(n)\le N_r(0)+p\min(104n,(r-672)_+).
```
The common length threshold is sharp. At length 673 the unique exceptional ordinary root is EF75 at $(-141,-123)$, where the first insertion increases the count by one. These conclusions include the branches with a post-onset strip cycle. Equation (2) also shows that the consecutive increments in $n$ never increase on any of the square branches, since each truncated linear term is concave.

## Reproducing the checks

Run in this folder with Python 3.10 or newer. The default Python run uses only local files and its reconstructed blank orbit. The second command also checks the exact composition and content digest of the square branch table and expands it under the scratch directory. The native check needs a 64-bit C++17 compiler and runs on one worker.

~~~sh
python -B check_standard.py
python -B check_standard.py --prepare
c++ -O3 -std=c++17 -pthread check_ordinary.cpp -o scratch/check_ordinary
scratch/check_ordinary scratch/branches.csv
~~~

On Windows use a corresponding compiler command such as

~~~powershell
zig c++ -O3 -std=c++17 check_ordinary.cpp -o scratch/check_ordinary.exe
.\scratch\check_ordinary.exe scratch\branches.csv
~~~

An optional final positive stride greater than one examines a sample only. For a proof use the full run with the verified file and no stride. The input source is ../../data/branches.csv.gz by default. The Python checker permits --source and --output overrides. The branch census and its original strip classifications supply the coverage and the certified arrays for Section 1. Neither program here re-enumerates the finite placements.

