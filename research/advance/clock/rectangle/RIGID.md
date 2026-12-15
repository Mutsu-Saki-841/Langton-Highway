# Rigidity at the square critical base for arbitrary row and column windows

The odd interactions here can use **arbitrary finite windows on both axes**, including products with gaps. In this result their spatial dependence has a common geometric factor $r^{x+y}$. Unlike [ROWS.md](ROWS.md) and [ROW-CROSS.md](ROW-CROSS.md), this is a rigidity statement for a specified profile. Its proof only uses two simple path families and a positive linear equation for a law of free signs.

## 1. Statement

Fix a checkerboard class $\kappa$ and use the spins of [EVEN.md](EVEN.md). Write $w(p)=r^{p_x+p_y}$ for $r>1$. Let $\mathcal S_m$ be the odd shapes of [ROWS.md](ROWS.md), with arbitrary fixed maximum span $m$. Suppose the odd part of a clock is
```math
 \tfrac12\sum_{p\in\mathbb Z^2}w(p)\bigg(
 c(r_p-r_p^0)+
 \sum_{i=1}^2\sum_{S\in\mathcal S_m}c_{i,S}
 \bigg(\prod_{j\in S}r_{p+je_i}-\prod_{j\in S}r^0_{p+je_i}\bigg)
 \bigg). \tag{1}
```
Here $r_p$ denotes a spin and $r$ without an index denotes the base. All coefficients in (1) are constants after collecting like terms at the least coordinate of each product. In addition allow the arbitrary even interactions and correction of [EVEN.md](EVEN.md). The correction needs only a bound at each fixed position, uniform over all histories and boards. This allows any bounded-length row and column functions with the indicated geometric factor, by expanding in spin products.

**Theorem.** Suppose the clock is nondecreasing at every step from every finite-support initial board and every starting site and heading compatible with the chosen $\kappa$. Put
```math
 r_*=(1+\sqrt3)/2,\qquad \alpha=(3+\sqrt{17})/4.
```

* For any $r>1$ one has $c\ge0$.
* For $r_*<r\le\alpha$ all $c_{i,S}$ vanish.
* For $r_*\le r<\alpha$ one also has $c=0$.

Consequently there is no such clock with a uniform positive increment for $`r_*<r<\alpha`$. At $r=\alpha$ a uniform positive increment would require $c>0$ and a purely linear odd field. This conclusion is necessary. No sufficiency for a single one-sided field is claimed. The theorem makes no exclusion below $`r_*`$ except for the sign of $c$.

**Four-direction corollary.** The odd field may also be a sum of up to four fields of the form (1) with weights $r^{\epsilon p_x+\delta p_y}$, $`\epsilon,\delta\in\{-1,1\}`$, and separate coefficients for each pair. The conclusions hold separately, with the sign condition $`\epsilon\delta\,c_{\epsilon,\delta}\ge0`$ in place of $c\ge0$. In particular no such sum supports a uniform positive increment for $r_*<r<\alpha$. At $r=\alpha$ all its nonlinear odd coefficients vanish. This includes the two opposite directions used for the square upper bound.

## 2. Two-arm tests

Use the negative core from $(0,0)$ to $(k,-k)$ and the positive arms of [FIELD.md](FIELD.md), §5. For a finite portion with $K$ pairs on either arm, translate the core start to $(K,K)$. The endpoints are in a fixed box depending on $k$. Reverse if needed to use the chosen class. Prescribe the spins on the read set to realize the turns. Give the free signs any joint law invariant under simultaneous negation. The even interactions have zero expected change as in [EVEN.md](EVEN.md), §2. Dividing by $r^{2K}$ and taking $K\to\infty$, the endpoint corrections vanish. Thus the expected signed response of (1) on the infinite-arm picture is nonpositive. Response means **initial minus final** value, with the geometric weights relative to the unshifted core.

The tests below specify laws only near the visited sites. They use finitely many extra signs on each of four lines and independent uniform signs elsewhere. In each finite test it suffices to use their marginal on the finite set needed, leaving the remaining board white. Errors from the two cuts tend to zero geometrically since $m,k$ are fixed and $r>1$.

Let $s=1/r$. With independent uniform free spins only fully visited odd products contribute. Every occupied row or column consists of at most two pairs. The row list in [PLAQUETTE.md](PLAQUETTE.md), §3, gives pairs at distance $2j$ between their starts at row $-j$ for $1\le j\le k$, and distance $2k+1$ farther down. The column list is the reflection $(x,y)\mapsto(k+y,x-k)$, which preserves $x+y$. As $k\to\infty$ each fully visited product of size at least three and span at most $m$ must meet both pairs, so eventually it occurs only among the first $m+1$ rows or reflected columns. Their total response is bounded independently of $k$. The factor multiplying $c$ in the linear response is the signed visit sum
```math
 \frac{2}{r-1}-(k+1)-ks .
```
Its coefficient of $k$ is negative. Nonpositivity for every $k$ therefore gives $c\ge0$.

## 3. Width one and shared free signs

Set $k=1$. Along rows, the visits have the following forms, listed from left to right. Here and below the last visit on a line means its rightmost read site, or uppermost for a column, irrespective of the order in time. Each listed sign is flipped by the path. An asterisk is unvisited.

| Row | Pattern | Weight at last visit |
|---|---|---:|
| $0$ | $+,-$ | $1$ |
| $-1$ | $+,+,-,-$ | $1$ |
| $-j,\ j\ge2$ | $+,+,* ,+,+$ | $s^{2j-3}$ |

The columns have the same patterns from bottom to top by the reflection above. Denote the three types by $P,Q,R$. The sum of the last-visit weights of the $R$ lines is $C=s/(1-s^2)$ in either orientation.

Choose a simultaneous-negation invariant probability law $F$ on $m$ signs. On each $P,Q$ line give the first $m$ free signs after its last visit this law. These four segments are compatible. The two $P$ segments intersect just at $(1,0)$, the **first** sign on each. Choose it uniformly, and sample the rest independently conditionally on that sign. The two $Q$ segments are disjoint from the other segments and from each other. Take their laws independently. Every other free spin is independent uniform. On each visited line all free signs outside its assigned segment are independent and uniform, because the extra horizontal segments beyond the crossing have column at least 2, and the extra vertical ones have row at least 1. These columns and rows have no visits. The joint law has the required simultaneous-negation symmetry.

## 4. A measured response

Let $U$ be the uniform law on $m$ independent signs. For a finite word $v$ of signs and asterisks and an invariant measure $G$, let $D(v,G)$ prepend $v$ to a sample of $G$, truncate to length $m$, and randomize the simultaneous sign of all the fixed entries of $v$ by one independent uniform sign. Each asterisk is filled independently and uniformly. Extend this operation linearly to signed measures. In particular $D(*,G)$ inserts one independent uniform sign. Prepending preserves total mass.

For an odd shape $S$ with least element zero, including the singleton, put $`J=S\setminus\{0\}`$. The response of its monomial in one orientation equals the $J$-moment of a signed measure on $m$ signs. The empty moment means the mass. To see this, the leftmost site of a contributing product must be visited. A free site before the last visit is independent uniform, and a product entirely beyond it is unchanged. At a visited anchor take its sign times its weight and the expected product on the later sites indexed by $J$, retaining only terms with an even number of subsequent visits. This last restriction is exactly the simultaneous sign randomization of the fixed entries in $D$. Indeed the later spins are sampled from the same independent free law for the initial and final states, while all visited signs reverse.

For $P$ the resulting measure is $-F+sD(*,F)$. For $Q$ it is
```math
 -F-sD(*,F)+s^2D(--,F)+s^3D(+--,F).
```
For one $R$ line per unit last-visit weight it is
```math
 M=(1+s)U+s^3D(*++,U)+s^4D(+*++,U).
```
In particular all these formulas concern the actual measured changes, including any effects on longer odd products with gaps. The opposite shifts on $P,Q$ cancel. The total measure in either orientation is
```math
 \mathcal R=-2F+N F+C M,\qquad
 N G=s^2D(--,G)+s^3D(+--,G).
```
Its mass, independent of $F$, is
```math
 \lambda=-2+s^2+s^3+C(1+s)(1+s^3)
         =\frac{s^2+3s-2}{1-s}. \tag{2}
```
Both orientations give the same singleton response. In (1) the singleton occurs just **once**.

### Making all nonlinear moments vanish

For $`r\ge r_*`$ solve
```math
 F=\tfrac12(N F+C M-\lambda U). \tag{3}
```
The source measure $CM-\lambda U$ is nonnegative because
```math
 C(1+s)-\lambda=\frac{2-2s-s^2}{1-s}\ge0
```
for $`s\le\sqrt3-1=1/r_*`$. The operator $N/2$ is positive and has total variation norm at most $(s^2+s^3)/2<1$. Its geometric series gives a nonnegative invariant solution. Taking masses in (3) and using (2) shows that the solution has mass one. For $r>r_*$ it dominates a strictly positive multiple of $U$.

Now $\mathcal R=\lambda U$ has every nonempty sign moment equal to zero. Nonpositivity of the total response gives $c\lambda\le0$. For $`r_*\le r<\alpha`$ we have $\lambda>0$, hence $c=0$. At $r=\alpha$ we have $\lambda=0$. Thus throughout $`r_*<r\le\alpha`$ the total response of the unperturbed law is zero.

## 5. Rigidity by perturbation

Choose either $P$ line alone. For any even nonempty $`J\subseteq\{1,\ldots,m\}`$ replace its law by
```math
 F+\delta\left(\prod_{i\in J}z_i\right)U(dz),
```
with either sign of a sufficiently small $\delta$. This is an invariant probability law by the strict lower bound from (3). Its first sign is still unbiased, so the crossing construction of §3 leaves all the other required line marginals unchanged.

Only the moment for $J$ changes. The last visit on this $P$ line gives the contribution $-\delta$ to the response of $`S=\{0\}\cup J`$. The preceding visit gives $s\delta$ for the shape $`\{0\}\cup(1+J)`$ of one larger span if that shape is present. There are no other effects. Since the original total response is zero and both signs of $\delta$ are allowed, the corresponding linear combination of coefficients must be zero. Induction down from maximal span proves $c_{i,S}=0$ for every shape on this axis. Repeat on the other axis.

If all odd coefficients vanish, a uniform positive increment is impossible. The finite paths in §2 have unbounded lengths and bounded endpoints at fixed $k$. Their expected even-interaction change is zero and their endpoint corrections are bounded. This completes the proof.

For the corollary, apply the coordinate reflection $(x,y)\mapsto(\epsilon x,\delta y)$ to the translated tests in §2. Keep $k$ fixed while $K$ tends to infinity. In the test coordinates every read has both coordinates at least $-k-1$ and the difference of its coordinates bounded in terms of $k$. The other three weights are therefore bounded at all anchors meeting the path by a constant depending on $k,m,r$. Their $O(K)$ total response vanishes after division by $r^{2K}$. For the exposed weight each signed visit acquires the factor $\epsilon\delta$, hence so does every odd response. A reflected shape along an axis is reanchored by a fixed translation, which gives a positive factor in its coefficient. This permutation and rescaling are invertible. The one-sided argument now gives the stated sign and vanishing results for each exposed direction.

## Reproduction

Run `python -B rigid_check.py` in this directory. The [checker](rigid_check.py) solves the finite prefix equations at exact rational reciprocal bases, checks the probability and support assertions and enumerates every odd response through the indicated spans. The general proof is the positive measure identity (3). See [rigid-check.txt](rigid-check.txt).
