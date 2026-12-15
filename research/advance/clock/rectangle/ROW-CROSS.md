# Arbitrary row windows together with consecutive column products

This adds the perpendicular odd products of [LINES.md](LINES.md) to **all** row interactions of [ROWS.md](ROWS.md). Either of the two axes can be chosen for the unrestricted windows. The row and column coefficients need have no relation.

## 1. Theorem

Keep all hypotheses and notation of [ROWS.md](ROWS.md). Fix $m\ge2$. In addition to $F$, all $C_S$ with $S\in{\cal S}_m$, the arbitrary even interactions and the correction, include
```math
 \tfrac12\sum_{p,\ d=3,5,\ldots\le m+1} V_d(p)
 \left(\prod_{i=0}^{d-1}r_{p+i e_2}-\prod_{i=0}^{d-1}r^0_{p+i e_2}\right).
```
Each $V_d$ is an arbitrary fixed real function on the plane. If the clock gains at least one per step for all finite-support starting boards and all initial sites and headings compatible with a chosen $\kappa$, then for every fixed $u,v>0$,
```math
 \liminf_{R\to\infty}\frac1R\log
 \sum_{p\in D_R}\bigg(1+|F(p)|+\sum_{S\in{\cal S}_m}|C_S(p)|
                      +\sum_d |V_d(p)|\bigg)
 \ \ge\ \Lambda(u,v), \tag{1}
```
with $D_R$ and $\Lambda$ as in [ROWS.md](ROWS.md), (1). The same lower rate holds for the range over initial boards supported in $D_R$ at a fixed central pose if the even interactions have uniformly bounded diameter. The pure [product clocks](CRITICAL.md) attain the rate. The range proof applies unchanged since residue classes modulo $2m+3$ separate all the selected shapes. The column terms here use consecutive sites. Arbitrary products with gaps are allowed on the row axis only.

## 2. Coarse growth

Use the reversed, height-reflected westward baseline of [ROWS.md](ROWS.md), §2. Each vertical interval type still has zero sum over a period for fully visited terms. The height reflection reverses the order but preserves the shape of a consecutive column interval. The row experiments there do not generate any new column terms because a column meets at most one free sign of each independent prescribed set and its marginal is uniform.

For each column length separately prescribe the product of the $d-1$ free sites immediately above the tile site $(0,3)$ in every eastward tile, as in [LINES.md](LINES.md), §3. The visits at heights 2 and 3 are preceded by a free sign and followed by a sufficiently long free gap. Thus only the intended interval is added. Row terms are unchanged since each row sees at most one site of each independent prescribed set. These experiments and the original linear experiment give positive lower exponential growth as in [ROWS.md](ROWS.md).

## 3. The remaining column effect

Suppose (1) fails. Use the joint normalization over all coefficients. First work at a non-axis direction in the local frame of [ROWS.md](ROWS.md), §4, with the first coordinate along the physical row axis. Write $a,b>1$ for the central ratios in that order, $x=1/a,\ y=1/b,\ q=xy,\ t=a/b,\ T_i=\sum_{j=0}^i t^j$ and $\mu_i=t^i/T_i$. The same letters are used for the continuous ratios and functions on a neighborhood.

As in that note, use two widths $1,K$ and positive mixture weights $\theta_1,\theta_K$ chosen to cancel the linear symbol. We are free to take $K$ sufficiently large. Carry out the row transport and the angular correction of the $P$ law in [ROWS.md](ROWS.md), §§3–5. The signed row symbols are now zero. The free signs of different rows are still independent and each row law is symmetric. In a single column the free spins are therefore independent uniform signs. Only fully visited column intervals contribute.

The two-arm enumeration of [LINES.md](LINES.md), §5, gives for width $i$, after division by $T_i$ and omission of the common orientation sign $\omega$,
```math
 \text{column triple symbol}=\mu_i q(1-y),\qquad
 \text{all longer column symbols}=0 . \tag{2}
```
We give two ways to cancel the remaining symbol without changing **any** row score.

### The width-one adjustment

For width 1 the rightmost column is column 1. Its only visits are at heights $-2,-1$, with signs $+1,-1$. The free spin at height zero has an existing row law. Every row of positive height has no visits. Conditional on the free spin at height zero, prescribe the expected products $\tau_d$ of the first $d-1$ free spins above the last visit for all the indicated odd $d$.

Explicitly sample independent product signs $s_2,s_4,\ldots$ of means $\tau_3,\tau_5,\ldots$. Set the spin at height 1 to be $s_2$ times the spin at height zero. In the next pairs, at heights $j-2,j-1$ for even $j\ge4$, use uniform signs subject to product $s_{j-2}s_j$. This gives the prescribed prefix products, preserves global simultaneous-negation symmetry, and does not affect any row containing a visit. A column interval changed by this choice and having an odd number of visits must start at $(1,-1)$. Thus the symbol of length $d$ changes by exactly $-\mu_1\tau_d$.

If $a\le b$ at the central direction, take $K$ large enough and put
```math
 \tau_3=\frac{\theta_1\mu_1+\theta_K\mu_K}{\theta_1\mu_1}\,q(1-y),
 \qquad \tau_d=0\quad(d\ge5). \tag{3}
```
Indeed $\mu_K\to0$, including at $a=b$. The linear symbol at width $K$ tends to a strictly negative value, so $\theta_1$ tends to a strictly positive value. To see this directly, the normalized linear symbol of [PLAQUETTE.md](PLAQUETTE.md), (4), has mixture parameter $d_i=x(1-1/T_i)=y(1-\mu_i)$ at width $i$. Its limit at $d_\infty=y\le x$ is $-(1+y)^2(1-x)/(1-q)<0$. Therefore $|\tau_3|<1$ for sufficiently large finite $K$ at the center and then on a small neighborhood. This cancels (2) in the mixture.

### The long-width adjustment

If $a>b$ at the central direction, take $K\ge4$ large enough that the normalized linear symbol is negative and
```math
 1-a^{-2K-1}-b a^{3-2K}-b a^{-4}> q(1-y). \tag{4}
```
Indeed $1-b a^{-4}>1-b^{-3}>(1-1/b)/(ab)$ for $a>b>1$. At width 1 use $\tau_3=q(1-y)$ and all longer means zero, so (2) already cancels there.

At width $K$ set $l=1-K$ and look at the free spins $X=r_{(K,l)}$ and $Y=r_{(K,l+1)}$. Multiply the joint law of the two rows by $1+\tau XY$ with $|\tau|\le1$. Each spin is unbiased and the rows were independent. The new law is normalized and preserves both entire row marginals. It is invariant under simultaneous negation. All other rows stay independent of these two.

In a column $c$ with free signs at both of these heights, their correlation becomes $\tau\gamma_c$, where
```math
 \gamma_c=\mathbb E[r_{(c,l)} X]\,\mathbb E[r_{(c,l+1)}Y]
```
uses the original separate row laws. Hence $|\gamma_c|\le1$ and $\gamma_K=1$. Any interval with a changed contribution must have precisely those two free signs. The complete list of possibilities is as follows, in local coordinates.

| Column $c$ | Triple start height | Visit sign |
|---|---:|---:|
| $-K-1$ | $-K$ | $1$ |
| $K$ | $-K$ | $-1$ |
| $3-K$ | $1-K$ | $1$ |
| $K-4$ | $1-K$ | $-1$ |

In fact the occupied pairs in each of the four consecutive rows $-K,1-K,2-K,3-K$ are given by the row list in [PLAQUETTE.md](PLAQUETTE.md), §3. Requiring the middle two sites to be free leaves just the displayed columns with an adjacent visit. No column in the table has visits on both sides of the free pair. Only column $K-1$, absent from the list, has a run of four visits, and all other runs have length two. This rules out changed longer intervals.

Consequently the normalized column triple symbol changes by $-\mu_K\tau\beta$ with
```math
 \beta=1-a^{-2K-1}\gamma_{-K-1}
      -b a^{3-2K}\gamma_{3-K}+b a^{-4}\gamma_{K-4}.
```
By (4), $\beta>q(1-y)$. Thus $\tau=q(1-y)/\beta$ cancels (2) at width $K$ and lies strictly inside $[-1,1]$. The row marginals used in the expectations depend continuously on direction. All these choices persist on a small neighborhood with the same finite $K$.

## 4. Axes and the limiting argument

At an axis use the two reflected width-one tests of [ROWS.md](ROWS.md), §4. If the arbitrary-window axis is the first local coordinate, use the width-one adjustment with $\tau_3=q(1-y)$ in each orientation. If the arbitrary-window axis is the second local coordinate, first exchange rows and columns by the width-one reflection $(i,j)\mapsto(1+j,i-1)$ of that note. In the exchanged frame the first ratio is the old second ratio and the second ratio is the old first. All terms acquire the same positive multiplier from the fixed translation in this reflection. Apply the width-one adjustment in that frame. At the center one ratio is 1 and the other exceeds 1, so $|\tau_3|<1$ in either case, extending to a small neighborhood. The adjusted spins lie on lines without visits in the unrestricted-window direction. In all cases the previous row marginals on visited lines remain unchanged.

All signed symbols including the linear one now vanish. Use the finite marginals, completions and joint-mass limits of [ROWS.md](ROWS.md), §5. The new correlations affect only a fixed set of lines for each chosen width. The truncated scores still have the same uniform positive-part bound, and their unperturbed signed means vanish in the iterated limit.

In a width-one constituent of positive weight vary a single prefix mean $\tau_d$ up or down by a fixed small amount. Choose the direction of variation at each start to gain the absolute column coefficient. The factor multiplying the gain is bounded below by a positive constant throughout the neighborhood. This works also for length three because (3) and the other width-one choices have strict slack. It gives vanishing absolute angular means of all $|V_d|$. The triangular perturbation of the single-move row law in [ROWS.md](ROWS.md), §5, then removes each $|C_S|$. At this stage changes to column terms have negligible absolute mean on every fixed truncated test. The same two signed linear tests and the four simple alternatives with mirrors remove the remaining linear mass, giving the finite-cover contradiction. This proves (1).

## Reproduction

Run `python -B row_check.py` and `python -B row_cross_check.py` in this directory for finite checks of the row transport and the column geometry. The [additional checker](row_cross_check.py) also tests the two adjustments and the choice of finite widths at exact rational pairs. See [row-cross-check.txt](row-cross-check.txt).
