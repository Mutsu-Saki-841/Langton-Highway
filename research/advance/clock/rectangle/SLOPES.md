# A stronger choice of aspect ratio

Use the notation and horizontal pairs in the [rectangle proof](README.md). This argument improves the varying-aspect part of (8). It keeps the same polynomial degree in the fixed-height limit.

**Proposition.** Fix $a>1$ and let $b>1$ satisfy
```math
  (a-1)(b-1)(b+1-1/a)=4 . \tag{9}
```
Then
```math
  S(N,H)=O_a\big(a^{(N-1)/2} b^{\lfloor H/2\rfloor}\big).
```
Equation (9) gives a smaller $b$ than the sufficient condition $(a-1)b(b-1)=4a$ in the main note. At $a=b$ it is equivalent to $a^3-2a^2-1=0$ for $a>1$. For equal dimensions the [separate diagonal argument](../../compact-eight/CLOCK-SHARP.md) goes further. Neither (9) nor (8) is claimed to be an optimal tradeoff.

## Crossing the band

For an upward traversal of the band of rows $y,y+1$ from below, let $x$ be the entering column, $x'$ the column of exit upwards and $h,h'$ the first and last horizontal signs. The return lemma gives $h(x'-x)\ge0$. If $h=h'$ then in fact
```math
 h(x'-x)\ge2.
```
The displacement is even because a traversal uses an even number of horizontal pairs. To have displacement zero, the path with first sign $+$ must end its horizontal steps at $X=0$ with a negative sign, since all positions are nonnegative. Reflection gives the other case.

For one orientation take $U(x)=a^{x-c}$, where $c=(N-1)/2$. For a horizontal pair with smaller column $p$, let $t=u h U(p)$ if it is a through pair and zero otherwise. Write $t,t'$ for the first and last pair in that traversal. Then
```math
 a t+(a-1)t'\le U(x'). \tag{10}
```
To check this, a positive $t'$ is always $U(x')/a$, so $t<0$ is immediate. For $h=h'=+1$ use $a t=aU(x)\le U(x')/a$ and $t'=U(x')/a$. For $h=+1,h'=-1$ use $a t=aU(x)\le aU(x')$ and $t'=-U(x')$. These are all the cases. Traversing the band downwards gives the identical statement by reversing time.

## Combining adjacent rows

Use the symmetric weights and the notation $J_i,J_i^{(y)},L_y,F,W$ of (6). Put
```math
 T_y=\sum_{\text{through in }y} u h F(p).
```
This is the sum of the two one-sided $t$ totals in the original and horizontally reflected coordinates. One has
```math
 a T_y+(a-1)T_{y+1}\le J_{y+1}+2aW. \tag{11}
```
Indeed match the lower-side through pairs exactly as in the main note. The matched ones have nonpositive sum. Whenever an unmatched one is assigned an upper crossing, apply (10) to this traversal in both horizontal orientations. Each through pair in row $y+1$ adjacent to an upper crossing unused by (10) can still be paid for by that crossing alone, since $(a-1)t'\le U(x')$ when oriented to leave upwards. There is only one incidence of that edge in row $y+1$. The at most two time-boundary exceptions among the lower pairs cost at most $2aW$. All sums are zero for rows beyond the rectangle.

Apply (6) at rows $y,y+1$ with multipliers $a,a-1$. For each row the missing edge incidences cost at most $2W$. Using (11) and $|L_y|\le\sum |f|$ gives
```math
 \begin{aligned}
 J_{y-1}&\le\frac1a J_y+\frac{(a+1)^2}{a(a-1)}J_{y+1}+E_a,\\
 E_a&=\frac{2a-1}{a}\left(2W+\frac{a+1}{a-1}\sum_x|f(x)|\right)
             +\frac{8a}{a-1}W .
 \end{aligned} \tag{12}
```
The characteristic equation is $b^2=b/a+(a+1)^2/(a(a-1))$, exactly (9). The first-difference argument of (8), now with the two positive coefficients in (12), gives
```math
 S(N,H)\le2+2E_a\frac{b(b^{\lfloor H/2\rfloor}-1)}{(b-1)^2}.
```
In particular $E_a=O_a(a^{(N-1)/2})$, which proves the claim at equality.
