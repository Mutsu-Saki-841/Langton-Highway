# How much of the initial patch does the read word determine?

Consider nonempty initial black sets of width and height at most four, translated anywhere on the square grid. Keep the starting pose fixed at the origin facing north. East and north are positive. A hexadecimal mask has a black square at offset $(x,y)$ when bit $x+4y$ is set, and it meets both coordinate axes. A placement specifies the mask and its integer anchor. The complete read word determines all overlapping defect counts $N_r$ against the blank-grid highway and its first permanent onset $E$, as defined in [THEOREM.md](THEOREM.md).

The [inverse theorem](INVERSE.md) gives the sharp cost threshold 8012 for determining the placement from **any two distinct additional fixed window lengths** besides $N_5$. It also gives the lower threshold 6623 using the pair $(N_5,E)$. We now ask what happens if one can observe the entire word, and how a single extra window interacts with the onset.

## Three sharp thresholds

**Theorem.** For every $b=N_5\ge3796$, the observation $(N_5,N_6,E)$ determines the absolute initial placement uniquely. Consequently so do the entire sequence of defect counts and the infinite read word. The least such threshold is 3796 for all three observations.

At the same costs, $(N_5,N_{18})$ alone always gives the normalized mask. For an attainable observation the entire inverse image is either a single placement or exactly

$$
 \{(m,(x_0-2n,y_0-2n)):n\ge0\}.
$$

Thus the mask, transverse coordinate $x-y$ and parity $x\bmod 2$ are fixed. The full list of [139 half-rays](data/lanes.csv) includes their true starting anchors. Length 18 is the smallest extra length which suffices for this result at all $b\ge3796$. On **finite** fibres alone, $(N_5,N_{14})$ already gives the absolute placement, and 14 is the shortest such length.

The pair $(8011,255374)$ for $(N_5,N_{18})$ gives the half-ray with mask `0x8FB5` and starting anchor $(-127,-104)$. Adding $E=303350$ gives the unique anchor $(-143,-120)$. See the [tested commands and complete outputs](EXAMPLES.md). The [fast decoder](decode.py) takes only one [table](data/decoder.csv.gz) and supports arbitrarily large integers. An unattainable observation returns no placement.

## A fourfold ambiguity

The following four distinct placements have **the very same infinite read word**.

| Mask | Anchor | Optional additional black sites |
|---|---:|---|
| `0x4504` | $(-63,-37)$ | Neither |
| `0x8A09` | $(-64,-37)$ | $(-64,-37)$ |
| `0x8A18` | $(-64,-37)$ | $(-64,-36)$ |
| `0x8A19` | $(-64,-37)$ | Both |

The four common black cells are $(-61,-37),(-63,-35),(-61,-35),(-61,-34)$. In each case

$$
 E=139812,\qquad
 (N_5,N_6,N_7,N_8,N_9,N_{10})=(3795,15252,29552,47722,63421,75761).
$$

The [standalone script](direct.py) checks all four histories from time zero through 139916 reads and certifies permanent continuation from 139812 with displacement $u=(-2,2)$. Neither optional cell is a read site in that prefix. For each read site $z$ of the first permanent block and each optional cell $w$, it also checks that $w-z$ is not a nonnegative integer multiple of $u$. The entire infinite forward path avoids both. Thus optional black cells can be added or removed independently. This gives an obstruction to recovery by any statistic of the read word, even the entire collection of counts.

## Completeness of the high-cost inventory

Let $F_b$ be the fibre of placements with exact cost $N_5=b$. At costs $b\ge3795$, the active census outside the positive rays has 6415 isolated points and 139 ordinary roots. They are listed in [high.csv](data/high.csv), with decimal masks. The field `ordinary_delay` is zero for a point. For a root its value $d$ is positive, and the root represents all translations of its own placement by $n(-2,-2)$, $n\ge0$. Each such level has onset $e+nd$ and unchanged counts $N_5,\ldots,N_{10}$. There is no inactive placement at these costs.

For reconstruction, the first replay supplies one maximum $N_5$ per mask for its near set and a separate one for its far prefixes and ray roots. We revisit only the mask groups meeting the cutoff. A second, short certification of this inventory is available to anyone who has the published file.

1. The `check` mode of [high.cpp](high.cpp) verifies every supplied identity against the geometric near set or a certified far prefix or root. A fresh trajectory from time zero checks its onset and short counts. Every included far mask has all its starts and residues searched to the first valid cut.
2. [high.py](high.py) checks distinctness and the complete population counts separately at each cost for isolated and ordinary records. The independent full [histogram](data/counts.csv.gz) has been checked by two trajectory replays. Equality of finite cardinalities proves coverage of each group, regardless of the screening used to discover the rows.
3. At a specified cost $b$ add every feasible point from the 27 positive bases. A base with cost $f$ and step $a>0$ contributes exactly when $(b-f)/a$ is a nonnegative integer. Its anchor, onset and short counts follow from the [strip formulas](../strips/STRIPS.md).

All isolated points and ordinary roots have cost at most 8630. At higher costs only the positive levels remain. Their onsets are pairwise distinct by the short intercept comparison and the long upper bound proved in [INVERSE.md](INVERSE.md).

## Equal-onset test

Two ordinary rays of a common cost could share an onset only if $\gcd(d_1,d_2)$ divided $e_1-e_2$. None of the pairs at costs from 3795 onward passes this test. A fixed point of onset $E$ meets the ray progression exactly if $E\ge e$ and $d\mid E-e$, and then the ray level is uniquely determined. Two fixed points can be compared directly. A ray has positive step, so distinct levels of the same ray never share an onset.

The [list of equal-onset pairs](data/equal-onsets.csv) consequently contains every possible ambiguous pair for $(N_5,E)$ throughout this cost range. It is finite even though some of the fibres are infinite. Each row contains the actual two anchors at the common onset, including the selected levels of ordinary rays.

For every such pair, [equal-profiles.csv.gz](data/equal-profiles.csv.gz) gives the counts through length 104 and the list $\mathcal L$ of all finite maximal standard matches of length at least 104. For larger $r$ use

$$
 N_r=E-\sum_{L\in\mathcal L}(L-r+1)_+.
$$

The difference of two profiles is affine between consecutive knots $L+1$ in the union of the two lists. On each interval either all lengths give equality, none do, or an integer division identifies the sole length of equality. After both profiles saturate the difference is constant. The same method applies later to profiles with different onsets.

The [equality intervals](data/equal-lengths.csv) are inclusive, with an empty last length denoting an unbounded interval. Pair numbers index [equal-onsets.csv](data/equal-onsets.csv) from zero. For a chosen set $S$ of additional lengths, the ambiguity threshold is one above the largest cost of a pair whose union of equality intervals contains $S$. Such a pair always exists at cost 3795. The rule applies also to $S=\varnothing$ and to infinite $S$.

Exactly 16 unordered pairs at eight costs pass the onset test. Six pairs belong to the four indistinguishable placements above. All ten others are separated by each of $N_6,\ldots,N_{10}$. This proves the threshold 3796 for $(N_5,N_6,E)$. For any individual placement, $N_r=E$ once $r\ge E+104$. Hence $E=\lim_{r\to\infty}N_r$. Having all the counts provides the three observables, and the read word provides every count. The four tied words give the common lower bound.

### A single additional count with the onset

For completeness the [least thresholds](data/triple-laws.csv) for the triples $(N_5,N_r,E)$ are as follows.

| Additional length $r$ | Least cost threshold |
|---|---:|
| 6–6520 | 3796 |
| 6521–299814 | 3797 |
| 299815 | 4002 |
| 299816–392345 | 3797 |
| 392346–442161 | 4002 |
| 442162–937171 | 4481 |
| 937172–1125649 | 5298 |
| 1125650 and above | 6623 |

The exceptional one-length increase comes from cost 4001. The placement `0x1437` at $(-7565,-7539)$ and `0xE256` at $(-6690,-6671)$ share $E=841471$. Their lists of maximal match lengths at least 104 are $(392345)$ and $(345247,346912)$. The resulting profiles agree at $r=299815$ with value 748940, differ at each adjacent length, and agree again from $r=392346$ onwards. The standalone script searches the read strings directly for the exceptional equality and both adjacent inequalities.

## Why length 18 suffices up to a half-ray

For a high ordinary root take its first ten levels $n=0,\ldots,9$. The [forward observer](high_profiles.cpp) independently computes every count from 5 through 19 at each of the 1390 placements. The counts for a given root agree at all ten levels. By the [excursion theorem](../../paper/langton.tex) the count increment is zero on the ordinary cycles for $n+1\ge 2\lceil(r-1)/4\rceil$. At $r\le19$, $n=9$ is already sufficient. Thus every level has the observed vector. The same observer checks the isolated points individually, including all far prefixes.

For each $3795\le b\le8630$ and $6\le r\le19$, group the eligible placements by their value of $N_r$. Keep an ordinary root as a single record representing all of its levels. Accept a group if it is a singleton fixed point, or if it contains precisely one ordinary root $(m,x,y)$ and, for some $j\ge0$, exactly the other records

$$
 (m,x+2i,y+2i),\qquad 1\le i\le j.
$$

In the second case the set starts at $(x+2j,y+2j)$, before the certified ray root. At length 18 all 139 ordinary roots belong to groups of this form. Each absorbs between 3 and 40 earlier isolated placements, 3063 in all. The affine onset increment is guaranteed from the certified root. The decoder checks the onset of each preceding placement separately.

At every length except 11, the final failure involves two distinct masks. At 11 the short pair `0x1CE8` and `0x1CFB` persists forever. For costs above 8630 there are only positive levels. The [short intercept and long-branch comparisons](INVERSE.md) give distinct scores there at every other length in this range. The resulting thresholds are sharp both for identifying the mask and for the stronger half-ray description.

| $r$ | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| First cost | 4296 | 4195 | 4149 | 4003 | 4345 | none | 4184 | 4759 | 3837 | 4152 | 4707 | 4374 | 3796 | 3796 |

[lane-laws.csv](data/lane-laws.csv) gives a pair of masks and positions at each obstruction, using 8630 as one example at length 11. For instance, at 3836 two different masks, `0x3CDB` at $(-39,-18)$ and `0x50E1` at $(-70,-52)$, both give $N_{14}=109175$. This cost belongs to an infinite fibre. It explains why the finite-fibre result at length 14 does not extend to the whole domain.

## Finite fibres and arbitrary lists of lengths

Restrict now to finite $F_b$ for $b\ge3795$. The [ordering of the first 17](ALL-LENGTHS.md) excludes every tie between a short positive point and any lower point. Within the first 17 the only possible ties occur at length 11 or $104b-47114$, and they involve different pairs. Thus no pair of short placements agrees at two distinct lengths.

Of the 6415 isolated points, 2966 lie on finite fibres. Their [profiles](data/finite-profiles.csv.gz) and the optional long positive point give 4908 unordered pairs to compare below rank 17. The [equality table](data/finite-pairs.csv) records all 623 pairs with at least one length of equality. Six of those pairs have infinitely many equal lengths, precisely the four-way tie at cost 3795. [verify_spectra.py](verify_spectra.py) independently expands the profiles by integer forward differences and makes 29,723,170 lower-pair comparisons, plus 6,581,443 comparisons for the equal-onset test. It checks every individual length through joint saturation and the eventual constant.

For a fixed single extra length, the [finite-fibre thresholds](data/finite-summary.json) through length 13 are 4296, 4195, 4149, 4003, 4345, none, 4184 and 4759 in order from length 6. The next two lengths both give 3796. This proves the shortest-length assertion. More generally, [finite.py](finite.py) computes the exact threshold for any prescribed finite nonempty set of extra lengths from the equality table and the two short-ray ties.

One can also require recovery for **every choice** of $k$ distinct additional lengths, simultaneously across finite fibres. For $k\ge2$ the sharp threshold is one above the largest cost with an additional pair agreeing at $k$ or more lengths. For $k=1$ there is no global threshold because of the two short-ray ties. The first row below excludes these two ties and gives the last possible *additional* collision.

| Number $k$ | Sharp threshold | Last obstructing cost | Pair of masks | Shared lengths witnessing the bound |
|---|---:|---:|---|---|
| 1, apart from the intrinsic ties | 5711 | 5710 | `0x1DB3` and `0xFF77` | 239 |
| 2–3 | 5090 | 5089 | `0x807C` and `0x9ED1` | 26, 1047, 4816 |
| 4–407 | 4018 | 4017 | `0x861A` and `0x9B82` | 281–687 |
| 408–753 | 3943 | 3942 | `0x2DFB` and `0x6993` | 2176–2928 |
| At least 754 | 3796 | 3795 | `0x4504` and `0x8A09` | Every length |

The classification is particular to finite fibres. At the infinite cost 8011, for example, no fixed finite collection of defect counts can identify the absolute translation on the ordinary ray. The onset is an additional measurement with a different role.

## Verification

The [reproduction guide](README.md) explains the two full scans, the high-cost inventory, the profiles and the fast decoder. The commands below check the mathematical tables from the project root. The first two reconstruct all 24 distinct equal-onset trajectories and all 930 distinct placements in the additional finite-fibre collisions.

```sh
python -B advance/budget/high.py --replay --threshold 299815
python -B advance/budget/finite.py --replay --threshold 14
python -B advance/budget/verify_spectra.py
python -B advance/budget/lanes.py
python -B advance/budget/test_decode.py
```
