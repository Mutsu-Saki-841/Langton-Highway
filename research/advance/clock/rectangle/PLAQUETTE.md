# Arbitrary interactions on unit squares preserve the sharp exponential rate

Here a unit square has the four lattice sites at its corners. This result allows an **arbitrary real function of the four colours on each square**, different at every position. It also permits arbitrary additional even-order interactions. The difficult terms are triples forming a right angle. [TRIPLES.md](TRIPLES.md) adds straight triples, and [MIXED.md](MIXED.md) adds all the [consecutive axial products](LINES.md) of bounded length.

The proof uses the averaging, the long arms and the four simple paths in [FIELD.md](FIELD.md) and [EVEN.md](EVEN.md). Its new ingredient is a law for the free spins on chains of triangles. This gives exact control of all four kinds of triples simultaneously.

## 1. The clock

Fix either checkerboard invariant $\kappa$. As in [EVEN.md](EVEN.md), write $r_p=(-1)^{\kappa+p_x+p_y}\sigma_p$, with $\sigma_p=1$ for white and $-1$ for black. The spin at a read equals the step-sign product $g_p$ there and is then negated. Use the labels
```math
 A=(0,0),\quad B=(1,0),\quad C=(0,1),\quad D=(1,1),
 \qquad Q=\{A,B,C,D\}.
```
A triple of type $i$ consists of the three corners **other than** $i$. Write $r_E=\prod_{p\in E}r_p$ and let $r^0$ denote the all-white field. Consider the clock
```math
 \begin{aligned}
 &\tfrac12\sum_p F(p)(r_p-r^0_p)
 +\tfrac12\sum_{p,i} C_i(p)
    \big(r_{p+(Q\setminus\{i\})}-r^0_{p+(Q\setminus\{i\})}\big)\\
 &\hspace{15mm}+\sum_E\big(U_E(r|_E)-U_E(r^0|_E)\big)+J .
 \end{aligned}
```
All fields are fixed. Each $E$ is finite, each site belongs to only finitely many such $E$, and $U_E(-s)=U_E(s)$. The correction $J$ is uniformly bounded at each fixed ant position over all boards and histories. Expanding a function of four spins in the basis of their square-free products gives only even terms, singletons and the four triples above. The linear field here is the total linear coefficient after collecting all singletons.

**Theorem.** Suppose the clock increases by at least one on each update from every finite-support initial board and every initial site and heading compatible with the chosen class. For any $u,v>0$,
```math
 \liminf_{R\to\infty}\frac1R\log
 \sum_{p\in D_R}\bigg(1+|F(p)|+\sum_{i\in Q}|C_i(p)|\bigg)
 \ \ge\ \Lambda(u,v), \tag{1}
```
where $D_R=[-uR,uR]\times[-vR,vR]\cap\mathbb Z^2$ and
```math
 \Lambda(u,v)=\min_{\substack{a,b>1\\(a-1)(b-1)(a+b+3)=4}}
       (u\log a+v\log b).
```
If the additional even interactions have uniformly bounded diameter, the same lower rate holds for the clock range over initial boards supported in $D_R$ with a fixed central pose. The pure product clocks of [CRITICAL.md](CRITICAL.md) attain the rate. In particular, arbitrary local functions on translated unit squares do not reduce the square base $(3+\sqrt{17})/4$ in the side-length parameter. The statement concerns a fixed clock on the plane. It does not assert that actual escape times attain this rate.

The range implication follows as in [LINES.md](LINES.md), §1. In an inner rectangle select one type of triple with anchors in one residue class modulo 5 in both coordinates, or one such class of singletons. In each selected set independently prescribe the product sign to align with the coefficient, using uniform spins subject to that sign. All other spins in the large rectangle are independent and uniform, and the exterior is white. Proper nonempty subproducts in a selected triple have mean zero. No tested triple meets two selected sets. Comparing with simultaneous negation in the inner rectangle cancels even terms by symmetry if the margins exceed the interaction diameters. Only the selected odd terms contribute to the expected difference, apart from the bounded central correction. Taking the best of the finitely many choices and shrinking the inner rectangle by one more layer to accommodate all triples proves the assertion from (1).

## 2. Simple paths and positive growth

For any path with distinct read sites $T$, set $r_p=g_p$ on $T$. Give the remaining spins in all interactions meeting $T$ any joint law invariant under simultaneous negation. All other sites can be white. The even terms have zero expected change. For a triple $I$ write $C_I$ for its coefficient. The bounded-endpoint estimate, including reversal to the chosen $\kappa$ if necessary, is
```math
 |T|+\sum_{p\in T}g_pF(p)+
 \sum_{I\subset T} C_I\prod_{p\in I}g_p+
 \sum_{I\cap T=\{p\}} C_I g_p\,\mathbb E r_{I\setminus\{p\}}
 \ \le\ C_{\rm end}. \tag{2}
```
In the last sum $p$ denotes the unique read in the triple. This is the argument of [LINES.md](LINES.md), §2. Only **pair correlations** of free spins matter in (2). Independent uniform spins have zero pair correlations. On a disjoint family of free pairs we may prescribe each pair correlation independently in $[-1,1]$ by choosing a uniform first sign and a product of the prescribed mean.

### A periodic pattern with zero signed sums

Use the snake construction in [LINES.md](LINES.md), §3, with width $w=24$ and height $h=9$. It only needs the tile to fit the four paths and the fixed tail. In an eastward tile start at $(0,2)$ facing east, use the shortest choice `111100011` and then continue from $(2,1)$ to $(23,1)$ moving east with vertical steps between horizontal steps, alternating heights 1 and 0. Go north to $(23,2)$ and exit east. In the next row use the horizontal mirror. The interior repeats with period $(24,18)$.

In one period the signed linear coefficient sum is zero by glide reflection. The four sums for fully visited triples, in order $A,B,C,D$, are
```math
 (-5,5,5,-5).
```
They are obtained by ranging the anchor through $0\le x<24,0\le y<18$ modulo the period. For each missing corner multiply the other three signed visits, taking zero at an unvisited site. To make this count and the free-pair checks reproducible, the eastward prefix through the last read before the tail has sites
```math
 (0,2),(0,3),(1,3),(1,4),(2,4),(2,3),(3,3),(3,2),(2,2)
```
with signs given by the product bits above. The tail and mirror supply all remaining signs by the step rule.

In each eastward tile use the following free pairs for every $x=6,8,10,12,14$. The last column gives the coefficient vector per unit of correlation, summed over the relevant triples.

| Pair | Correlation | Vector |
|---|---:|---|
| $(x,2),(x+1,2)$ | $-1$ | $(-1,1,0,0)$ |
| $(x,-1),(x+1,-1)$ | $1$ | $(0,0,-1,1)$ |

The second row refers to the free line immediately below the tile. The five pairs of each type cancel the four period sums exactly. Use four separate further experiments, in each adding one of the following free pairs per eastward tile. Each affects **just one** triple.

| Free pair | Anchor | Type | Multiplier |
|---|---|---|---:|
| $(0,5),(1,5)$ | $(0,4)$ | $A$ | $1$ |
| $(2,5),(3,5)$ | $(2,4)$ | $B$ | $-1$ |
| $(0,4),(1,5)$ | $(0,4)$ | $C$ | $1$ |
| $(2,5),(3,4)$ | $(2,4)$ | $D$ | $-1$ |

All these assertions follow by checking the squares containing a given pair. A direct enumeration is in [plaquette_check.py](plaquette_check.py). Near the outside of the tiled array omit any pairs within two sites of the boundary. This changes the sums only in a fixed-width strip.

### Growth consequence

Choose the sign of each added pair to gain the absolute coefficient of its triple. Over all $24\cdot18$ translations by period residues every anchor in the common interior receives such a gain for each type across the four experiments. The linear and triple signed baselines cancel there. Reflections of the construction only permute the types, shift the anchor by a fixed amount and multiply the signs by a common factor. All pair choices transform accordingly.

The rest of the argument of [LINES.md](LINES.md), §3, applies without changing the estimates. For clarity set $G(z)=F(z)+F(z+e_1)$ and
```math
 M_*(S)=\sum_{p\in S}\bigg(1+|G(p)|+\sum_i |C_i(p)|\bigg).
```
Keep the signed linear boundary residual, add a copy translated by $e_1$ and discard its gains. This replaces the linear boundary field by $G$. In a square array of side $W$ divisible by 24 and 18, use $I=[m,W-1-m]^2$ and $O=[-m,W-1+m]^2$ with $m=300$. These margins allow for the period translations, the omission of boundary pairs and all anchor shifts. The pair experiments bound $\sum_{p\in I,i}|C_i(p)|$ by a constant plus a fixed multiple of $M_*(O\setminus I)$. Separately maximize the **linear** scores using the four tile alternatives of [EVEN.md](EVEN.md) with independent uniform free spins. The reflected stencils give at least $|G|$ per interior site above the linear baseline. Bound all triple costs by a fixed multiple of $\sum_{p\in O,i}|C_i(p)|$. The lengths pay one unit per site of $I$. Combining the two estimates gives
```math
 M_*(I)\le c_0+c_1 M_*(O\setminus I).
```
The same holds under the fixed translations and coordinate reflections of the placement argument at the end of [LINES.md](LINES.md), §3, with $c_1$ uniform and $c_0$ allowed to depend on the placement. Applying that argument and $|G(z)|\le |F(z)|+|F(z+e_1)|$ proves that the liminf in (1) is strictly positive.

## 3. The local calculation

Suppose (1) fails. Use [FIELD.md](FIELD.md), §§4–6, with total mass as in (1) and
```math
 Z_j=\sum_z w_j(z)\bigg(|F(z)|+\sum_i|C_i(z)|\bigg),
 \qquad \langle H\rangle_j=Z_j^{-1}\sum_z w_j(z)H(z).
```
As in [LINES.md](LINES.md), §4, the translation formula holds for every coefficient and its absolute value. In a small angular neighborhood choose local coordinates given by a signed permutation $P$. Each signed visit picks up the factor $\omega$, the product of the two signs of $P$. Each triple in (2) has an odd number of visits and picks up this same factor. Write $C^P_i(z)$ for the coefficient of the triple $`z+P(Q\setminus\{i\})`$. It is one of the original fields at a fixed translated anchor. The four types are permuted bijectively.

Use local translation ratios $a,b$ of [FIELD.md](FIELD.md), §6. At the central direction $a>1,\ b\ge1$ and $(a-1)(b-1)(a+b+3)<4$. Put
```math
 x=1/a,\quad y=1/b,\quad t=y/x,\quad q=xy,\quad S=x+y .
```
Thus a shift by $(m,n)$ in local coordinates multiplies the normalized angular mean by $x^{-m}y^{-n}$ in the sense of (9) there. The neighborhood is small enough that $q<1$ throughout its closure.

Take the negative core from $(0,0)$ to $(k,-k)$, $k\ge1$, and the positive arms of [FIELD.md](FIELD.md), §5. First calculate with infinite arms. Define
```math
 T_k=\sum_{i=0}^k t^i,\qquad
 \lambda=1/T_k,\qquad \mu=t^k/T_k,\qquad
 d=x(1-\lambda)=y(1-\mu).
```
All symbols below are divided by $T_k$ and omit $\omega$. We shall mix different $k$ at fixed $x,y$. The resulting formulas are affine in $d$ since $\lambda=1-d/x,\ \mu=1-d/y$.

### Fully visited triples

The following table lists the signed products for all fully visited triples. $R(i,j)=(k+j,i-k)$ is reflection exchanging the two arms. It interchanges $B,C$ and fixes $A,D$ as missing corners.

| Anchor | Types and products |
|---|---|
| $(-1,-1)$ | $(A,B,C,D)=(1,-1,1,-1)$ |
| $R(-1,-1)$ | $(A,B,C,D)=(1,1,-1,-1)$ |
| $(j,-j-1)$, $0\le j<k$ | $D=-1$ |
| $(j,-j-2)$, $0\le j<k-1$ | $A=-1$ |
| $(-1,-2)$, only if $k=1$ | $A=-1$ |
| $(-2-n,-2-n)$ and $(k-1-n,-k-2-n)$, $n\ge0$ | $B=1$ |
| reflections of the preceding two families | $C=1$ |

One can check the table by adjacent rows. At height zero the occupied columns are $-1,0$, with signs $+,-$. At height $-j$ for $j\ge1$ the left pair is $-j-1,-j$ with sign $+$. The other pair is $j-1,j$ with sign $-$ for $j\le k$, and $2k-j,2k-j+1$ with sign $+$ for $j>k$. A full triple requires a consecutive occupied pair in one row and at least one occupied site at those columns in the adjacent row. The first negative row has four consecutive sites. For $k=1$ the exceptional triple in the table joins that row to the row below.

### Free spins

All listed vertices are unvisited. The exterior graph is a chain of triangles joined at single vertices, with one edge at each junction. For three unbiased spins, three edge correlations $`(b_*,c_*,v_*)`$ can be realized with a simultaneous-negation invariant law exactly when
```math
 1+v_*\ \ge\ |b_*+c_*|,\qquad
 1-v_*\ \ge\ |b_*-c_*|. \tag{3}
```
Indeed the three edge products have product one. The probabilities of their four possible triples of signs $(s_1,s_2,s_3)$ are $(1+b_*s_1+c_*s_2+v_*s_3)/4$. Choose one root spin uniformly and propagate the sampled edge products through the chain. Choices on different triangles and junction edges can be made independently.

* **Top.** Set $v_j=(j,1-j)$ for $0\le j\le k+1$ and $w_j=(j+1,1-j)$ for $0\le j\le k$. Use the correlations $`(b_*,c_*,v_*)`$ in order on $v_jw_j,\ w_jv_{j+1},\ v_jv_{j+1}$. Their effects at anchor $(j,-j)$ have types $B,C,D$ respectively, each with sign $-1$.
* **Left exterior.** Set $f_n=(-1-n,1-n)$ and $h_n=(-2-n,1-n)$ for $n\ge0$. On $f_nh_n,\ f_nf_{n+1},\ h_nf_{n+1}$ choose correlations $(\rho,-1,-\rho)$ with $|\rho|\le1$. Their effects at $(-2-n,-n)$ have types $A,C,D$ with sign $+1$. The edge $f_0 v_0$ has correlation zero for now. A unit increase there contributes $-A+B$ at anchor $(-1,0)$, using the labels for the corresponding coefficients.
* **Right exterior.** Reflect the left exterior by $R$. The types $B,C$ are interchanged, with the right junction ending at $v_{k+1}$.
* **Interior.** Use independent chains of unbiased alternating spins, with correlation $-1$ on each consecutive edge. The chain $l_n=(-1-n,-2-n)$ for $n\ge0$ contributes on the edge $l_n l_{n+1}$ to type $B$ with visit sign $+1$ at $(-2-n,-3-n)$. Its reflection contributes similarly to $C$. For $k=1$ these chains coincide, so use a single chain contributing to **both** terms. Finally use the chain $m_j=(j,-2-j)$ for $0\le j\le k-2$ if nonempty. The edge $m_jm_{j+1}$ contributes to $A$ with visit sign $-1$ at $(j,-j-3)$.

The different interior chains and the exterior graph are independent. Other free spins are independent uniform signs. To check completeness, a contributing pair must lie in the same component and have sup distance one. On each inner chain this requires consecutive indices. In the top triangles the only extra such pairs are $w_j,w_{j+1}$, whose common square is entirely free. The analogous pairs $h_n,h_{n+1}$ on either side are also in entirely free squares. The only pairs between different exterior parts at that distance are the junction edges. Checking the one or two squares containing each remaining pair gives exactly the list. The construction only needs finite portions of the chains, as specified in §5.

## 4. Exact symbols and the choice of correlations

Define the two side weights
```math
 L=\frac{\lambda x^2}{1-q},\qquad R_0=\frac{\mu y^2}{1-q}.
```
From the tables, the normalized coefficients of $F,C^P_A,C^P_B,C^P_C,C^P_D$ in the limiting signed score, apart from the common sign $\omega$, are
```math
 \begin{array}{c|l}
 F & f=(S+3q-1-(3+S-q)d)/(1-q)\\[1mm]
 A & A_0+(L+R_0)\rho\\
 B & b_0-b_*\\
 C & c_0-c_*\\
 D & D_0-(L+R_0)\rho-v_*
 \end{array} \tag{4}
```
with
```math
 \begin{aligned}
 A_0&=q(3-S)+d(S^2-2S-q),\\
 b_0&=q(\mu-\lambda)+
       \frac{\mu y q+\lambda q^2-\lambda q^2y}{1-q}-R_0,\\
 c_0&=q(\lambda-\mu)+
       \frac{\lambda x q+\mu q^2-\mu q^2x}{1-q}-L,\\
 D_0&=-d-q(\lambda+\mu).
 \end{aligned}
```
For example, before division by $T_k$, the contribution to $A_0$ is
```math
 q(1+t^k)-y^2\sum_{j=0}^{k-2}t^j
 -{\bf1}_{k=1}qy+y^3\sum_{j=0}^{k-3}t^j ,
```
using zero for an empty sum. Dividing the last two terms together gives $y^3(1-\mu(1+t^{-1}+t^{-2}))$ even at $k=1$. The two geometric families of full $B$ triples sum to $(q^2+t^kyq)/(1-q)$, the inner chain subtracts $q^2y/(1-q)$, and the right exterior subtracts $T_kR_0$. The remaining type $C$ follows by symmetry. The linear symbol is $B_k/T_k$ from [FIELD.md](FIELD.md), §6.

### Non-axis directions

Suppose $0<x,y<1$. The value making $f=0$ is
```math
 d_0=\frac{S+3q-1}{3+S-q}.
```
It lies strictly between $d_1=q/S$ and $d_\infty=\min(x,y)$. Indeed $f(d_1)>0$ by the subcritical inequality at the center, and for $x\le y$ one has $f(x)=-(1+x)^2(1-y)/(1-q)<0$, with the other case symmetric. As $k$ increases, $d$ increases from $d_1$ to $d_\infty$. Thus a positive mixture of $k=1$ and some **fixed finite** larger $k$ realizes $d_0$ and nearby values, because (4) is affine in $d$ at fixed correlations. Each score is first divided by its own $T_k$.

To cancel the four triple symbols set
```math
 \rho=-A_0/(L+R_0),\qquad b_*=b_0,\qquad c_*=c_0,\qquad
 v_*=D_0+A_0. \tag{5}
```
We verify that these choices are strictly feasible at $d_0$. First $A_0<L+R_0$ throughout the interval of $d$. By affinity it suffices to check its endpoints. At $d_1$, $A_0=q-q^2/S<q$ while $L+R_0=(x^3+y^3)/(S(1-q))\ge q/(1-q)$. At $d_\infty=x\le y$,
```math
 A_0=x(y-x)-x^2(1-x)<y(y-x)/(1-q)=L+R_0 .
```
The remaining case is symmetric.

For positivity and (3) use $U=a-1,\ V=b-1$ and
```math
 H=(1+U)^2(1+V)^2(4+4U+4V+3UV).
```
At $d_0$, direct substitution into (4)–(5) gives
```math
 \begin{aligned}
 HA_0={}&2U^2V^2(U+V)+UV(U^2+V^2)+16U^2V^2\\
        &+13UV(U+V)+4(U^2+UV+V^2),\\
 H(1+v_*+b_*+c_*)={}&4UV(U+2)(V+2)(1+U)(1+V),\\
 H(1+v_*-b_*-c_*)={}&2(U+2)(V+2)
       (2U^2V^2+3UV(U+V)+2(U^2+V^2)),\\
 H(1-v_*+b_*-c_*)={}&2(1+U)P_0(U,V),\\
 H(1-v_*-b_*+c_*)={}&2(1+V)P_0(V,U),
 \end{aligned}
```
where
```math
 P_0(U,V)=U^2(V^3+2V^2+2V)
 +U(4V^3+11V^2+19V+8)+4V^3+8V^2+12V+4 .
```
All are positive for $U,V>0$. Consequently (5) has $|\rho|<1$ and strict inequalities in (3). By continuity choose a sufficiently small angular neighborhood and a fixed $\varepsilon>0$ so both $d=d_0-\varepsilon$ and $d=d_0+\varepsilon$ remain realizable with both mixture weights positive and with strict feasibility throughout its closure. The mixture weights and correlations are continuous in direction. The four triple symbols vanish for both choices, and the two linear symbols have opposite strict signs.

### Axis directions

At an axis take $0<x<1,\ y=1$. Use just $k=1$, with $d=d_1$. Here $A_0=x/(1+x)$ lies strictly between zero and $L+R_0$. The top correlations in (5) become
```math
 b_*=\frac{-x^2+x-1}{1+x},\qquad c_*=\frac{x(2x-1)}{1+x},\qquad v_*=-x.
```
Thus $`b_*+c_*=x-1`$ and $`|b_*-c_*|<1+x`$. Increase the correlation on the **common** inner chain from $-1$ to $-1+\epsilon$ for some small $\epsilon>0$. This is realized by independent edge products of that mean. Each of $b_0,c_0$ increases by $\epsilon\lambda q^2y/(1-q)$, since $\lambda y=\mu x$ at $k=1$. Use the increased values for $`b_*,c_*`$. Now both inequalities (3) are strict, and all triple symbols still vanish. Reflecting the second coordinate gives a second test with the same ratios at the axis and opposite $\omega$. Since $f(d_1)>0$, their signed linear symbols have opposite strict signs. By continuity the two tests work on a sufficiently small neighborhood of the axis, keeping the same $\epsilon$ and using the formulas for the respective orientation. Values of the local $b$ slightly below one cause no problem since $q<1$.

## 5. Passing to the plane and recovering absolute coefficients

We spell out the limiting step because the fields have no assumed spatial regularity. For fixed core width $k$ and arm length $K$ pairs, use the finite two-arm path of [FIELD.md](FIELD.md), §5. Keep the indicated spin law only on free vertices of the chains within sup distance $K/2$ of the core start in local coordinates, using their joint marginal. The marginal can be sampled on a finite portion containing all intervening edges. Outside this box use independent uniform free spins. For large $K$ the reads in and near this smaller box agree with the infinite-arm picture, and the bounded-endpoint completion avoids it. Thus all experiments use only finitely many nonwhite sites as needed.

Let $Y_{k,K}(z)$ denote the signed score in (2) without length for the truncated path based at $z$. For nonnegative continuous angular tests $\phi$ supported in the neighborhood, the positive-part estimate of [LINES.md](LINES.md), §4, holds for each of the finite set of widths used here:
```math
 \limsup_j\langle\phi (Y_{k,K})_+\rangle_j\le C_\phi e^{-cK}. \tag{6}
```
Indeed every triple whose contribution changes on completing the path is within one site in sup distance of an extra read, and its change is at most twice its absolute coefficient. This is exactly the bounded-distance modification of the proof of (12) in [FIELD.md](FIELD.md). It is uniform over the allowed spin laws.

For fixed $K$ and continuous choices of the edge means, the signed angular mean is computed by translating each coefficient to $z$ using the translation formula. As $K$ tends to infinity these finite symbols converge uniformly to (4) after normalization. Only boundedly many terms at the cut ends and geometric tails are omitted, with ratio $q$ uniformly below one. In particular, for a normalized positive mixture $Y_K$ of the scores $Y_{k,K}/T_k$ with the continuous choices of §4,
```math
 \lim_{K\to\infty}\limsup_{j\to\infty}
 \left|\langle\phi (Y_K-\omega f F)\rangle_j\right|=0 . \tag{7}
```
The mixture weights may depend on direction. There are finitely many widths and the weights are bounded. Inequality (6) therefore still bounds the positive part of $Y_K$. Applying (6)–(7) to the two tests with opposite strict signs of $\omega f$, and dividing the nonnegative angular test by the respective absolute symbols as in [FIELD.md](FIELD.md), §6, proves
```math
 \langle\phi F\rangle_j\longrightarrow0 \tag{8}
```
for every continuous test supported there, by taking positive and negative parts.

Fix either of the two successful tests. The strict margins in (3) allow the correlation on any single edge of the top triangle at $j=0$ to be moved in either direction by a fixed small amount $\delta>0$, keeping its other two correlations fixed. Here the index of the triangle is unrelated to the averaging index. Independently for each start $z$ choose the direction of change to increase the score. The list of contributing pairs in §3 shows that for type $i=B,C$ or $D$ the increase in the normalized mixture is exactly
```math
 \delta\bigg(\sum_k\frac{\theta_k}{T_k}\bigg)|C^P_i(z)|,
```
where $\theta_k$ are the mixture weights and the parenthesis is bounded below by a positive constant. Only this edge contribution changes, even though nonadjacent spins in the chain may have changed correlations. The **unperturbed** signed mean vanishes in the iterated limit by (7) and (8). Apply (6) to the perturbed score and let $K$ grow to obtain $\langle\phi |C^P_i|\rangle_j\to0$ for each of these types and every nonnegative continuous test supported there. This step does not require continuity of the perturbation signs.

Now vary the left junction correlation at $f_0v_0$ in the same way. This gains the absolute difference of the $A$ and $B$ coefficients at the common local anchor $(-1,0)$ times the same positive factor. The absolute $B$ mean already tends to zero. Undoing the fixed translation by the positive translation multiplier yields the same limit for $|C^P_A|$. Reanchoring and permutations give the result for every original $|C_i|$.

Finally use the four simple paths and their four mirrors with detours from [EVEN.md](EVEN.md), §5, with independent uniform free spins. For fixed arm lengths all their triple contributions have vanishing absolute mean. Their linear signed means vanish by (8). Estimate (6) and the two stencil combinations of that note now give $\langle\phi |F(z)+F(z+Pe_1)|\rangle_j\to0$ by taking long arms. The reverse triangle inequality and $a>1$ bounded away from one on the neighborhood imply $\langle\phi |F|\rangle_j\to0$. A finite partition of unity on the circle contradicts the definition of $Z_j$. This proves (1).

## 6. Reproduction

Run `python -B plaquette_check.py` in this directory. The [checker](plaquette_check.py) enumerates every possibly contributing pair in the indicated components independently of the symbol formulas at sample widths. It checks the periodic cancellation and single-pair gains, and compares the geometric sums and the polynomial identities at exact rational parameters. See [plaquette-check.txt](plaquette-check.txt). The proof of the general inequalities uses the displayed identities, without numerical optimization.
