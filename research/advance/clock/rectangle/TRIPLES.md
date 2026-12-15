# All connected triples can occur together

This strengthens [PLAQUETTE.md](PLAQUETTE.md) by permitting both straight and bent triples **in the same clock**. The shapes are exactly the connected sets of three distinct sites in the nearest-neighbor square lattice. The proof changes the correlations of the free spins in that note. Eight polynomial sign checks suffice. The [exact checker](triple_check.py) uses only integer and rational arithmetic.

## 1. Statement and reduction

Keep the hypotheses of [PLAQUETTE.md](PLAQUETTE.md), §1. In addition to the four missing-corner triples and all even interactions, include the terms
```math
 \tfrac12\sum_{p,i=1,2} C^{\rm line}_i(p)
   (r_pr_{p+e_i}r_{p+2e_i}-r_p^0 r_{p+e_i}^0 r_{p+2e_i}^0).
```
As before all coefficients are fixed arbitrary functions on the plane. Each additional even interaction is on a finite set and each site belongs to only finitely many such sets. The correction is bounded at each fixed position uniformly over boards and histories. The unit-increment hypothesis holds for all initial boards of finite support in a fixed $\kappa$ class.

**Theorem.** For any $u,v>0$, $D_R=[-uR,uR]\times[-vR,vR]\cap\mathbb Z^2$,
```math
 \liminf_{R\to\infty}\frac1R\log
 \sum_{p\in D_R}\bigg(1+|F(p)|+\sum_{i\in Q}|C_i(p)|
                        +\sum_{i=1}^2 |C^{\rm line}_i(p)|\bigg)
 \ \ge\ \min_{\substack{a,b>1\\(a-1)(b-1)(a+b+3)=4}}(u\log a+v\log b).
```
If the even interactions have uniformly bounded diameter, the same lower rate holds for the range over initial boards supported in $D_R$ with a fixed central pose. The pure [product clocks](CRITICAL.md) attain the rate. This covers arbitrary functions of the four colours on each unit square and arbitrary functions of three consecutive colours on each row or column, all together. The [mixed extension](MIXED.md) also allows higher consecutive odd products on rows and columns.

The range proof of [PLAQUETTE.md](PLAQUETTE.md), §1, carries over using the same modulus 5. Its path inequality (2) applies literally with the two further types of triples. We describe the changes needed for the two stages of that proof.

### Positive growth

Use exactly the periodic experiment of [PLAQUETTE.md](PLAQUETTE.md), §2. The baseline sums for fully visited axial triples vanish by glide reflection. None of the ten correcting pairs or the four extraction pairs in the two tables affects an axial triple. For a horizontal free pair this follows because neither immediately adjacent site on its line is visited. A diagonal pair cannot be in an axial triple.

In two further separate experiments use the ten correcting pairs and add a single free pair per eastward tile. The pair $(3,4),(4,4)$ affects only the horizontal axial triple at $(2,4)$ with sign $-1$ among axial triples. The pair $(0,4),(0,5)$ affects only the vertical axial triple at $(0,3)$ with sign $+1$ among axial triples. These choices may also affect missing-corner triples, whose absolute coefficients are already controlled by the first four experiments.

More precisely, with $`M_*`$ now including both additional absolute coefficients, the first four experiments bound the missing-corner mass in the common interior $I$ by $`O(1)+O(M_*(O\setminus I))`$. The two additional experiments bound the axial mass there by that same form of bound plus a constant times the missing-corner mass in $O$. The latter is absorbed by the first bound on $I$ and the definition of $M_*$ outside $I$. The linear experiment and the placement count are unchanged. This gives strictly positive lower exponential growth.

## 2. The augmented angular calculation

Suppose the claimed bound fails. Use the normalization and small angular neighborhoods of [PLAQUETTE.md](PLAQUETTE.md), §3, including both axial fields in the absolute mass. At a given central direction choose local coordinates so that $a\ge b\ge1$ and $a>1$. This is possible by ordering the two positive or zero directional derivatives. The first local position coordinate is positive and comparable to radius in a neighborhood, as required by [FIELD.md](FIELD.md), §5. The comparison constant can depend on that neighborhood.

Use the definitions
```math
 x=1/a,\quad y=1/b,\quad t=y/x,\quad q=xy,\quad S=x+y,
 \qquad T_k=\sum_{j=0}^k t^j,\qquad
 d=x(1-1/T_k)=y(1-t^k/T_k).
```
After normalization by $T_k$ we allow a convex mixture of widths as in [PLAQUETTE.md](PLAQUETTE.md), §4. Write $d$ also for the resulting affine average, and put
```math
 \lambda=1-d/x,\qquad \mu=1-d/y,\qquad
 L=\lambda x^2/(1-q),\qquad R_0=\mu y^2/(1-q).
```
Keep the coefficients $A_0,b_0,c_0,D_0$ of (4) in that note. Keep the inner chains, including the common chain for $k=1$, with edge correlations $-1$. Keep both junctions at zero. Set
```math
 \rho=-\frac{A_0}{L+R_0},\qquad v_*=D_0+A_0.
```
The left and right exterior triangles retain the first and third correlations $\rho,-\rho$ of that note. Their middle correlations will be adjusted separately. The last correlation on every top triangle remains $v_*$.

### Extra straight triples

Use the free-site notation $v_j,w_j,f_n,h_n$ and reflection $R$ of [PLAQUETTE.md](PLAQUETTE.md), §3. The possible horizontal contributions are as follows. Reflect them by $R$ for the vertical list. The signs shown omit the common orientation sign.

| Anchor | Free pair | Sign |
|---|---|---:|
| $(-2,-1)$ | none | $-1$ |
| $(-1,-1)$ | none | $1$ |
| $(j-1,1-j)$, $1\le j\le k$ | $v_j,w_j$ | $-1$ |
| $(-3-n,-n)$, $n\ge0$ | $f_{n+1},h_{n+1}$ | $1$ |
| $(k-n-1,-k-n-2)$, $n\ge0$ | $R(f_{n+1}),R(h_n)$ | $1$ |

This follows directly from the occupied row pairs in that note. Every run of visits in a row has length at least two for the infinite-arm path. A triple with only one visit must therefore use two consecutive free sites next to a run. The independent inner chains have at most one site in any row or column. The pair from the outer graph on each available side is exactly the one listed.

Set the first top correlation on $v_j,w_j$ equal to a common $b'$ for $1\le j\le k$ and zero at $j=0$. Set the second correlation on $w_j,v_{j+1}$ equal to a common $c'$ for $0\le j<k$ and to $c_{\rm end}$ at $j=k$. The horizontal and vertical symbols then are respectively
```math
 \lambda q(1-x)+x(L-R_0)\rho-(1-\mu)b',\qquad
 \mu q(1-y)+y(R_0-L)\rho-(1-\lambda)c'.
```
For instance the two horizontal exterior sums in the table are $x L\rho$ and $-x R_0\rho$. The weight of top indices $1,\ldots,k$ in the horizontal symbol is $\sum_{j=1}^k t^{j-1}/T_k=1-\mu$. The middle correlations of the exterior triangles affect neither axial symbol.

Define
```math
 P_B=\lambda y^2(1-x)+y(L-R_0)\rho,\qquad
 P_C=\mu x^2(1-y)+x(R_0-L)\rho,\qquad
 b'=\frac{xP_B}{d},\quad c'=\frac{yP_C}{d}. \tag{1}
```
This annihilates both axial symbols. The averages of the first and second top correlations for the missing-corner symbols are $P_B$ and $P_C+\mu c_{\rm end}$, respectively.

### Adjusting the exterior triangles

Put
```math
 \Delta_B=P_B-b_0,\quad\Delta_C=P_C-c_0,\quad
 \tau=\min\{\Delta_C,(1+\rho)L\},\quad
 c_{\rm end}=(\tau-\Delta_C)/\mu . \tag{2}
```
In the **right** exterior triangles change the middle correlation to $-1+\Delta_B/R_0$. In the **left** ones use $-1+\tau/L$. This adds $\Delta_B$ to the $B$ symbol and $\tau$ to the $C$ symbol. By (2) both now vanish. The $A,D$ symbols already vanish by the choices of $\rho,v_*$. All parameters are common across the mixed widths at a given direction. Their use in the normalized formulas is valid because the sums with parameters held fixed are affine in $d$.

The following eight strict inequalities suffice whenever $d,\lambda,\mu,L,R_0>0$ and $-1<\rho<0$:
```math
 \begin{aligned}
 &\Delta_B>0,\qquad \Delta_C>0,\qquad
   2(1+\rho)R_0-\Delta_B>0,\qquad -v_*>0,\qquad b'>0,\\
 &1+v_*-b'-c'>0,\qquad 1+v_*-b'+c'>0,\\
 &\mu(1+v_*-b')-\Delta_C+(1+\rho)L>0 .
 \end{aligned} \tag{3}
```
Indeed $(\rho,-1+s,-\rho)$ is feasible for a spin triangle precisely when $0\le s\le2(1+\rho)$ in this range of $\rho$. The two exterior choices are in the interior. For the top triangles the first two correlations have absolute sum at most $b'+\max(|c'|,|c_{\rm end}|)$. This is strictly less than $`1+v_*`$ by (2)–(3). Since $`v_*<0`$, the two triangle inequalities of [PLAQUETTE.md](PLAQUETTE.md), (3), are strict. Thus there is slack for individual top-edge perturbations.

## 3. Polynomial sign certificate

At the central direction first take
```math
 d=d_0=\frac{S+3q-1}{3+S-q},\qquad U=a-1\ge V=b-1\ge0,\qquad U>0.
```
Then $UV(5+U+V)<4$. For a non-axis direction $d_0$ lies strictly between $q/S$ and $\min(x,y)$, as proved in [PLAQUETTE.md](PLAQUETTE.md), §4. At the axis $y=1$ one has $d_0=x$, so $\lambda=L=0$. At that endpoint we check only the expressions in (3), which have no division by $\lambda$ or $L$. The actual experiment will use a nearby $d<d_0$ with both positive. The proof that $-1<\rho<0$ at $d_0$ in that note applies also at this axis endpoint since $0<x<1$ and the numerator of $A_0$ is still positive.

Here are integer polynomial instructions to verify (3). They are included so the calculation is independent of a symbolic-algebra package. Write
```math
 \begin{aligned}
 X&=1+U,\quad Y=1+V,\quad h=XY,\quad J=4+4U+4V+3UV,\quad W=4-UV,\quad Q_0=h-1,\\
 l&=V(X+1)^2,\quad r=U(Y+1)^2,\quad l'=lY^2,\quad r'=rX^2,\quad Z=l'+r'.
 \end{aligned}
```
Thus $d_0=W/J,\ \lambda=l/J,\ \mu=r/J,\ L=l'/(JQ_0h),\ R_0=r'/(JQ_0h)$. Compute
```math
 \begin{aligned}
 A'&=J(3h-X-Y)+W((X+Y)^2-(2X+2Y+1)h),\\
 v'&=-Wh^2-(l+r)h+A',\\
 P'&=lUXhZ-X(l'-r')A',\qquad
 P''=rVYhZ+Y(l'-r')A',\\
 b''&=(r-l)Q_0h-rXUh+lXV,\qquad
 c''=(l-r)Q_0h-lYVh+rYU,\\
 D_B&=P'Q_0-b''hZ,\qquad D_C=P''Q_0-c''hZ,\\
 K_R&=(hZ-A'Q_0)r'h,\qquad K_L=(hZ-A'Q_0)l'h,\\
 M&=(Jh^2+v')h^2ZW-JYP'.
 \end{aligned}
```
The positive factors used below include $`D_*=JQ_0h^3Z`$ and $`E_*=Jh^4ZW`$. In order, the left sides of (3) multiplied by the factors in the second column give exactly the indicated polynomials.

| Numerator | Factor | Degrees in $U,V$ | Positive monomials in regions I, II |
|---|---|---|---|
| $D_B$ | $D_*$ | $9,8$ | 126, 225 |
| $D_C$ | $D_*$ | $8,9$ | 139, 260 |
| $2K_R-D_B$ | $D_*$ | $9,8$ | 144, 225 |
| $-v'$ | $Jh^2$ | $3,3$ | 28, 36 |
| $P'$ | $h^3ZXW$ | $8,6$ | 84, 133 |
| $M-JXP''$ | $E_*$ | $9,9$ | 160, 270 |
| $M+JXP''$ | $E_*$ | $9,9$ | 159, 270 |
| $rQ_0M-JhW(D_C-K_L)$ | $JQ_0E_*$ | $11,12$ | 282, 455 |

For example $A'=Jh^2 A_0$, $\rho=-A'Q_0/(hZ)$, $P'=Jh^3 ZP_B$ and $b''=JQ_0h^2 b_0$. These identities give the first numerator immediately.

For each polynomial $P(U,V)=\sum p_{ij}U^iV^j$ of respective degrees $m,n$, expand
```math
 \sum_{i,j}p_{ij}\,a_1^i b_1^{m-i} a_2^j b_2^{n-j}.
```
This clears the denominators in $P(a_1/b_1,a_2/b_2)$. Use the two substitutions below in fresh variables $s,t$.

| Region | $a_1$ | $b_1$ | $a_2$ | $b_2$ |
|---|---|---|---|---|
| I | $4s$ | $5(1+s)$ | $4st$ | $5(1+s)(1+t)$ |
| II | $4+5s$ | $5$ | $100t$ | $(4+5s)(29+5s)(1+t)$ |

The first covers $0<U<4/5,\ 0\le V\le U$ with $s>0,\ t\ge0$, including $t\to\infty$ for $V=U$. The second covers $U\ge4/5,\ 0\le V<4/(U(5+U))$ with $s,t\ge0$. The latter condition follows from $UV(5+U+V)<4$. In both expansions every nonzero coefficient is positive. In region I terms of both $t$ degrees $0,n$ are present, so the endpoints $V=0,U$ are strictly positive after division by the clearing factors. In region II the constant term is positive. The monomial counts and the sign and endpoint tests are reproduced by the elementary sparse integer arithmetic of [triple_check.py](triple_check.py). This proves (3).

## 4. Two signs and absolute recovery

Away from the axes, take the two choices $d=d_0\pm\varepsilon$ on a sufficiently small angular neighborhood as in [PLAQUETTE.md](PLAQUETTE.md), §4. The strict inequalities just proved persist by continuity. Each choice is realized by mixing $k=1$ and a sufficiently large fixed finite width. All six triple symbols vanish. The linear symbol is still
```math
 f=\frac{S+3q-1-(3+S-q)d}{1-q}
```
before the orientation sign, so the two linear symbols have opposite strict signs.

At an axis take a sufficiently large **finite** $k$ so its $d$ is close to $d_0=x$ from below. Then $\lambda,L$ are strictly positive, all feasibility conditions hold, and $f>0$. Reflect the second coordinate, keeping the same finite width. At the axis the ratios are unchanged and the orientation sign reverses. On a small neighborhood both tests remain strictly feasible with opposite signed linear symbols. Use the actual formulas for each orientation there.

The truncation of spin laws and the limiting argument in [PLAQUETTE.md](PLAQUETTE.md), §5, apply with the anchoring distance enlarged to two sites for axial triples. They give $\langle\phi F\rangle_j\to0$ for every continuous angular test supported in this neighborhood. For absolute recovery use one of the two tests, and one fixed constituent width of positive mixture weight. Perturb a single edge correlation up or down by a sufficiently small fixed amount to gain the corresponding absolute coefficient. The strict top margins allow this while keeping the other two correlations of its triangle unchanged. The table in §2 identifies precisely which top edges also affect axial terms.

1. At top index $0$ vary the first edge to recover $|C^P_B|$, and at index $k$ vary the second to recover $|C^P_C|$ at a fixed translated anchor. Neither edge affects a straight triple.
2. Vary the third edge at any top index for $|C^P_D|$. Vary the left junction edge for the difference of types $A,B$ and hence $|C^P_A|$. These edges also affect no straight triples.
3. Vary the first top edge at index $1$ to recover the horizontal triple up to a missing-corner term of type $B$. Vary the second top edge at index $k-1$ to recover the vertical triple up to a term of type $C$. The absolute means of the interfering terms already vanish by step 1.

All gains have a strictly positive factor bounded away from zero after shrinking the angular neighborhood, since the chosen width is fixed. The unperturbed mean vanishes in the iterated limit, and the perturbed positive-part bound is uniform. Thus the same argument as in §5 of that note gives vanishing absolute angular means for the six triple fields. The four simple paths and their mirrors then force the absolute linear mean to vanish too. The resulting finite-cover contradiction proves the theorem.

## 5. Reproduction

Run `python -B plaquette_check.py` and `python -B triple_check.py` from this directory. The second command checks the extra geometric effects on sample finite paths and carries out the full polynomial positivity certificate. See [triple-check.txt](triple-check.txt). The sign proof is by complete polynomial expansion. The additional rational substitutions serve only as cross-checks on the clearing factors.
