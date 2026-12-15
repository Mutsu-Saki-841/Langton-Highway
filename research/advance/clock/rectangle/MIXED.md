# Unit-square interactions and long axial products together

The clock classes in [PLAQUETTE.md](PLAQUETTE.md) and [LINES.md](LINES.md) may be **combined**. This note builds on the connected triples proof [TRIPLES.md](TRIPLES.md). One additional scalar inequality and a construction on two crossing lines suffice.

## 1. The combined theorem

Use a single fixed clock on the plane with the following components in the spin convention of [EVEN.md](EVEN.md).

* The linear coefficients $F$ and the four missing-corner triple fields $C_i$ on unit squares $Q$ as in [PLAQUETTE.md](PLAQUETTE.md).
* For a fixed odd $m\ge5$, all the horizontal and vertical interval coefficients $C_{e,d}$ of [LINES.md](LINES.md) for $d=3,5,\ldots,m$. Count the straight triples once.
* Arbitrary even interactions $U_E(-s)=U_E(s)$ on finite sets, with each site in only finitely many sets. A correction is allowed with a uniform bound at each fixed ant position over all boards and histories.

All coefficient fields are arbitrary fixed real functions of both coordinates. Suppose the clock increases by at least one at every update for every finite-support initial colouring and every initial site and heading compatible with a chosen checkerboard class $\kappa$. For $u,v>0$ put $D_R=[-uR,uR]\times[-vR,vR]\cap\mathbb Z^2$. Then
```math
 \liminf_{R\to\infty}\frac1R\log
 \sum_{p\in D_R}\bigg(1+|F(p)|+\sum_{i\in Q}|C_i(p)|
                       +\sum_{e,d}|C_{e,d}(p)|\bigg)
 \ \ge\ \min_{\substack{a,b>1\\(a-1)(b-1)(a+b+3)=4}}
             (u\log a+v\log b).
```
If the additional even interactions have uniformly bounded diameter, the range on initial boards supported in $D_R$ at a fixed central pose has at least the same exponential rate. The pure [product clocks](CRITICAL.md) attain the rate.

This includes arbitrary functions on each unit square, and odd products on **consecutive** intervals on either axis. It does not include every function of the spins on a longer interval. For the range implication, the same prescribed product experiment as in [LINES.md](LINES.md), §1, works for each of the finitely many shapes separately. Use modulus $2m+1$ so no tested shape meets two selected sets. A proper nonempty subproduct on a selected set has mean zero. All odd monomials except the selected ones therefore cancel in the comparison.

## 2. Coarse growth

Use the snake of [TRIPLES.md](TRIPLES.md), §1, with tile width $w=2m+24$ and height $h=2m+9$. Use all $2wh$ translations by residues and increase the margin to $4(w+2h+m)$ as in [LINES.md](LINES.md), §3. Keep the same shortest baseline choice, with its eastward tail prolonged to column $w-1$.

The four missing-corner period sums remain $(-5,5,5,-5)$. Indeed enlarging the height adds empty rows far from any contributing square. Each extra pair of columns can be inserted into the regular part of the horizontal tail in both the tile and its mirror. The two new adjacent-column pairs there have signs $(+,-)$ and $(-,+)$ on the two fully occupied levels, so the two products for every missing corner cancel. A square across any other two levels in those columns has at most two visits. The original end seams are unchanged. All odd axial period sums for fully visited intervals vanish by glide reflection.

Keep the ten correcting pairs per eastward tile in the first table of [PLAQUETTE.md](PLAQUETTE.md), §2. On row 2 their entire range of columns 6 through 15 is separated from any read on that row by independent unused signs. Row $-1$ is free. Hence these pairs cannot activate even a long horizontal odd product with a visit. Their vertical marginals are independent and uniform. The four single-pair experiments of the second table there are unchanged. Their horizontal pairs lie on row 5 with no reads. Each diagonal pair meets any axis line in at most one site. All these statements concern the periodic interior. Omit pairs in a fixed-width outer strip as before.

For each axial length $d$ separately use the ten correcting pairs and add, in every eastward tile, a block of $d-1$ free signs to the right of $(2,4)$ or above $(0,3)$, with only its full product prescribed. The affected line has no correcting pair. The two visits immediately before the block and the long free gap beyond it show that only the intended odd interval is added on that line, by [LINES.md](LINES.md), §2. For $d\ge5$ every nonempty pair in the block is a proper subproduct, so the missing-corner terms are unchanged. At $d=3$ use their previously established mass estimate as in [TRIPLES.md](TRIPLES.md).

Thus the missing-corner and all axial masses in the common interior are bounded by constants plus fixed multiples of the total boundary mass with $G(z)=F(z)+F(z+e_1)$ in place of $F$. The same four linear alternatives and placement argument give the strictly positive lower exponential rate.

## 3. What remains on the two arms

Assume the sharp bound fails and use the normalization by the joint absolute mass. Use the paths, angular neighborhoods, linear symbols and free-spin laws of [TRIPLES.md](TRIPLES.md), §§2–4. In particular $x=1/a,\ y=1/b,\ q=xy,\ t=y/x$ and $T_k=\sum_{j=0}^k t^j$. The core of width $k$ goes from $A=(0,0)$ to $B_k=(k,-k)$. The correlations used below are $\rho,b',c',v_*$ as in that note, common to the finite mixture of widths. First take the infinite-arm picture. We omit the common orientation sign $\omega$.

Before adding any further correlations there are only two possible horizontal contributions of odd length at least five. Both have length five.

| Start | Read-sign product | Free sites | Mean free product |
|---|---:|---|---:|
| $(-4,-1)$ | $-1$ | $(-4,-1),(-3,-1)$ | $\rho$ |
| $(-1,-1)$, only for $k\ge2$ | $1$ | $(2,-1),(3,-1)$ | $b'$ |

Indeed row $-1$ has four consecutive visits and the other occupied rows consist of runs of length two. Between any two distinct runs on the same row there is at least one free site. Inside that gap each free sign is independent of all the other signs of that row, because an interior chain intersects a row at most once and is independent of all other components. Exterior correlated vertices occupy at most two consecutive free sites on each side of the occupied set of a row. Thus an odd interval with odd visit count and nonzero contribution, of length at least five, must take three visits from the run of four and two exterior signs next to it. The left pair is $h_2,f_2$ of the left exterior graph. The right pair is $v_2,w_2$ of the top graph when $k\ge2$. For $k=1$ the second site of the right pair is independent. The vertical list is obtained by reflection $(i,j)\mapsto(k+j,i-k)$, with $b'$ replaced by $c'$ on the reflected top edge.

We shall prescribe the product means $\tau_{H,d},\tau_{V,d}$ on initial free segments of length $d-1$ immediately to the right of $A$ and above $B_k$. For $d=5$ take
```math
 \tau_{H,5}=q(-x^3\rho+\mathbf1_{k\ge2} b'),\qquad
 \tau_{V,5}=q(-y^3\rho+\mathbf1_{k\ge2} c'). \tag{1}
```
For $d=7,9,\ldots,m$ take both means zero. The two visits at the peaks have sign $-1$. Consequently in the **unnormalized** symbol the new terms are $-\tau_{H,d}$ and $-t^k\tau_{V,d}$ on the two types. These cancel the table and its reflection exactly. The cancellation holds separately at each width, before mixing or division by $T_k$.

### Strict slack

Since the top-triangle construction gives $\max(|b'|,|c'|)<1+v_*$ and $\rho<0$, it suffices to prove at the central direction and $d_0$ of [TRIPLES.md](TRIPLES.md), §3, that
```math
 1-q(-\rho+1+v_*)>0. \tag{2}
```
Here $0<x,y\le1$. With the notation of that sign certificate, multiplying (2) by $Jh^3Z$ gives the polynomial
```math
 (Jh^3-Jh^2-v')Z-Jh A'Q_0 .
```
Its degrees in $U,V$ are $7,7$. The same substitutions for regions I and II of that note give 112 and 176 positive monomials respectively and no negative ones. In region I there are terms of both endpoint degrees $0,7$ in the second substitution variable. In region II the constant coefficient is positive. [mixed_check.py](mixed_check.py) verifies these assertions by integer expansion. This proves (2) including the axis endpoint. By continuity, choose the nearby values of the mixture parameter, the sufficiently large finite width at an axis and the angular neighborhoods as in [TRIPLES.md](TRIPLES.md), §4, retaining strict slack in (1). This continuity step concerns (1) itself and so also handles a reflected orientation with a ratio slightly below one.

## 4. Realizing the extra means

On the horizontal line label the free spins by their distance $i=1,\ldots,m-1$ to the right of $A$. On the vertical line label those above $B_k$ likewise. The sites at distances 1 and 2 on each line belong to the old exterior graph. All sites at distance at least 3 on these two segments have coordinate sum at least 3. They are independent free sites in the old law, since the exterior graph has coordinate sum at most 2 and every visit has sum at most zero.

Condition on the entire old graph. On each line let $s_2$ be the actual product of its first two spins. Independently choose signs $s_4,s_6,\ldots,s_{m-1}$ of respective means $\tau_{H,5},\tau_{H,7},\ldots,\tau_{H,m}$ on the horizontal line, and analogously on the vertical line. On each pair of sites $i-1,i$ for $i=4,6,\ldots,m-1$ prescribe product $s_{i-2}s_i$. Thus the product of the first $i$ spins telescopes to $s_i$. Use uniform signs subject to the pair products.

If the new portions of the two lines intersect, the intersection is a single site at distance $k$ on both, with $3\le k\le m-1$. Sample the common spin uniformly and determine its two pair partners, then sample the remaining pairs independently. Conditional on the old graph and product signs, each line has exactly the required pair marginals and every new spin individually is uniform. For $k=1,2$ any intersection is already in the old graph. This construction respects simultaneous negation, since $s_2$ is unchanged by that negation.

No square meeting a visit can involve a new site because its coordinate sum would be at most 2. Outside the two designated lines any axial interval sees at most one new spin, unbiased conditional on the old spins. Its contribution is unchanged. On the horizontal designated line the only visits are at $(-1,0)$ and $A$. An interval of odd visit count using a new spin must start at $A$, since it cannot include both visits. At odd length $d$ it sees exactly the first $d-1$ free spins, so its free product has the prescribed mean. The vertical argument is identical. In particular the triple symbols remain unchanged, and the two extra contributions used in (1) are the only changes for each length.

## 5. Limits

Use the finite truncation of the spin graph and the completions as in [PLAQUETTE.md](PLAQUETTE.md), §5. The two new segments are in a fixed box around the core and untouched by the completion for all sufficiently large arm lengths. Changed terms in a completion lie within the fixed distance $m$ of extra reads. Thus the positive-part bound still holds. Truncating the original chain law can affect symbols only in the geometric tails or a bounded neighborhood of the truncation along the arms. For the long intervals in §3, the independent sites in any gap remain independent on their own row or column under the finite marginal and independent extension. The signed limiting calculation is therefore unchanged.

Equations (1) and (2) give the same pair of opposite linear signs as in [TRIPLES.md](TRIPLES.md). This proves vanishing signed angular means of $F$. Next, for a single constituent width of positive weight, vary just one $\tau_{H,d}$ or $\tau_{V,d}$ at a time for $d\ge5$ by a fixed small amount of either sign. The prefix-product construction holds every other prefix mean fixed. Choosing the sign at each core start to gain the target absolute coefficient, the positive-part argument of [PLAQUETTE.md](PLAQUETTE.md), §5, proves vanishing absolute angular means for every longer interval coefficient. On the vertical line undo the fixed shift by $B_k$ using the positive translation multiplier.

For every fixed truncated path the longer intervals now have negligible absolute mean under any spin laws. Apply the three steps of absolute recovery in [TRIPLES.md](TRIPLES.md), §4, and then the four simple paths and mirrors for the linear field. The resulting contradiction to the normalization proves the theorem.

## Reproduction

Run `python -B mixed_check.py` in this directory after the checks for [PLAQUETTE.md](PLAQUETTE.md) and [TRIPLES.md](TRIPLES.md). The [output](mixed-check.txt) includes the full extra positivity calculation, checks of enlarged periods, the long horizontal contributions and the crossing construction at sample sizes.
