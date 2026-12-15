# A sharp obstruction for odd spin products on rows and columns

[EVEN.md](EVEN.md) permits all even-order terms. We can also allow **every odd product on a consecutive horizontal or vertical interval of bounded length**, with arbitrary position-dependent coefficients. The optimal exponential rate on rectangles stays unchanged. The proof uses correlations of the unvisited colours, and only paths with distinct read sites.

## 1. Statement

Keep the hypotheses, notation and spin convention of [EVEN.md](EVEN.md). For a positive coordinate direction $e$ put $`I(p,e,d)=\{p,p+e,\ldots,p+(d-1)e\}`$ and $r_I=\prod_{q\in I}r_q$. Fix any odd integer $L\ge3$. Add to the clock (1) of that note
```math
 \frac12\sum_{p,e,d} C_{e,d}(p)\big(r_{I(p,e,d)}-r^0_{I(p,e,d)}\big),
 \qquad e\in\{e_1,e_2\},\quad d=3,5,\ldots,L .
```
The functions $F,C_{e,d}$ are arbitrary fixed real fields. In particular they need not have a common sign, profile or translation law. As before the clock must gain at least one at each step for every finite-support board and every initial site and heading compatible with a chosen $\kappa$ class. The correction is uniformly bounded at each fixed ant position, without a growth condition as that position varies.

**Theorem.** For every $u,v>0$,
```math
 \liminf_{R\to\infty}\frac1R\log
 \sum_{p\in D_R}\bigg(1+|F(p)|+\sum_{e,d}|C_{e,d}(p)|\bigg)
 \ \ge\ \Lambda(u,v), \tag{1}
```
where $D_R=[-uR,uR]\times[-vR,vR]\cap\mathbb Z^2$ and
```math
 \Lambda(u,v)=\min_{a,b>1,\ (a-1)(b-1)(a+b+3)=4}
                 (u\log a+v\log b).
```
If the even interactions have uniformly bounded diameter, the same lower rate holds for the range on initial boards supported in $D_R$ at a fixed central pose. The pure product clocks of [CRITICAL.md](CRITICAL.md) attain the rate. The estimate concerns fixed clocks in this class. The [mixed extension](MIXED.md) also allows arbitrary functions on unit squares.

**From coefficients to range.** Choose an inner rectangle $D_{R-c}$ so all interactions meeting it lie in $D_R$. To select singletons, keep only one residue class of sites modulo $2L+1$ in both coordinates in the inner rectangle. Set their spins to the signs of $F$. To select intervals, fix $(e,d)$ and one such residue class of anchors, taking only intervals contained in the inner rectangle. On each selected interval independently use uniform spins conditioned on product $\operatorname{sgn} C_{e,d}(p)$. Either sign may be used at a zero coefficient. In each experiment give the rest of $D_R$ independent uniform spins and leave the exterior white.

Compare with the law obtained by simultaneous negation **inside the inner rectangle**. Every even interaction touching it has the same expectation by symmetry of all the other spins it sees. Among odd terms touching it, only the selected terms have nonzero expectation. Indeed proper nonempty subproducts of a conditioned interval have mean zero, and distinct selected sets are too far apart for any one tested interval to meet both. Thus the expected clock values differ by the sum of selected absolute coefficients, up to a bounded error at the center. The best of these finitely many experiments covers at least a fixed fraction of the sum in a slightly smaller rectangle, omitting the additive count of sites. The rate is positive and that count is polynomial. This proves the range assertion from (1).

## 2. A local experiment

For a path with distinct read sites $T$, set $r_p=g_p$ on $T$. Use any law on the remaining spins in the finitely many interactions meeting $T$ that is symmetric under simultaneous negation. The other sites can be white. Every even term again has zero expected change by [EVEN.md](EVEN.md), §2. Write $C_I$ for the coefficient with positive-axis anchoring. The path estimate for bounded endpoints is now
```math
 |T|+\sum_{p\in T}g_pF(p)+
 \sum_{|I\cap T|\ {\rm odd}} C_I
       \bigg(\prod_{p\in I\cap T}g_p\bigg)\mathbb E\, r_{I\setminus T}
 \ \le\ C_{\rm end}. \tag{2}
```
Indeed the spin product changes sign exactly for the indicated intervals. Reversing the path if necessary preserves every $g_p$ and switches $\kappa$ as in [FIELD.md](FIELD.md), §1. We may specify free spins on any additional finite set needed for an experiment.

Independent uniform free spins retain just the fully visited intervals. We also use the following modification. On a block of $d-1$ consecutive free sites take uniformly random spins conditional on a random prescribed product of mean $\tau\in[-1,1]$. All proper nonempty subproducts have expectation zero. This law is invariant under simultaneous negation since $d-1$ is even. Use independent laws on disjoint blocks, and independent uniform spins elsewhere.

Suppose the block is immediately after two consecutive visited sites, with the preceding site free, and there is a free gap of at least $L$ after the block. Assume no other block is within $L$ on that line. Then, relative to independent spins, the only new term on the line is
```math
 \tau g_p C_I,\qquad I=\{p\}\cup\text{block}, \tag{3}
```
where $p$ is the second visited site. Indeed a contributing interval must contain the full block and an odd number of the two preceding sites, with no other free spin. A perpendicular line sees at most one block spin and its marginal is unbiased. The same reasoning works with negated coordinate directions.

In one experiment a horizontal and a vertical block may cross at one free site. Their desired line marginals can still be realized jointly. Sample the common sign uniformly, sample the two product signs independently with the prescribed means, then sample the remaining spins independently between blocks, uniformly subject to each product. The law is invariant under simultaneous negation and each individual row or column has the claimed marginal, including at the crossing. This uses the restriction to axial intervals for odd terms.

## 3. Some positive exponential growth

We give the details of this part since it avoids assuming that the linear field dominates the new coefficients. Put
```math
 G(p)=F(p)+F(p+e_1),\qquad
 M_*(S)=\sum_{p\in S}\bigg(1+|G(p)|+\sum_{e,d}|C_{e,d}(p)|\bigg).
```
Use the four simple tile paths of [EVEN.md](EVEN.md), §3, in a larger tile of even width $w=2L+10$ and odd height $h=2L+11$. In the eastward orientation the path origin is at tile site $(0,2)$. The path departs south from $(2,2)$ in **tile coordinates**. From $(2,1)$ go east to column $w-1$ using a vertical step between east steps, alternating heights $1,0$. The last east step reaches $(w-1,1)$. Go north to $(w-1,2)$ and exit east. Mirror the tile in westward rows. Use a square of side $W$ a multiple of $w$ and $2h$. Join rows as in [FIELD.md](FIELD.md), §3, taking $h$ upward steps with $h-1$ alternating horizontal steps on the two exterior columns. Use the same final return through columns $-3,-4$ as there. Reads are distinct and both endpoints are bounded independently of $W$.

In each experiment use all $2wh$ translations by residues for the period $(w,2h)$. We allow an additional fixed translation and independent coordinate reflections of the whole construction. All bounds below use constants depending on $L$, with additive endpoint constants also allowed to depend on the fixed placement. For clarity take
```math
 D=4(w+2h+L),\qquad I=[D,W-1-D]^2,\qquad O=[-D,W-1+D]^2
```
in the placement coordinates. These margins contain all translated paths and anchors in $O$. Every anchor in $I$, its needed stencil or interval, and the tile supplying its gain are in the common tiled interior, away from the side connectors. The extra one-step translation used below is included in the margins.

**Experiments for the interval coefficients.** First use the same shortest tile choice `111100011` everywhere with independent uniform free spins. The infinite periodic interior has coefficient sum zero over a period for the linear field and **each** fully visited odd interval type. The glide reflection $(x,y)\mapsto(w-1-x,y+h)$ preserves the visited pattern and negates every $g$. It pairs the interval contributions with opposite signs, reanchoring a reflected horizontal interval at its lower coordinate. This reanchoring is a bijection on residues. Hence the signed baseline terms sum to zero at every anchor in $I$.

Fix one type $(e,d)$ at a time. In each eastward tile use (3) with $p=(2,4)$ and the block to the right for the horizontal case, or $p=(0,3)$ and the block above for the vertical case. Coordinates again refer to the tile. In the row the two reads are at columns 1 and 2, and column 0 is free. In the column the two reads are at heights 2 and 3, and height 1 is free. The tile dimensions give the required free gaps and separation. Under coordinate reflections use the images of these choices. Choose each product sign to make (3) equal $|C_I|$ for that interval. After all translations, every anchor of this type in $I$ receives one such gain from an eastward tile, with the possible fixed reanchoring shift under reflection.

Keep the signed linear baseline at the boundary. Also run the entire experiment translated by one **global** east step. Add its inequality and discard its gains. The signed linear residual now acts on $G$ because its coefficients translate exactly. Every interval residual is bounded by a constant times the corresponding absolute coefficient. Only boundary anchors contribute to either residual, by the period cancellation. Summing over types gives constants $A,B>0$ with
```math
 \sum_{p\in I}\sum_{e,d}|C_{e,d}(p)|\le A+B M_*(O\setminus I). \tag{4}
```

**Experiment for the linear coefficients.** Choose the tile alternatives to maximize the linear score alone, with independent uniform free spins. By the two reflected stencils of [EVEN.md](EVEN.md), §§3–4, the translations give at least $|G(p)|$ per interior site above the fixed average. The signed linear baseline has zero sum per period, again by glide reflection. Add the extra translated copy as before, discarding its gains. All fully visited interval terms of these actual paths are bounded in absolute value by a constant times $\sum_{p\in O}\sum_{e,d}|C_{e,d}(p)|$. The length terms suffice to pay one unit per interior site since each tile contributes at least one read in every translation. Thus, increasing $A,B$ as necessary,
```math
 \sum_{p\in I}(1+|G(p)|)\le A+B M_*(O\setminus I)
               +B\sum_{p\in I}\sum_{e,d}|C_{e,d}(p)|.
```
Combining with (4) gives $`M_*(I)\le A'+B'M_*(O\setminus I)`$.

Here is the placement count explicitly. Take an integer $Q>32DB'+1$, and for each $0\le j<Q$ use the four placements
```math
 (x,y)\mapsto(\pm(x-D-j),\ \pm(y-D-j)).
```
Put $r=W-2D-Q$ and $M_r=M_*([-r,r]^2)$. Each site in that square is in at least $Q$ interiors by its own quadrant. For each fixed pair of signs it belongs to at most $4D$ boundary strips, since only the low edges of width $2D$ in each coordinate are possible. All outer squares are contained in $[-W,W]^2$ for sufficiently large $W$. Adding gives
```math
 Q M_r\le A''+16DB'M_r+4QB'(M_W-M_r).
```
Hence $M_W\ge(1+c)M_r$ for a fixed $c>0$ at large admissible $W$. As in [FIELD.md](FIELD.md), §3, iterate using a fixed stride that is a multiple of $w,2h$ and at least $2D+Q$. By $|G(p)|\le |F(p)|+|F(p+e_1)|$ and norm comparison, the liminf on the left in (1) is strictly positive for every aspect ratio.

## 4. Localizing the coefficient mass

Suppose (1) fails. Apply [FIELD.md](FIELD.md), §4, to the total mass in (1), with
```math
 Z_j=\sum_z w_j(z)\bigg(|F(z)|+\sum_{e,d}|C_{e,d}(z)|\bigg).
```
The positive lower rate just proved is the only additional hypothesis needed there. Write $\langle H\rangle_j=Z_j^{-1}\sum_z w_j(z) H(z)$. The translation formula (9) of that note holds separately for every coefficient field and its absolute value, since each is bounded by the total mass. It holds also for any fixed translate and for the absolute value of any fixed finite linear combination of translates, by the same cutoff estimate. Angular test functions $\phi$ are evaluated at the direction of $z$.

Fix an angular neighborhood with signed permutation $P$ as in [FIELD.md](FIELD.md), §§5–6. In local coordinates put
```math
 a=\exp(\xi\cdot Pe_1),\qquad b=\exp(\xi\cdot Pe_2),\qquad t=a/b,
```
where $\xi=\ell\nabla\nu$ is the continuous angular vector field of that note. At the central direction $a>1$, $b\ge1$ and $(a-1)(b-1)(a+b+3)<4$. Shrink the neighborhood so $ab>1$ throughout its closure. Let $C^P_{i,d}(z)$ denote the coefficient of the interval starting at $z$ along $Pe_i$. This notation includes the fixed reanchoring shift $(d-1)Pe_i$ when $Pe_i$ points in a negative coordinate direction. Translating the local start by $P(m,n)$ gives multiplier $a^m b^n$ under the normalized angular average, in all orientations.

Use the simple cores, two arms of $K$ pairs and bounded-endpoint completions of [FIELD.md](FIELD.md), §5, and [EVEN.md](EVEN.md), §5. Let $Y_K(z)$ be the signed score in (2) on the truncated path starting the core at $z$, omitting the length. Use either independent uniform free spins or the blocks below adjacent to the core. For sufficiently large $K$ the completions do not meet the chosen blocks. The positive-part bound (12) of [FIELD.md](FIELD.md) continues to hold for nonnegative continuous $\phi$ supported in the neighborhood:
```math
 \limsup_j\langle\phi (Y_K)_+\rangle_j\le C_\phi e^{-cK}. \tag{5}
```
Indeed any changed interval term on completion contains an extra read, so its anchor lies within $L$ of an extra site. The distance and norm-drop estimates (11) there hold with changed additive constants. There are only finitely many types and each change is bounded by twice the absolute coefficient. The same summation over displacements gives (5), uniformly over allowed choices of the block means.

## 5. Cancelling the cubic terms at the two peaks

Take the core of $2k+1$ negative reads from $A=(0,0)$ to $B=(k,-k)$ and the two positive arms, $k\ge1$. All signs here are in local coordinates. The only fully visited odd intervals of length at least three are the four triples below, for $K\ge2$.

| Axis | Start with product $-1$ | Start with product $+1$ |
|---|---|---|
| horizontal | $(-2,-1)$ | $(-1,-1)$ |
| vertical | $(k-1,-k-2)$ | $(k-1,-k-1)$ |

Indeed row $-1$ has the four consecutive sites from $-2$ to $1$. At each lower row $-j$ the left arm, if present, is at $-j-1,-j$. For $2\le j\le k$ the other pair is at $j-1,j$, and for $j>k$ it is at $2k-j,2k-j+1$. Both pairs are then separated by a gap. Row zero has just $(-1,0),(0,0)$. Reflection $(x,y)\mapsto(k+y,x-k)$ exchanges the two axes and reverses the path. Truncation can delete outer arm sites but cannot add triples.

Use a horizontal block of two free sites to the right of $A$, and a vertical block of two free sites above $B$. The top row has just the two consecutive visits ending at $A$, and the rightmost column just the two ending at $B$. Apply (3), with crossing allowed as in §2. The extra scores are
```math
 -\omega\tau_h C^P_{1,3}(z),\qquad
 -\omega\tau_v C^P_{2,3}(z+PB),
```
where $\omega$ is the product of the coordinate signs of $P$. Every fully visited odd product also picks up the factor $\omega$.

Under angular averaging the two horizontal triples have combined multiplier $\omega H$ on $C^P_{1,3}$ and the vertical triples have multiplier $\omega t^k V$ on $C^P_{2,3}$, with
```math
 H=\frac{a-1}{a^2b},\qquad V=\frac{b-1}{ab^2}.
```
Take $\tau_h=H,\ \tau_v=V$ as continuous functions of the direction of the core start. At the central direction $0\le H,V\le1/4$ and on a sufficiently small neighborhood $|H|,|V|<1/2$. The choices can be extended arbitrarily outside that neighborhood. The translation formula of §4 now cancels the signed mean of the entire cubic contribution up to $o(1)$, since $z+PB$ has multiplier $t^k$. Thus for fixed $K$
```math
 \langle\phi Y_K\rangle_j=\langle\phi\,\omega B_{k,K} F\rangle_j+o(1), \tag{6}
```
where the linear symbol $B_{k,K}$ converges uniformly on the neighborhood to
```math
 B_k=\frac{b+1+(a+1)t^k}{ab-1}
 -\sum_{i=0}^k t^i-\frac1b\sum_{i=0}^{k-1}t^i .
```
The letter $B$ without subscripts denotes the peak site above. The block laws are chosen separately at each start $z$ as allowed in (2).

The argument of [FIELD.md](FIELD.md), §6, now applies verbatim to the signed linear field. In brief, $B_1>0$ and some fixed $k$ gives $B_k<0$ when $b>1$ at the central direction. If $b=1$, reflecting the second axis of the $k=1$ test instead changes the sign of $\omega$ there. For either orientation the cubic cancellation was performed in its own coordinates. Apply (5) and (6), first sending $j$ then $K$ to infinity, and divide the angular tests by the two strictly signed limiting symbols on a smaller neighborhood. This gives
```math
 \langle \phi F\rangle_j\longrightarrow0 \tag{7}
```
for every continuous test supported there.

## 6. Recovering absolute mass

Fix the $k=1$ test, with the original orientation $P$. The two means used in (6) leave slack. Replace just the horizontal mean by
```math
 H-\tfrac12\operatorname{sgn}\big(\omega C^P_{1,3}(z)\big).
```
This still lies in $[-1,1]$. Compared with (6) the score increases pointwise by $\frac12|C^P_{1,3}(z)|$. For any nonnegative continuous test $\phi$ supported in the neighborhood, (6) and (7) make the unperturbed signed mean tend to zero for every fixed $K$. Applying (5) to the perturbed choice and letting $K$ grow gives
```math
 \langle\phi |C^P_{1,3}|\rangle_j\longrightarrow0.
```
The analogous perturbation of $V$ using the coefficient at $z+PB$ gives the vertical absolute limit there. Fixed translations, including reanchoring, may be undone by the translation formula because the multipliers are bounded below by a positive constant.

For each $d=5,7,\ldots,L$ use one block of length $d-1$ at a time at either peak, with product sign chosen to gain the absolute coefficient in (3). In the independent-spin baseline the only fully visited intervals are cubic. Their absolute means now vanish, and the linear mean vanishes by (7). The same argument proves the absolute limit for each remaining coefficient. In particular, for every fixed simple core the contribution of fully visited intervals to its score with independent free spins and fixed arm length is negligible in absolute mean.

Finally apply [EVEN.md](EVEN.md), §5, to the four simple paths and their four mirrors with detours. For fixed $K$ their signed means vanish by (7) and the interval limits. By (5) their absolute means have limsup at most $2C_\phi e^{-cK}$. The interval terms can be dropped for fixed $K$ by their absolute limits. The two linear stencils with arms cancelled therefore give, as $K$ tends to infinity,
```math
 \langle\phi |F(z)+F(z+Pe_1)|\rangle_j\longrightarrow0 .
```
The reverse triangle inequality and $a>1$ give $\langle\phi |F|\rangle_j\to0$ on a sufficiently small neighborhood. Summing over a finite partition of unity on the circle contradicts the definition of $Z_j$. This proves (1).

## 7. Checks

Run `python -B line_check.py` in this directory for the optional finite checks. [line-check.txt](line-check.txt) records their output. The checker tests the two-arm enumerations, crossing-block moments, the larger snake tiles and periodic cancellations at sample sizes. The proof for arbitrary $L,k$ and tile-array size is given above.
