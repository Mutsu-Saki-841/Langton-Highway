# Optimal exponential rate for a fixed additive field on the plane

The weight of a black cell may be any function of **both** coordinates. No geometric formula, level dependence, sign condition or spatial regularity is imposed. The correction may know the board and the past. A [separate argument](EVEN.md) allows arbitrary even-order spin interactions as well. This note shows that, for the clock class specified below, the [critical product curve](CRITICAL.md) gives the optimal exponential rate on every fixed rectangle aspect ratio.

## 1. Statement

Let $P_t=(x_t,y_t)$ be the site of a read, $h_t$ its incoming heading and $g_t$ the product of the two step signs. A step has sign $+1$ for east or north and $-1$ for west or south. Write $\kappa=x_t+y_t+|h_{t,x}|\bmod 2$, constant along a path. Fix either value of $\kappa$. Let $F:\mathbb Z^2\to\mathbb R$ be fixed. Suppose there is a correction $J_t$ satisfying
```math
 J_{t+1}-J_t-g_t F(P_t)\ge1 \tag{1}
```
on every path with that $\kappa$ starting from any finite-support colouring. At each fixed site $p$, assume a bound $|J_t|\le C_p<\infty$ uniform over all visits, headings, boards and histories. The constants $C_p$ may grow arbitrarily fast. Histories may be initialized at the beginning of each path.

This is the unit-increment condition for
```math
 -(-1)^\kappa\sum_{p\in B}(-1)^{p_x+p_y}F(p)+J,
```
where $B$ is the set of black sites. Indeed $g_t=(-1)^{\kappa+x_t+y_t}\sigma_t$, with $\sigma_t=1$ for white and $-1$ for black. For fixed $\kappa$ the weight on $B$ can thus be **any fixed linear field**. One may allow different fields on the two values of $\kappa$ and apply the result separately.

For real $u,v>0$ set
```math
 D_R=\{(x,y)\in\mathbb Z^2: |x|\le uR,\ |y|\le vR\},\qquad
 \Lambda(u,v)=\min_{\substack{a,b>1\\(a-1)(b-1)(a+b+3)=4}}(u\log a+v\log b).
```
The minimum exists since the objective goes to infinity at both ends of the curve.

**Theorem.**
```math
 \boxed{\displaystyle
 \liminf_{R\to\infty}\frac1R\log\sum_{p\in D_R}(1+|F(p)|)
 \ \ge\ \Lambda(u,v).} \tag{2}
```
A clock with the minimizing product weights in [CRITICAL.md](CRITICAL.md) attains this exponential rate. In the square case the minimizer is $a=b=\alpha=(3+\sqrt{17})/4$ and $\Lambda(1,1)=2\log\alpha$. In fact on the critical curve $ab=(a+b+1)^2/(a+b+3)$ is increasing in $a+b$. The minimum sum occurs at equality of $a,b$, by the arithmetic-geometric mean inequality applied to $a-1,b-1$.

For the clock range over initial colourings supported inside $D_R$ even with a fixed central pose, choose the two black sets consisting of the cells with positive and negative field coefficients respectively. Their field values differ by $\sum_{D_R}|F|$ and the two corrections by at most $2C_0$. Thus (2) also lower-bounds the exponential rate of that range. The upper estimate for the attaining clock follows by summing its two geometric products over the rectangle, with its correction bounded at the center. This is a restriction on **one fixed clock**. It does not lower-bound actual escape times, or exclude nonlinear functions of the board or a different field for every rectangle size.

### What the proof uses

For any finite alternating-axis path $\gamma$ define its signed counts
```math
 v_\gamma(p)=\sum_{t:P_t=p}g_t .
```
Include the edge before the first read and the step out of the last read to define the products. A path is realizable if and only if successive products at each site alternate. For sufficiency, assign the required colour at the first visit to each site and use the flip rule. In particular $|v_\gamma(p)|\le1$. Reversing the order of the read sites and reversing all edges preserves $g$ at each read and switches $\kappa$, because the incoming and outgoing axes are different. It changes the first and terminal positions by at most one step from the old terminal and first positions respectively.

Consequently (1) gives the following estimate for every realizable test path whose first and terminal positions are in a fixed finite box, **without** needing to check its $\kappa$:
```math
 |\gamma|+\sum_p v_\gamma(p)F(p)\le C . \tag{3}
```
Here $|\gamma|$ is the number of reads and $C$ depends on the box enlarged by one, independently of the number of reads and of the rest of the path. We will only apply (3) with such bounded endpoints. Under a signed permutation of the coordinates all products pick up the same factor $\omega$, the product of the two coordinate signs.

The proof has two stages. A family of long paths scanning rectangular arrays forces some positive exponential growth. Then an averaging argument at the lower exponential rate and two families of paths with long incoming and outgoing arms give the sharp bound.

## 2. Nine paths with shared endpoints

Start a read at $(0,0)$ facing east. A bit 1 prescribes product $g=+1$, a bit 0 prescribes $g=-1$. Thus from incoming vector $(d_x,d_y)$ the outgoing vector is $(g d_y,g d_x)$. The following complete paths stay in the five columns $0,\ldots,4$ and four rows $0,\ldots,3$, then step south from $(2,0)$ to $(2,-1)$.

| Coefficient $c_i$ | Product bits |
|---:|:---|
| $-1$ | `111110100101110001111` |
| $2$ | `11000` |
| $-3$ | `11101000101101000` |
| $-1$ | `111111000111010010111` |
| $2$ | `1111110001111` |
| $1$ | `1111000010111` |
| $3$ | `11101001011100011` |
| $1$ | `1111101000011` |
| $-4$ | `111100011` |

Call these paths $\gamma_i$. Applying the displayed step recurrence checks that each is realizable and gives
```math
 \sum c_i=0,\qquad \sum |c_i|=18,\qquad
 \sum_i c_i v_{\gamma_i}=4\delta_{(1,0)}. \tag{4}
```
The optional [checking script](field_check.py) verifies this by reading the corresponding colours and applying the flips.

Under any fixed translation and signed permutation, let $V_i$ be the sum of $gF$ along choice $i$ and let $p$ be the image of $(1,0)$. The two weighted means using positive and negative coefficients, with weights $|c_i|/9$ on their respective sets, differ by $4\omega F(p)/9$. Hence
```math
 \max_i V_i\ \ge\ \frac1{18}\sum_i |c_i|V_i+\frac29|F(p)|. \tag{5}
```
Both the gain in (5) and the cancellation in (4) will be used.

## 3. Excluding subexponential growth

Let $W$ be a multiple of 42. Fill the square of sites $0\le x,y<W$ with $6$ by $7$ tiles. The path runs along rows of tiles, starting in the bottom row and reversing the horizontal direction at each new row. The number of rows $W/7$ is even.

In an eastward tile use one of the nine paths with its origin at $(0,2)$ relative to the tile, and then append the seven read sites
```math
 (2,-1),\ (3,-1),\ (3,-2),\ (4,-2),\ (4,-1),\ (5,-1),\ (5,0)
```
relative to the **path** origin. The last step is east into the next tile. In westward rows use the mirror tile, $x\mapsto5-x$ in tile coordinates. The appended sites are all fresh and disjoint from the nine choices. Each tile starts at a prescribed pose and gives the same outgoing pose for every choice.

The first read is at $(0,2)$ facing east. To turn from one row to the next, after leaving the right side in row $y$, make seven upward steps separated by six horizontal steps alternating between columns $W,W+1$. Then go west into the next tile. At the left side use the mirror connector in columns $-1,-2$. At the last left exit, from row $y$, use sites $(-1,y),(-1,y-1),(-2,y-1),(-2,y-2)$ and go west into column $-3$. Descend to row 2, alternating vertical steps with horizontal ones between columns $-3,-4$. Stop upon reaching row 2. These connectors meet neither a tile nor one another, so all choices in all tiles are independent. The first and terminal positions are bounded independently of $W$. All reads are in $[-4,W+1]\times[0,W-1]$.

Choose a maximizing path independently in each tile. The first term on the right of (5), together with its seven fixed additional reads, gives a periodic signed pattern of period $6$ horizontally and $14$ vertically within the tiled square. Its coefficient sum over a period is zero, because one tile is the horizontal mirror of the other, reversing $g$. There are two distinguished sites $p$ per period. Apply (3) to all 84 translations by $(i,j)$ with $0\le i<6,\ 0\le j<14$. In the common interior
```math
 I=[5,W-1]\times[13,W-1]
```
the periodic terms cancel exactly, and every site receives two gains from (5). All reads lie in $O=[-4,W+6]\times[0,W+12]$. Outside $I$, discard all nonnegative gains in (5) and bound the absolute coefficient in each placement by one. This holds for both the weighted tile averages and the connectors, by $|v_\gamma|\le1$ and disjointness. The number of reads across the paths is at least $84 W^2/42=2W^2$, using only one read per tile. Thus, writing $M(S)=\sum_{p\in S}(1+|F(p)|)$ over lattice sites,
```math
 2W^2+\tfrac49\sum_I|F|\le C+84\sum_{O\setminus I}|F|,
 \qquad M(I)\le C'+189M(O\setminus I). \tag{6}
```
The same estimate holds under any fixed translation and signed permutation, with constants allowed to depend on that choice.

Put $K_0=2\cdot189\cdot88$ and take $W>K_0+14$. Use the placements
```math
 (x,y)\longmapsto(\sigma(x-5-j),\,\tau(y-13-j)),
 \qquad \sigma,\tau\in\{-1,1\},\quad 0\le j<K_0 .
```
Set $r=W-K_0-13$ and $M_r=M([-r,r]^2)$. Each site of this centered square lies in at least $K_0$ placed interiors by the quadrant matching its signs. Each placed outer rectangle lies in $[-W-1,W+1]^2$. For a fixed site of $[-r,r]^2$ and a fixed sign pair, the site can lie in a placed outer strip only at the low-coordinate edges before applying $\sigma,\tau$. These strips have widths 9 and 13. Hence the site belongs to at most $4(9+13)=88$ placed outer strips. For sites beyond the centered square use the bound $4K_0$. Adding (6) gives
```math
 K_0 M_r\le C''+189\cdot88 M_r
           +4K_0\cdot189(M_{W+1}-M_r).
```
The constant is independent of $W$ since all shifts are bounded independently of $W$. Since $M_r\to\infty$, eventually
```math
 M_{r+K_0+14}\ge(1+1/(16\cdot189))M_r .
```
The available $r$ are spaced by 42. By monotonicity one can iterate along a subsequence whose fixed stride is any multiple of 42 at least $K_0+14$. This proves
```math
 \liminf_{r\to\infty}r^{-1}\log M_r>0 . \tag{7}
```

## 4. Averaging at the lower exponential rate

Suppose (2) fails. Write $L$ for the liminf on its left, which by (7) is strictly positive and by assumption is less than $\Lambda(u,v)$. Take an even integer $p$ so large that $2^{1/p}L<\Lambda(u,v)$, and define the differentiable norm away from zero
```math
 \nu(x,y)=\left(|x/u|^p+|y/v|^p\right)^{1/p},\qquad
 \ell=\liminf_{t\to\infty}t^{-1}\log M(\{\nu\le t\}).
```
Norm comparison and (7) give $0<\ell\le L$, since $`\{\nu\le t\}\subset D_t`$. Hölder's inequality gives
```math
 u|\nu_x|+v|\nu_y|\le2^{1/p}. \tag{8}
```

We construct weights $w_j(z)$ with $z\in\mathbb Z^2$ whose normalized mass for $|F|$ escapes to infinity and whose local translation ratios depend only on direction. Let $\epsilon_j=j^{-2}$ and take $T_j\ge j^5$ tending to infinity so that
```math
 M(\{\nu\le T_j\})\le e^{(\ell+\epsilon_j)T_j},\qquad
 M(\{\nu\le T_j/2\})\ge e^{(\ell-\epsilon_j)T_j/2}.
```
This is possible by the definition of the liminf. Put
```math
 w_j(z)=\mathbf 1_{\nu(z)\le T_j-j}
 \exp\!\left[-\ell\nu(z)-j^{-1}|\nu(z)-T_j/2|\right],
 \qquad Z_j=\sum_z w_j(z)|F(z)|.
```
For large $j$ the exponential is decreasing in $\nu$. The inner half therefore gives
$Z_j\ge \frac12 e^{-\epsilon_j T_j/2}$, since the count of sites there is only $O(T_j^2)$. For any fixed finite set, its total $w_j$ divided by $Z_j$ tends to zero. Also the weighted $|F|$ mass within any fixed distance of the cutoff $\nu=T_j-j$, using the exponential even just beyond that cutoff, is $o(Z_j)$. Indeed its unnormalized bound is
```math
 \exp\!\left[\epsilon_j T_j-T_j/(2j)+O(j)\right]
```
from the outer mass estimate. The strip is still inside $\nu\le T_j$ for large $j$.

For a continuous function $\phi$ on the unit circle let $\phi_z=\phi(z/|z|_2)$ for $z\ne0$, using the direction $(1,0)$ at the origin. Put $\xi(z)=\ell\nabla\nu(z)$ for $z\ne0$, also a function of direction, with the same convention at zero. For any fixed displacement $d\in\mathbb Z^2$ and $G=F$ or $G=|F|$,
```math
 \frac1{Z_j}\sum_z w_j(z)\phi_z G(z+d)
 =
 \frac1{Z_j}\sum_z w_j(z)\phi_z e^{\xi(z)\cdot d}G(z)+o(1). \tag{9}
```
To see this, shift the summation variable. Omit the negligible cutoff strip and bounded neighborhoods of the origin. Away from them,
$\nu(z)-\nu(z-d)=\nabla\nu(z)\cdot d+o(1)$ uniformly as $`|z|_2\to\infty`$, by homogeneity and continuity of the gradient on directions. The extra absolute-value term changes by at most $\nu(d)/j$, and $`\phi_{z-d}-\phi_z\to0`$ uniformly. All these errors are integrated against normalized $|F|$ mass at most one. This proves (9) without requiring an angular limit measure.

## 5. Paths with two arms

Choose a signed permutation $P$ mapping local vectors to the original coordinates and write $z=P(X,Y)$. We work in a small open set of directions where $X$ is positive and comparable to $|z|_2$, and $Y\ge-\eta X$ for a sufficiently small fixed $\eta>0$. The parameters of the norm are exchanged if necessary. At a given non-axis direction one can always arrange $X,Y>0$, with the larger coordinate first. At an axis direction both choices for the sign of the second coordinate will be used.

A core is one of the nine paths of §2 or a path with the following list of read sites, for any fixed integer $k\ge1$:
```math
 (0,0),\ (0,-1),\ (1,-1),\ (1,-2),\ldots,\ (k-1,-k),\ (k,-k).
```
Its first arrival is east and its last departure south. All products on this latter core are negative. Each type of core starts at $A=(0,0)$ and finishes at a read $B=(k,-l)$, where $k=2,l=0$ for the nine paths and $l=k$ for the displayed path. Append arms of $2K$ reads at each end. In the following lists the left arm is read in reverse order, then the core is read, then the right arm is read in the listed order:
```math
 \begin{array}{ll}
 \text{left, from }A\text{ outwards}:&(-i-1,-i),\ (-i-1,-i-1),\\
 \text{right, from }B\text{ outwards}:&(k-i,-l-i-1),\ (k-i-1,-l-i-1),
 \end{array}
 \quad 0\le i<K .
```
Use arrival east at the left end and departure south at the right end. The arms are disjoint from each other and the core. All arm products in the local coordinates are positive. Define the signed sum on this translated portion by
```math
 Y_K(z)=\sum_d \omega v_K(d)F(z+Pd), \tag{10}
```
where $v_K$ is the signed count in the local coordinates.

### Returning both ends to a fixed neighborhood of the origin

The following elementary extension is important because (3) gives no control of endpoint corrections at a distant site. For each fixed $K$ and all sufficiently distant $z$ in the chosen directions, the part (10) is contained in a realizable path with both ends in a fixed box. The extra sites $z+Pd$ can be chosen to satisfy
```math
 \|d\|_\infty\ge K-C,\qquad
 \nu(z)-\nu(z+Pd)\ge c_1\|d\|_\infty-C \tag{11}
```
for constants $c_1>0,C$ independent of $K,z$. The threshold on $|z|_2$ can depend on $K$.

Here are details. Use local coordinates for positions and extend the diagonal arms from $K$ to
```math
 h=\max(K,\min(X,Y))
```
pairs. We may take $X\ge K+6$. Write $U=X-h,\ V=Y-h$. The outermost sites are now $(U,V)$ and $(U+k,V-l)$. Continue outwards from the left arm by a west step and from the right by a south step, preserving all products counted in (10).

* If $V>0$ then $U=0$. On the left step west to column $-1$ and descend towards zero by alternating south steps with horizontal steps between $-1,-2$. On the right descend with horizontal steps between $k,k+1$. If the right height is already nonpositive, use just the first south step. These tails are separated, and the original arms before extension lie inward from the new columns or above the new sites.
* If $U<6$ and $V\le0$, then $V=0$ by $X\ge K+6$. Use just the two prescribed steps.
* Otherwise $U\ge6$ and $V\le0$. Continue west from the left site to column 4, using a vertical step between west steps and alternating heights $V,V+1$. On the right, begin with the south step, then go west to column $-4$, alternating heights $V-l-1,V-l-2$. The two corridors are disjoint. Upon reaching their target columns, climb north to height zero if needed, with intervening horizontal steps in columns $4,3$ on the left and $-4,-5$ on the right. The corridor ending at column 4 is above the one ending at $-4$, so its upward continuation cannot meet the latter. The continuation at $-4$ lies to the left of the former.

In these descriptions the last point on the left supplies the incoming edge of the first read, and the last point on the right is the terminal position. The newly used sites are fresh. Their endpoints remain in a box depending at most on the core. In the westward case the first new left site is strictly west of the original left arm. The lower corridor lies below both original arms until its final climb, which takes place to the west of all other sites. These facts also show the lower bound on $`\|d\|_\infty`$ in (11) up to an additive constant depending only on the core.

For the norm bound first suppose $Y\ge K$. During simultaneous decrease of two nonnegative coordinates, the rate of decrease of $\nu$ is at least $1/\max(u,v)$. Indeed Euler's identity and positivity of the partial derivatives give
$\nu\le\max(X,Y)(\nu_x+\nu_y)$ and $\nu\ge\max(X,Y)/\max(u,v)$. After the diagonal part, one coordinate is zero up to a fixed offset. The remaining principal coordinate decreases to a bounded value. Offsets caused by the core and the alternating steps cost only a fixed additive constant by the triangle inequality.

If $Y<K$, take $X$ sufficiently large compared with $K$. The diagonal part then has just $K$ pairs. Up to a bounded offset the remaining sites proceed west, and then turn north near the vertical axis. Choose $\eta$ so small that the first partial derivative of $\nu$ in local coordinates is bounded below by a positive constant for $|Y/X|\le4\eta$. When $X\ge K/\eta$, one has $|Y-K|\le2\eta X$. Thus up to the halfway point of the decrease of $X$ the slope on the westward line of constant height $Y-K$ stays within the indicated range. We compare each actual site separately to the corresponding site of this line, paying an additive constant by the triangle inequality without any accumulation. Each westward unit thus decreases the norm at a uniform positive rate. Also $\nu(X,Y)-\nu(X-K,Y-K)\ge cK$ for some $c>0$, by shrinking $\eta$ so that the magnitude of the derivative in the second coordinate, $|\nu_y|$, is less than half the lower bound for $\nu_x$ in that cone. Beyond the halfway point the norm cannot increase except by a bounded amount from the alternating steps, since first the absolute horizontal coordinate and then the absolute vertical coordinate decrease up to bounded offsets. The norm drop there is therefore at least a positive multiple of $X$ minus a constant, and all displacements are $O(X)$. This proves (11).

### Consequence for positive parts

For a nonnegative continuous function $\phi$ supported in this angular neighborhood, (3) and (11) imply for sufficiently large $K$
```math
 \limsup_{j\to\infty}\frac1{Z_j}
 \sum_z w_j(z)\phi_z\, (Y_K(z))_+
 \ \le\ C_\phi e^{-c_2 K} \tag{12}
```
with $c_2>0$. Here $t_+=\max(0,t)$. To see this, the completed path gives
$Y_K(z)\le C+\sum_{\rm extra}|F(z+Pd)|$.
The constant term is negligible. Indeed $\sum w_j/Z_j\to0$ using the bound for $Z_j$ and $\sum_z\exp(-(\ell-1/j)\nu(z)-T_j/(2j))=O(\exp(-T_j/(2j)))$. The excluded bounded set of $z$ for fixed $K$ is negligible as well.

For all sufficiently large $K$, each extra site has smaller norm and thus belongs to the cutoff if $z$ does. The ratio $w_j(z)/w_j(z+Pd)$ is at most
$\exp[-(\ell-1/j)(\nu(z)-\nu(z+Pd))]$.
By (11) it is bounded by $`C'e^{-c_3\|d\|_\infty}`$ for large $j$, with $c_3>0$. For each fixed $d$, summing $w_j(z+Pd)|F(z+Pd)|$ over $z$ costs at most $Z_j$. There are $8n$ integer displacements with $`\|d\|_\infty=n\ge1`$. Summing from $n\ge K-C$ proves (12) with any $0<c_2<c_3$.

## 6. Two signs in every direction

Consider the normalized linear functional on continuous angular functions
```math
 \mathcal A_j(\phi)=Z_j^{-1}\sum_z w_j(z)\phi_z F(z).
```
Its absolute value is at most $`\|\phi\|_\infty`$. At a given direction write
```math
 a=\exp(\xi\cdot Pe_1),\qquad b=\exp(\xi\cdot Pe_2)
```
for the two local translation ratios. The axes here follow the orientation of the chosen paths. Choose them at the center of the neighborhood with $X>0,\ Y\ge0$. Thus $a>1,b\ge1$. By (8) we have
```math
 (a-1)(b-1)(a+b+3)<4. \tag{13}
```
Indeed in the original order the weighted sum of the absolute log ratios is at most $2^{1/p}\ell<\Lambda(u,v)$. If both ratios exceed one and the expression in (13) is at least 4, decreasing both log ratios by the same scale factor until equality contradicts the minimum defining $\Lambda$. If $b=1$ then (13) is immediate.

For any fixed core define its symbol $A_K$ by replacing $F(z+Pd)$ in (10) by $a^{d_x}b^{d_y}$. This is a continuous function of direction. By (9),
```math
 Z_j^{-1}\sum_z w_j(z)\phi_z Y_K(z)=\mathcal A_j(\phi A_K)+o(1)
 \quad(j\to\infty,\ K\text{ fixed}). \tag{14}
```
Since $ab>1$ at the central direction, the two arms have convergent geometric sums, uniformly on a sufficiently small neighborhood. Thus $A_K$ tends uniformly there to a limit $A$. From (12) and (14),
```math
 \limsup_j\mathcal A_j(\phi A)\le0 \tag{15}
```
for every nonnegative continuous $\phi$ supported in the neighborhood. We first take $j\to\infty$ and then $K\to\infty$.

For the core with $k$ down-right pairs the limit, apart from the common factor $\omega$, is
```math
 B_k(a,b)=
 \frac{b+1+(a+1)t^k}{ab-1}
 -\sum_{i=0}^k t^i-\frac1b\sum_{i=0}^{k-1}t^i,\qquad t=a/b .
```
This follows by summing the two arms and subtracting all $2k+1$ core weights. In particular
```math
 B_1=\frac{4-(a-1)(b-1)(a+b+3)}{b(ab-1)}>0 .
```
At a direction with $a,b>1$ some fixed $k$ gives $B_k<0$. If $t=1$ the subtracted sums grow linearly. If $t>1$ then
```math
 \lim_{k\to\infty} B_k/t^k
 =(a+1)\left(\frac1{ab-1}-\frac1{a-b}\right)<0 .
```
If $t<1$ interchange $a,b$ and use $B_k(a,b)=t^kB_k(b,a)$. At an axis direction where $b=1$, reflect the second coordinate of the $k=1$ test. Its local ratio stays one there, and $\omega$ changes sign. The extension of §5 applies to both choices in a small cone about that axis.

Consequently, at **every** direction there are two tests, one with limit $A_+>0$ and one with limit $A_-<0$. Shrink the neighborhood so both inequalities are strict throughout its closure and both arm series converge uniformly there. Apply (15) first with $\phi/A_+$ and then with $\phi/(-A_-)$ for a nonnegative continuous $\phi$ supported inside. This gives
```math
 \mathcal A_j(\phi)\longrightarrow0 . \tag{16}
```
By taking positive and negative parts the same is true for signed continuous test functions supported there.

## 7. From signed averages to absolute mass

Use the nine paths with identical arms in each of these neighborhoods. Fix $K$. By (14) and (16), the normalized signed sum of $\phi_z Y_K(z)$ tends to zero for every one of these paths. Combining this with (12) and $|t|=2t_+-t$ gives
```math
 \limsup_j Z_j^{-1}\sum_z w_j(z)\phi_z |Y_K(z)|
 \le 2C_\phi e^{-c_2 K}.
```
By (4) their indicated integer combination cancels every arm term and leaves $4\omega F(z+Pe_1)$. Use the triangle inequality and let $K\to\infty$ to conclude
```math
 \lim_j Z_j^{-1}\sum_z w_j(z)\phi_z |F(z+Pe_1)|=0.
```
Translation by (9) gives the same conclusion with $|F(z)|$ since the factor $e^{\xi\cdot Pe_1}$ is bounded below by a positive constant.

A finite covering of the circle by these neighborhoods and a continuous nonnegative partition of unity subordinate to it give the same limit for $\phi=1$. This contradicts the definition of $Z_j$. The proof of (2) is complete.

## 8. Finite checks

The proof uses only the explicit paths and scalar estimates above. The optional [field_check.py](field_check.py) uses no external packages. It verifies the nine products by literal right and left turns, checks the integer identity, checks the periodic cancellation, and tests complete paths over a finite range of dimensions and offsets including cases on both sides of an axis. It also checks the arm sums at rational parameter pairs. See [field-check.txt](field-check.txt).

~~~text
python -B field_check.py
~~~

