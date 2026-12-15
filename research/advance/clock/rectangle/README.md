# A two-row return and a rectangle bound for Langton's ant

Use the ordinary two-colour ant. White means turn right, black means turn left. Then flip the cell just read and step one unit in the new direction. Let $S(N,H)$ be the maximum number of updates, **including the exit move**, starting at any site and heading inside $[0,N-1]\times[0,H-1]$ with arbitrary colours. Every bound below also holds for the length of **any** segment of consecutive reads inside this rectangle.

Hao Ke, [*An Ant on the Clock*, version 0.4.1](https://www.kehao.me/papers/langtons-ant-clock/paper-v0.4.1.pdf#page=2), Theorem 1.1 and §§4–5, proves
```math
 S(N,H)\le \tfrac92(NH+16)(4N+1)^{\lfloor H/2\rfloor}+3 .
```
The proof here uses the same checkerboard relation. The new estimate comes from pairing through terms by returns through two adjacent rows. Its degree improves the **general** bound above for every fixed $H\ge4$.

The comparison with the specialized literature starts at $H=5$. Kossi Roland Etse, [*How Long Can The Escaping Ant Be Confined?*](https://doi.org/10.4230/LIPIcs.MFCS.2026.49), MFCS 2026, Theorems 7 and 8, gives linear bounds for two and three rows. His [§4.3.1, Lemma 6 and Figure 9](https://drops.dagstuhl.de/storage/00lipics/lipics-vol386-mfcs2026/html/LIPIcs.MFCS.2026.49/LIPIcs.MFCS.2026.49.html) already analyze repeated crossings of a two-row strip by columns. Section 2 below gives the exact sequence of horizontal signs for returns through the entrance side, in the form needed for the summation. Etse's Theorem 12 gives degrees $H-1$ for even $H$ and $H-2$ for odd $H$. Hao Ke, [*Exact Escape Times of Langton's Ant in Four Rows*, version 0.1.1](https://www.kehao.me/papers/langtons-ant-four-row-escape/), Theorem 1, gives all four-row maxima, with $S(N,4)=34N-150$ for $N\ge13$. For $H\le4$ those specialized estimates are stronger than (1).

The full two-parameter [critical curve](CRITICAL.md) uses a finite certificate. See also the [arbitrary-profile obstruction](PROFILES.md). The [general field theorem](FIELD.md) proves the optimal rate for every fixed rectangle aspect ratio among clocks with an arbitrary fixed additive cell field and a correction bounded at each site. The [extension to even spin interactions](EVEN.md) uses paths with distinct read sites. Two further extensions allow [odd products on consecutive axial intervals](LINES.md) or [arbitrary local functions of the four corners of each unit square](PLAQUETTE.md). They can be combined, first for [all connected triples](TRIPLES.md) and then for the [full mixed class](MIXED.md). The two-row proof below is independent of the certificate.

The [row transport argument](ROWS.md) allows arbitrary bounded-length windows on one chosen axis, including products with gaps. [ROW-CROSS.md](ROW-CROSS.md) adds consecutive odd products on the perpendicular axis. A [rigidity result](RIGID.md) covers arbitrary windows on both axes for a common geometric profile at the square critical base and in a specified interval below it.

### Choosing a lower-bound argument

Every row below permits additional even interactions and a correction bounded at each fixed ant site. The first three conclusions concern one fixed clock and allow different odd coefficients at every position. The range statements for those conclusions assume uniformly bounded diameters for the additional even interactions.

| Allowed odd terms beyond singletons | Result | Reading path after FIELD and EVEN |
|---|---|---|
| Only even interactions are added | Sharp rectangular rate for the singleton coefficients themselves | [EVEN](EVEN.md) |
| Any triples on a unit square and any consecutive odd products on rows and columns up to fixed length | Sharp rectangular rate for the joint absolute mass | [LINES](LINES.md), [PLAQUETTE](PLAQUETTE.md), [TRIPLES](TRIPLES.md), [MIXED](MIXED.md) |
| Arbitrary bounded-span windows on one axis and consecutive odd products of bounded length on the other | Sharp rectangular rate for the joint absolute mass | [LINES](LINES.md), [ROWS](ROWS.md), [ROW-CROSS](ROW-CROSS.md) |
| Arbitrary bounded-span windows on both axes, common geometric weights in up to four diagonal directions | Vanishing of nonlinear odd coefficients at the square critical base | [RIGID](RIGID.md) |

The last two rows do not add missing-corner triples. These are obstructions for specified clock classes, with no lower bound on the escape time itself. The general mathematical arguments and the finite computations they use are distinguished in the individual notes. All checkers use only the Python standard library. The following runs each checker from this directory and compares its output with the recorded text.

~~~python
from pathlib import Path
import subprocess
import sys

for script in sorted(Path(".").glob("*.py")):
    output = subprocess.check_output([sys.executable, "-B", str(script)], text=True)
    reference = Path(script.stem.replace("_", "-") + ".txt").read_text(encoding="utf-8")
    if output.strip() != reference.strip():
        raise ValueError(script)
    print(script, "PASS")
~~~

## Main bounds

Assume $N,H\ge2$. Put
```math
 k=\lfloor H/2\rfloor,\quad D=2(N-2),\quad A=\lfloor N^2/2\rfloor+2D+2,\qquad
 P_{-1}=P_0=0,\quad P_j=1+P_{j-1}+D P_{j-2}\quad(j\ge1).
```
Then
```math
 S(N,H)\le 2+2A\sum_{i=0}^{H-2}P_{\min(i+1,H-1-i)}. \tag{1}
```
In particular
```math
 \boxed{\displaystyle S(N,H)=O_H\!\left(N^{\,1+\lfloor(H+2)/4\rfloor}\right).}
```
The degrees for heights $4,5,6,7,8,9,10,11$ are $2,2,3,3,3,3,4,4$. Indeed
```math
 P_j=\sum_{d=0}^{\lfloor(j-1)/2\rfloor}\binom{j-d}{d+1}D^d\qquad(j\ge1),
```
by the recurrence, and the highest index used is $k$. Bounds with $N,H$ exchanged hold by a quarter-turn. If either dimension is one, the exit takes at most two updates, and just one on a single site.

There is also a continuous family of estimates for varying aspect ratios. For every fixed $a>1$ take the positive root $b$ of
```math
 (a-1)b(b-1)=4a.
```
Then $S(N,H)=O_a(a^{(N-1)/2}b^{\lfloor H/2\rfloor})$. An explicit bound at this equality is given in (8). The [strengthened adjacent-row calculation](SLOPES.md) further decreases the required $b$ to the root of $(a-1)(b-1)(b+1-1/a)=4$. The two estimates are consequences of the same return argument.

## 1. Signs and horizontal pairs

At a read, write each of the incoming and outgoing steps as $+1$ for east or north, $-1$ for west or south. Call the product of these two signs $g$. If $h$ denotes the incoming heading, $\sigma$ is $+1$ for white and $-1$ for black, then
```math
 g=(-1)^{\kappa+x+y}\sigma,\qquad \kappa=x+y+|h_x|\pmod 2 .
```
The parity $\kappa$ is constant since both location parity and arrival axis alternate. In particular **products at successive visits to a site alternate**, and the sum of $g$ over all reads of any one site in a time interval has magnitude at most one. This is the only dynamical constraint used. It persists when reflecting a coordinate, or when reversing the path and negating the corresponding signs to reverse the steps.

A horizontal pair is a horizontal edge together with the two reads at its endpoints, the first entered vertically, the second left vertically. Write $`u,v\in\{+1,-1\}`$ for the entering and leaving vertical signs and $h$ for the signed horizontal step. Its two products are $uh,hv$. Call it a through pair if $u=v$.

## 2. The two-row return

Consider a path entering row $y$ from below and remaining in rows $y,y+1$ until its first vertical exit from this band. Only whole horizontal pairs are considered. Write $d$ for its first horizontal sign and $x_0$ for its entry column.

**Return lemma.** All horizontal positions in this part lie on the side $d(x-x_0)\ge0$. If the path exits below, the final horizontal sign is again $d$, and its final horizontal midpoint lies weakly in direction $d$ from the first one. More precisely the full horizontal sign word for a lower exit has one of the forms
```math
 d^\ell,\qquad d^\ell(-d)^\ell d^\ell \qquad(\ell\ \text{positive and odd}). \tag{2}
```

To prove this, translate to $x_0=y=0$ and reflect $x$ if needed so $d=+1$. Index the horizontal pairs by $i=0,\ldots,m$. Let $X_i$ and $X_{i+1}=X_i+h_i$ be the columns before and after pair $i$. The two sites of that pair are
```math
 A_i=(X_i,i\bmod2),\qquad B_i=(X_{i+1},i\bmod2).
```
Every $A$ has even parity, every $B$ odd. The entering signs satisfy $u_0=+1$ and $u_i=(-1)^{i+1}$ for $1\le i\le m$. Products are $u_i h_i$ at $A_i$ and $h_i u_{i+1}$ at $B_i$, with $u_{m+1}$ the exit sign.

If all $h_i=+1$ the assertion follows. Otherwise let $j\ge1$ be the index of the first negative sign. The remainder is forced as far as the pairs exist.

* At $i=j+r$ for $1\le r<j$, induction gives $A_i=A_{j-r}$. This is a second visit with unchanged entering sign. Hence $h_i=-1$.
* At $i=2j$ the position returns to $A_0$. The entering sign is opposite to the initial one, forcing $h_{2j}=+1$. For $1\le r<j$ the site $A_{2j+r}=A_r$ is visited a third time with the original entering sign. Thus $h_{2j+r}=+1$.
* If pair $3j-1$ exists then $B_{3j-1}=B_{j-1}$ is visited a second time with the original horizontal sign. The next vertical sign must be $-u_j$, incompatible with another pair in the band since that would require $u_{3j}=u_j$.

In particular $m\le3j-1$ and every $X_i\ge0$, including $X_{m+1}$. For a lower exit $m$ is even and $u_{m+1}=-1$. If $j\le m<2j-1$, then $B_m=B_{2j-m-2}$ is a second visit. The earlier horizontal sign was positive and the earlier leaving sign positive. The new horizontal sign is negative, forcing a positive leaving sign. If $2j\le m\le3j-2$, then $B_m=B_{m-2j}$ is a third visit, with the second visit at $B_{4j-m-2}$. The initial product there was positive and the final horizontal sign positive, again forcing a positive leaving sign. These contradictions leave $m=3j-1$ and $j$ odd, proving (2). The midpoint assertion follows since the final step goes right and starts at a nonnegative column.

## 3. Pairing the through terms

For a time interval of $T$ reads inside the rectangle, take all horizontal pairs with **both adjacent vertical edges internal to the interval**. In zero-based read indices their first reads have vertical arrivals and $1\le t\le T-3$. They are consecutive pairs of reads, sharing the intervening vertical edges. At most two reads at each end are omitted. With $m\ge1$ pairs there are $m+1$ vertical edges, counting the initial and final ones once each.

Fix a row $y$. Assign a through pair going up at this row to the portion of the path entering rows $y,y+1$ from below and ending on first leaving those rows. A through pair going down at $y$ is assigned in reverse time. If the path goes up through row $y$ and then down through row $y$ without reaching $y+2$, these two through pairs are matched. By the return lemma they have the same horizontal sign $h$, and their horizontal midpoints $z_1,z_2$ satisfy $h(z_2-z_1)\ge0$. Hence for any increasing function $f$,
```math
 \sum_{\text{two matched pairs}} u h f(z)=h(f(z_1)-f(z_2))\le0. \tag{3}
```

Each unmatched through pair either has a corresponding crossing between rows $y+1$ and $y+2$ or reaches one end of the interval. The crossing is the one first encountered in the indicated direction of time. Different unmatched through pairs assigned crossings get distinct ones, since they lie at opposite ends of a single traversal of the band between its two boundaries. Equivalently, split the pairs into maximal consecutive runs whose rows are in the band. Each run entered and left on the lower side gives a matched pair or no through pair. Each run between the two sides contributes one through pair and one upper crossing. A run between upper crossings contributes none. A run truncated at the time boundary contributes at most one exceptional through pair per truncated end. Thus, writing $D_i$ for the number of vertical edges between $i$ and $i+1$, there are at most $D_{y+1}+2$ unmatched through pairs in row $y$. Counts outside the rectangle are zero.

## 4. The first moment of the signed reads

Put $c=(N-1)/2$ and
```math
 M_y=\sum_{\text{paired reads in row }y}2(x-c)g .
```
Since the pairs form a single interval, the alternating-site property gives
```math
 |M_y|\le\sum_{x=0}^{N-1}|2x-(N-1)|=\lfloor N^2/2\rfloor.
```
For $i=y-1,y$ let $D_i^{(y)}$ count the vertical edges at level $i$ incident at a paired read in row $y$. All the interior edges have such an incidence. The initial and final vertical edges can be missing on one side, so $0\le D_i-D_i^{(y)}\le2$. The exact row identity is
```math
 M_y=D_y^{(y)}-D_{y-1}^{(y)}
     +4\sum_{\substack{\text{through pairs}\\\text{in row }y}} u h (z-c). \tag{4}
```
For a horizontal pair from $x$ to $x+h$ its contribution is $2h((x-c)u+(x+h-c)v)$. If $u=-v$ this is $-2$ for a reflection from below and $+2$ for a reflection from above, as counted by the difference of the corresponding edge incidences. A through pair has one incident edge on each side, and contributes $4uh(z-c)$ with $z=x+h/2$.

Matched terms have nonpositive sum by (3). Each unmatched term has magnitude at most $4(N-2)/2=D$. Thus
```math
 D_{y-1}\le D_y+D D_{y+1}+\lfloor N^2/2\rfloor+2D+2. \tag{5}
```
Iterating from the top and, by reflection, from the bottom gives $D_i\le A P_{\min(i+1,H-1-i)}$. Since $T\le2(m+1)+2=2\sum_i D_i+2$, this proves (1). When no pair is available $T\le4$, which is already covered.

## 5. Anisotropic weights

For $a>1$, keep $c=(N-1)/2$ and set
```math
 w(x)=a^{x-c}+a^{c-x},\qquad f(x)=a^{x-c}-a^{c-x},\qquad
 W=w(0)=w(N-1).
```
Write $J_i$ and $J_i^{(y)}$ for $D_i$ and $D_i^{(y)}$ weighted by $w$ at the crossing column. Put $L_y=\sum f(x)g$ over the paired reads of row $y$. The analogue of (4) is
```math
 (a+1)L_y=(a-1)(J_y^{(y)}-J_{y-1}^{(y)})+
 4a\sum_{\text{through in }y} uh\,F(p),\qquad
 F(p)=a^{p-c}-a^{c-p-1}, \tag{6}
```
where $p=\min(x,x+h)$ is the smaller column of a horizontal pair. For the term $a^{x-c}$ alone use
```math
 (a+1)(a^{p+1-c}-a^{p-c})=(a-1)(a^{p+1-c}+a^{p-c}),\qquad
 (a+1)^2-(a-1)^2=4a.
```
These handle the reflected and through cases, respectively. Adding the same identity in the horizontally reflected coordinates gives (6), as reflection changes $g$ to $-g$.

The function $F$ increases with $p$, so (3) again applies. Put
```math
 \theta=\frac{a^{N-2}-1}{a^{N-2}+a},\qquad
 K=\frac{4a\theta}{a-1},\qquad
 A_a=\frac{a+1}{a-1}\sum_{x=0}^{N-1}|f(x)|+(2+2K)W.
```
For any unmatched through pair with an assigned upper crossing in column $x'$, one has $u h F(p)\le\theta w(x')$. Indeed reverse time if needed to enter the band from below and reflect horizontally if needed to have $h=+1$. Both transformations preserve the asserted inequality. The return lemma gives $x'\ge p$. If $F(p)>0$ then $p\ge c$, using the integer spacing. Thus $w(x')\ge w(p)$ and
```math
 \frac{F(p)}{w(p)}
  =\frac{a^{2p-2c+1}-1}{a^{2p-2c+1}+a}\le\theta
```
because $p\le N-2$. In the same way an unmatched pair at a time boundary contributes at most $\theta W$. The missing vertical edge incidences weigh at most $2W$, and $|L_y|\le\sum_x|f(x)|$. Hence
```math
 J_{y-1}\le J_y+K J_{y+1}+A_a. \tag{7}
```
Let $P_j(K)$ mean the polynomials from (1) evaluated at $K$ in place of $D$. Since $w(x)\ge2$, iteration in both directions gives
```math
 S(N,H)\le2+A_a\sum_{i=0}^{H-2}P_{\min(i+1,H-1-i)}(K)
 \le 2+2 A_a\frac{b(b^k-1)}{(b-1)^2}. \tag{8}
```
Here $b>1$ may be **any** value with $b(b-1)\ge K$, including the positive root of $(a-1)b(b-1)=4a$. To see the second inequality, the first differences $P_j(K)-P_{j-1}(K)$ for $j\ge1$ are bounded above by $b^{j-1}$ by their two-term recurrence. Sum twice and use that each index from 1 through $k$ occurs at most twice. For fixed $a>1$, the geometric series for $\sum |f|$ gives $A_a=O_a(a^c)$, proving the stated varying-aspect bound. In the limit $a\downarrow1$, $K\to D$ and $A_a\to2A$, recovering (1) from (8).

## Reproduction

The proof is independent of a computer search. The accompanying Python script checks the return classification for a finite range of lengths, the row identities and inequalities on short trajectories, and the coefficients of the stated polynomials. Its integer option prints (1) for a given rectangle. No input data files are required. Run `python -B check.py` for the checks recorded in [check.txt](check.txt), or `python -B check.py 100 5` to evaluate the bound for width 100 and height 5.

