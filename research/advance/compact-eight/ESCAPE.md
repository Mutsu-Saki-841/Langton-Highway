# A quadratic escape bound before permanent entry

This argument requires finite initial support. It imposes **no factor legality assumption** and allows infinite entry time. It is independent of the additive-score obstruction in [THEOREM.md](THEOREM.md).

## The finite-prefix bound

The ant reads its current colour, turns right on 0 and left on 1, flips, and advances. Let $W$ be the 104-letter word in [escape.py](escape.py). Let $E$ be the least time from which the readings are a cyclic phase of $W^\infty$, with $E=\infty$ if no such time exists. Write $P_j$ for the position before step $j$, $S$ for the initial black set, $m=|S|$, and $B_T$ for the black set at time $T$. Define

```math
d_T=\operatorname{span}_x(S\cup\{P_0,\ldots,P_T\})
    +\operatorname{span}_y(S\cup\{P_0,\ldots,P_T\}).
```

A span is maximum minus minimum. In particular $d_0$ is at most $4R$ when the support lies within $\ell_\infty$ distance $R$ of the initial position. Let $N_r(T)$ count all starts of nonstandard length-$r$ windows contained in the first $T$ readings, including overlaps.

**Theorem.** For every finite $T\le E$, putting $n=N_{21}(T)$ gives

```math
\begin{aligned}
d_T&\le d_0+7n+20,\\
3T-26(|B_T|-m)&\le237n+580,\\
6T&\le13(d_0+7n+22)^2-52m+474n+1160.
\end{aligned} \tag{1}
```

Every right side is increasing in $n$. For $T\le E+104$ the last inequality holds with the additional term $624$, by applying (1) at $\min(T,E)$. In particular, once a simulation exceeds the bound in (1) with its current defect count, permanent entry must have occurred earlier. Exceeding the version with $624$ allows a full period after entry to be read.

## How a failed standard prediction constrains the box

At any time $a<E$ take the longest prefix of the infinite remaining readings that is a factor of $W^\infty$. Its length $L$ is finite and positive. Choose any phase realising this prefix. The actual bit at $a+L$ differs from that phase's prediction. The site $P_{a+L}$ cannot have occurred at times $a,\ldots,a+L-1$, since both words are physical and a repeat would force the same bit. All positions through $P_{a+L}$ are exactly as predicted.

For this segment let $A$ contain all its positions, including the mismatch site. Let $K$ contain its starting point and all sites first read black in the matched segment. Adjoin the mismatch site to $K$ if the prediction there is white, since the actual first read there is black. Every site in $K$ already belongs to the old enclosing box at time $a$. Indeed a black site at time $a$ was either initially black or previously visited. Thus the increase of the width plus height of the old box is at most

$$
\operatorname{span}_x(A)+\operatorname{span}_y(A)
-\operatorname{span}_x(K)-\operatorname{span}_y(K). \tag{2}
$$

This holds also for any truncated prefix of this same prediction. The future mismatch is used to prove the bound, without needing to locate it during a simulation.

**Geometric lemma.** The quantity in (2) is at most 7. The argument is invariant under rotating the path by any number of quarter turns and translating it. In the frame of phase zero with the ant facing north, write $p_j$ for the two-sided standard path. A single period has displacement $v=(-2,2)$, returns to the same heading, and its 104 read positions lie in $[-8,0]\times[-1,4]$. Hence $p_{j+104}=p_j+v$. For a position with abscissa $x$ only periods $k$ with $-8\le x+2k\le0$ can meet it. Looking back four periods from each phase verifies alternating colours at successive visits. Every predicted black read has a preceding visit within 116 steps.

Start at phase $0\le i<104$. If $L\ge624$, the first black sites used in $K$ occur at offsets less than 116, so their coordinates and the starting point satisfy $x\ge-12,\ y\le8$. The mismatch site is fresh relative to the matched segment. Its predicted bit must therefore be white. Its location $p_{i+L}$ satisfies $x\le-12,\ y\ge11$.

For $L\ge728$, shortening by 104 preserves freshness. Any earlier visit to $p_{i+L-104}$ in the shortened segment would translate by $v$ into an earlier visit to $p_{i+L}$ in the full segment. Both lengths are at least 624. On adding that period back, the fixed first black sites are unchanged, the mismatch site moves by $v$, and the sum of the two spans of $K$ increases by 4. The same increase holds for $A$. Its maximum $x$ and minimum $y$ occur in the first 104 positions. Its minimum $x$ and maximum $y$ move by the period displacement, since the longer set is the union of its first period with the translate of the shorter set. Thus (2) is unchanged.

It suffices to check $104$ phases and $1\le L<728$ at fresh mismatch sites. The counts at values 0 through 7 are, respectively,

$$
1242,\ 3176,\ 4185,\ 3329,\ 2607,\ 2670,\ 1063,\ 20.
$$

Phase 13, length 63 attains 7 in this local test. This is not a claim that the constant of (1) is optimal. The standard-library check is

~~~sh
python -B advance/compact-eight/escape.py
~~~

A coarser radius estimate avoids the two-span computation. For $L<116$ the predicted path lies within $\ell_\infty$ distance 9 of its start. For $L\ge116$ both endpoints are in the old box, and no intermediate point can exceed their coordinate ranges by more than 7. In the phase-zero frame the maximum increase of $x$ over any interval is 7 and the maximum decrease of $y$ is 5. Both maxima can be checked on intervals shorter than 104 by deleting full periods.

## Charging segments to distinct defects

Proceed from time zero. If the remaining prefix has length at most 20, use it as one final arbitrary piece. Otherwise take the longest standard prediction just defined. If it reaches time $T$, stop with its possibly truncated segment. In the remaining case consume exactly the $L$ matched letters, leaving the mismatch as the start of the next piece.

Each nonfinal segment beginning at $a$ receives one bad 21-window. If $L<20$ use the window starting at $a$, which is bad by maximality. If $L\ge20$ use the window starting at $a+L-20$, ending at the mismatch. The 104 cyclic 20-letter factors are distinct, so those 20 letters force the predicted next bit in every standard continuation. These assigned starts lie in disjoint matched segments and all windows are inside the prefix. Thus at most $n$ segments are charged.

Each matched segment increases the two spans by at most 7. A final arbitrary segment increases their sum by at most 20. This proves the first line of (1). For any matched segment $u$ the deficit $`3|u|-26(\#0-\#1)`$ is at most 237. A full period contributes zero and the bound is obtained by checking all residues at all phases. The final arbitrary segment contributes at most $29\cdot20=580$. Summing these deficits proves the second line. The black set lies in the enclosing box. By the arithmetic-geometric mean inequality,

$$
|B_T|\le\frac{(d_T+2)^2}{4}.
$$

Substitution proves the last line. The same partition gives the coarser estimate $R_T\le R+9n+10$ in $\ell_\infty$ distance from the start, since coordinate axes alternate and 20 steps move by at most 10 in either coordinate.

## Consequences for shorter windows

The [fourteen-letter local bound](../local/LOCALITY.md) and the [nine-letter finite-prefix bound](../local/NINE-LINEAR.md) allow either of the following substitutions for $n$ in (1).

$$
n\le9N_{14}(T)+3,\qquad
n\le217m+351020\bigl(N_9(T)+1\bigr).
$$

For a fixed initial board with $E=\infty$ this yields

```math
\begin{aligned}
\liminf_{T\to\infty}\frac{N_{21}(T)}{\sqrt T}
  &\ge c,\qquad c=\frac{\sqrt{6/13}}7,\\
\liminf_{T\to\infty}\frac{N_{14}(T)}{\sqrt T}
  &\ge c/9,\\
\liminf_{T\to\infty}\frac{N_9(T)}{\sqrt T}
  &\ge c/351020.
\end{aligned}
```

In particular, a subsequence with $N_9(T)=o(\sqrt T)$ forces eventual entry. The nine-letter conclusion uses the cited finite-prefix inequality. It does not follow from a statement just about infinite nine-legal words.

## Bounded active support and zero upper Banach density

Consider an eight-legal trajectory with $\mu(t)\le M$ at every sufficiently late time, where $\mu(t)$ counts sites black at time $t$ that are visited at some time $j\ge t$. These are precisely the first black reads of the suffix, taken once per site. Assume there is no nonstandard periodic reading in which every suffix has cost at most $M$ and every eight-letter factor is standard.

Let $X_M$ consist of all infinite eight-legal physical words with this bound on every suffix cost. It is a compact shift-invariant space. A violation of physicality, legality or a suffix cost limit has a finite witness. It is countable, since each word is coded by its unique minimal set of at most $M$ first black sites at its start. The original trajectory after a finite prefix belongs to it.

Every invariant probability on this countable space is supported on periodic points. An atom has forward images of at least the same mass, so its forward orbit is finite. A point eventually entering a cycle from outside it has zero mass by invariance of the mass of that cycle and all its iterated preimages. Under the assumption, every periodic point is standard.

Consequently, for each fixed $r$ the upper Banach density of bad $r$-starts is zero, uniformly on $X_M$. Otherwise there are lengths tending to infinity and orbit segments with a proportion bounded away from zero. Their empirical measures have a weakly convergent subsequence on the compact space. The limit is invariant because shifting the segment changes only its two ends. The bad-start indicator is continuous, so the limit would assign it positive mass. This contradicts support on standard points. A fixed discarded prefix makes no difference to the density.

Thus a nonstandard trajectory under these assumptions would have zero upper Banach density of defects at each fixed length, yet still satisfy the square-root lower bounds above. In particular, intervals of arbitrarily large length with a positive lower bound on the proportion of bad nine-letter starts force the existence of a nonstandard periodic example under the same active budget. The argument neither bounds $\mu$ for general finite supports nor excludes all such periodic examples.

