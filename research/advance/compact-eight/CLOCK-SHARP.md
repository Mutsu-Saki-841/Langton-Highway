# A shorter exponential scale from eleven forbidden sequences

This continues the hand proof in [CLOCK.md](CLOCK.md). The setting, conventions and comparison with Hao Ke's [integer clock](https://www.kehao.me/papers/langtons-ant-clock/) are the same. All colourings and initial headings are allowed. The proof here uses eleven explicit impossibilities involving at most eighteen consecutive step directions. The checking script is optional.

**Theorem.** Let $\alpha=(3+\sqrt{17})/4=1.780776406\ldots$, so $2\alpha^2-3\alpha-1=0$. The maximum number of updates before leaving an $n$ by $n$ square, including the exit move, satisfies
```math
 S(n,n) \ \le\ 5400\,\alpha^n .
```
The constant is deliberately coarse. The estimate uses the critical base itself, with no factor of $n$ multiplying the exponential. A separate [finite certificate](../clock/verify.py) gives the smaller constant 18.

## 1. Run notation

Fix the diagonal level $s=x+y-c$ or its negative. Write down the signs of the successive unit changes of $s$, including the incoming sign for the initial state. The incoming edge is specified by the initial heading. Thus $T$ reads give a string of $T+1$ signs. Each change from $+$ to $-$ gives a peak, and each change from $-$ to $+$ gives a valley. A run of identical signs gives a slope. A string of digits denotes the successive lengths of runs in a **factor** of the sign string. For instance 4213 denotes $++++--+---$ or its global negative. The end runs of a factor can be cut from longer runs. Its interior runs have the indicated exact lengths.

The following strings of run lengths and their reversals are impossible.
```math
\begin{array}{c|l}
\text{number of steps}&\text{run lengths}\\\hline
6&33,\ 222,\ 1221,\ 11211\\
10&4213,\ 23212,\ 1132111\\
14&421124,\ 313214,\ 2132132\\
18&42113214
\end{array} \tag{1}
```

There is a single check for every entry. Start with a positive step along the first axis and alternate the axes. Count the signs on the two axes separately. The site just after the first step and just before the last step is the same, with no intervening visit to it. The first two signs have the same product as the last two. This forces equal colours at consecutive visits to the site by (1) of [CLOCK.md](CLOCK.md), a contradiction. For example the interior steps in 4213 have signs $+++--+--$ with equal numbers of each sign on each axis and no earlier return. Changing the starting axis or negating all signs preserves the check. So does reversing the order, since the two visits exchange roles.

## 2. A weighted inequality between peaks and valleys

Let $W_h>0$ for $h\in\mathbb Z$ satisfy
```math
 W_{h+1}\le\tfrac95 W_h . \tag{2}
```
Give a valley of height $h$ a budget $2W_h$ and a peak of height $h$ a cost $W_{h-1}$.

**Lemma.** After exempting at most twelve peaks, the total peak cost does not exceed the total valley budget.

Connect consecutive extrema when the slope between them has length one or two. Call a connected group a block and write its internal slope lengths from left to right. Blocks are separated by a slope of length at least three, called a long slope. The first and last blocks may lack a long slope on one side.

Inside a block there are no consecutive twos by 1221, since there is at least one step on each side of the two slopes. A two between two ones is impossible by 11211 for the same reason. Hence a block with at least two internal slopes consists of ones, with an optional two at each end. A single extremum or a block with just the slope 2 can occur only at the boundary, by 33 and 222 respectively.

### Counting within a block

The following tables give the budget left after paying that block's own peaks. In a row of the table, the string of slopes can also be reversed. The notation $1^k$ denotes $k$ ones. When both ends are peaks, all valleys of the block have the same height $h$. Put $X=W_h,\ Y=W_{h+1}$. The three possibilities are

| Internal slopes | Range | Remaining budget |
|---|---:|---:|
| $1^{2l}$ | $l\ge1$ | $(l-1)X$ |
| $2\,1^{2l+1}$ | $l\ge0$ | $(l+1)X-Y$ |
| $2\,1^{2l}\,2$ | $l\ge1$ | $(l+2)X-2Y$ |

Consequently just two types here can have a deficit. Write $A$ for 21 and $B$ for 2112, in both cases with peaks at both ends. Their deficits are at most $(4/5)X$ and $(3/5)X$, respectively. Exempt all the peaks of such blocks among the first two or last two blocks. Exempt also the peaks of the boundary cases with zero slopes or just the single slope 2. This uses at most four blocks with at most three peaks each. Every remaining $A$ or $B$ has at least two blocks on each side.

In a block with a valley endpoint, start at that endpoint and let its height be $h$. As before $X=W_h,\ Y=W_{h+1}$. Write $Z=W_{h+2}$ and $D=W_{h-1}$. The table for two valley endpoints is

| Internal slopes | Range | Remaining budget | Other endpoint weight |
|---|---:|---:|---:|
| $1^{2l}$ | $l\ge1$ | $(l+2)X$ | $X$ |
| $1^{2l+1}\,2$ | $l\ge0$ | $(l+1)X+2D$ | $D$ |
| $2\,1^{2l}\,2$ | $l\ge1$ | $4X+(l-1)Y$ | $X$ |

The table for a valley followed by a peak endpoint is

| Internal slopes | Range | Remaining budget |
|---|---:|---:|
| $1^{2l+1}$ | $l\ge0$ | $(l+1)X$ |
| $1^{2l}\,2$ | $l\ge1$ | $(l+2)X-Y$ |
| $2\,1^{2l}$ | $l\ge1$ | $2X+(l-1)Y$ |
| $2\,1^{2l+1}\,2$ | $l\ge0$ | $2X+(l+1)Y-Z$ |

All entries follow by counting peaks and valleys at the displayed levels. Inserting two consecutive ones adds a valley and a peak one level higher than it, increasing the remaining budget by that valley's weight.

Let an endpoint valley reserve part of its block's remaining budget for a possible request across the adjacent long slope. Measured in units of the endpoint weight, take the following amounts. Read slopes starting from that endpoint.

| Condition | Reserve |
|---|---:|
| First slope 1, except blocks 1 and 112 | $3/2$ |
| First slope 2, except block 212 | $11/10$ |
| Block 1 or 112 | $4/5$ |
| Block 212 | $1/2$ |

The tables allow both endpoints to reserve their amounts simultaneously. For the second row of the two-valley table, $(3/2)X+(11/10)D\le X+2D$ by $X\le(9/5)D$. In the last row of the one-valley table at $l=0$ the amount available is $2X+Y-Z\ge 2X-(4/5)Y\ge(14/25)X$. The other rows give the listed amounts directly using (2).

### Paying for the two exceptional types

Take each remaining block $A$ or $B$ separately. Below we always look outwards across a long slope to an endpoint valley. A request at a given endpoint can come only from its own adjacent long slope.

**Type $B$.** The two exterior slopes cannot both have length at least four, by 421124. Pick a side of length three. The valley reached there has height $h-1$ because the two end peaks of $B$ have height $h+2$. Its neighbouring block cannot start with a one as seen from this valley. Otherwise 1132111 occurs, taking one extra step before the one and the first step of the last two in 2112. Nor can that block be 212, by 21232, the reverse of 23212. It therefore reserves $(11/10)W_{h-1}$. This covers $(3/5)X$ since $(3/5)(9/5)=27/25<11/10$.

**Type $A$.** Orient it as 21 so its higher end peak has height $h+2$ and its lower end peak has height $h+1$. The long slope on the high side has length exactly three by 4213. Across it is a valley at height $h-1$. Its block must start with one as seen from this valley, by 23212 using the first two steps beyond the lower end of $A$. Unless that neighbouring block is 1 or 112, it can cover the deficit since $(4/5)X\le(36/25)W_{h-1}<(3/2)W_{h-1}$.

There are two remaining cases. Combine $A$ with the neighbouring block 1 or 112 on its high side. That neighbouring block has only one valley endpoint, already facing $A$. Thus all its remaining budget is available for this combination.

* With block 1 the combined slopes, including the intervening long slope, are $1,3,2,1$. The remaining deficit is at most $(4/5)X-W_{h-1}$. The exterior slope on the lower side of $A$ has length three by 313214. It reaches a valley at height $h-2$, whose block starts with a one by 2132132. The available amount there is at least $(4/5)W_{h-2}$. This suffices because
```math
 (4/5)X-W_{h-1}\le(11/25)W_{h-1}\le(99/125)W_{h-2}.
```
* With block 112 the combined slopes are $2,1,1,3,2,1$. Both exterior peaks now have height $h+1$. At least one of the two exterior slopes has length three by 42113214. It reaches a valley at height $h-2$. Its block reserves at least $(1/2)W_{h-2}$. The remaining deficit is at most
```math
 (4/5)X-(3W_{h-1}-X)
 \ \le\ (6/25)W_{h-1}\ \le\ (54/125)W_{h-2}.
```

In both combined cases the long slope facing away from the absorbed block's sole valley endpoint starts at a peak. No other combination can absorb that block or request funds at the same endpoint. All the requests just described use distinct endpoint reserves, even when both ends of the same block are used. The first and last two blocks were exempted for potential deficits, so every neighbouring block from which a reserve is requested exists. A request two blocks away, in the combined 112 case, can reach the first or last block. If that block is a single valley or a single slope 2 ending at a valley, the entire budget $2W_h$ at that valley is available because any peak there was exempted. Such a boundary block has only one neighbouring long slope.

This proves the lemma.

## 3. Applying the inequality at the critical root

Retain the polynomials $A,P,V,L,E'$ from [CLOCK.md](CLOCK.md), now using $A$ for the level-count polynomial. Let $Z$ be the sum of the monomials of exempt peaks from the lemma. Set
```math
 K=2q,\qquad G=KV+Z-P.
```
The elimination leading to (5) of [CLOCK.md](CLOCK.md) now gives
```math
 (2q^2-3q-1)A=-(2q^2+q-1)L+(2q+1)E'+4(q+1)(Z-G). \tag{3}
```

Set $\epsilon=1/50$ and define a linear functional on Laurent polynomials by
```math
 \mathcal L(q^j)=u_j=\alpha^j-\epsilon\min(1,\alpha^j).
```
These numbers are positive and increasing, and consecutive ratios are at most
$(\alpha-\epsilon)/(1-\epsilon)<9/5$. Take $W_h=u_{h+1}+u_{h+2}$ in the lemma. Equation (2) holds, and the lemma states exactly that $\mathcal L((q+1)G)\ge0$.

For all integers $j$,
```math
 2u_{j+2}-3u_{j+1}-u_j=
 \begin{cases}
 2\epsilon & j\ge0,\\
 \epsilon(1+\alpha^{-1}) & j=-1,\\
 0 & j\le-2.
 \end{cases}
```
Thus the sum of the left sides of (3), for $s$ and $-s$ and after applying $\mathcal L$, is at least $2\epsilon T$. This is where the bounded perturbation of the exact geometric weights is used.

For a square put $s=x+y-(n-1)$ as before. Each read has $|s_t|\le n-1$ and the terminal position has $|s_T|\le n$. Bound the three remaining terms on the right of (3) as follows.

* Each site contributes in absolute value at most $(2\alpha^2+\alpha)\alpha^{s}$ to the first term for one projection, since the signed bit change is at most one in absolute value. The sum of $\alpha^s$ over the square is at most $\alpha^{n+1}/(\alpha-1)^2$ for either projection.
* In the two copies of $E'$, just one initial term and one terminal term are positive. These are monomials with coefficient 2 and exponent at most $n$. Their combined contribution after the factor $2q+1$ is at most $4(2\alpha+1)\alpha^n$.
* The two lists of exempt peaks have at most 24 entries in total. Their contribution is at most $96(\alpha+1)\alpha^{n-1}$.

The result is
```math
 T\le 25\left[
 \frac{2(2\alpha^2+\alpha)\alpha}{(\alpha-1)^2}
 +4(2\alpha+1)+\frac{96(\alpha+1)}{\alpha}
 \right]\alpha^n<5400\,\alpha^n .
```
The last inequality follows by substituting $1.78077<\alpha<1.78078$. It holds for every prefix whose reads stay inside the square, so includes the exit move.

## 4. Limit of the peak–valley comparison

For $q>1$ the comparison without exceptional peaks on two-sided paths cannot uniformly use a coefficient smaller than $2q$. Take a sequence indexed by all integers, with all positive steps on the left, then a negative step, a positive step, and all negative steps on the right. The two peaks are one level above the unique valley. With the first peak at the origin reached from the west, the earlier staircase has $x-y\in\{-1,0\}$, the valley is at $(0,-1)$ and the second staircase has $x-y\in\{2,3\}$. No site repeats. Every finite part can thus be realised by a suitable finite initial colouring. At the two peaks and the valley the ratio is exactly $2q$. The same example with long finite incoming and outgoing staircases rules out a smaller coefficient when only a fixed number of temporal positions at each end are exempt. A rule exempting whole blocks irrespective of their distance from the endpoints has a different scope. The example gives no lower bound on the square exit time.

## Reproduction

The small script `python -B clock_sharp.py` verifies the short forbidden words and tests the weighted inequality. It is supplementary to the hand argument.

