# Obstruction for arbitrary scalar fields, including irrational slopes

The [critical curve](CRITICAL.md) gives a unit-increment clock for each scalar coordinate $s=mx+ny$ with $m,n>0$. Here we prove a matching exponential rate for the growth of any such scalar field. We allow arbitrary signs, arbitrary history corrections bounded on bounded level bands, and real coefficients $m,n$ with no rationality assumption. For the equal-coefficient case the [single-diagonal argument](../BOUND.md#5-a-matching-obstruction-for-single-diagonal-additive-clocks) also gives a pointwise lower bound.

## 1. Statement and class of clocks

Write $\mathcal G=m\mathbb Z+n\mathbb Z$. Let $g_t$ be the product of the signs of the incoming and outgoing steps, with east and north positive. Suppose $f:\mathcal G\to\mathbb R$ and corrections $J_t$ satisfy
```math
 J_{t+1}-J_t-g_t f(s_t)\ge1 \tag{1}
```
on every physical path from a finite-support initial colouring. At any bounded interval of levels the corrections are bounded uniformly over all positions in that interval, headings, boards and histories. The bound may depend on the interval. The history can be initialized at the beginning of each path.

Equation (1) is exactly the unit-increment condition for the checkerboard field
```math
 -(-1)^\kappa\sum_{(x,y)\in B}(-1)^{x+y} f(mx+ny)+J
```
in the conventions of [the rectangle note](README.md). The proof only uses the telescoped inequality for paths with distinct read sites. All such paths obtained by alternating step axes can be realized by assigning the required initial colour at each read.

Let $q>1$ satisfy
```math
 (q^m-1)(q^n-1)(q^m+q^n+3)=4 . \tag{2}
```

**Theorem.** There exist constants $B,c>0$ such that for every sufficiently large real $r$ some $s\in\mathcal G$ with $r-B<s\le r$ satisfies
```math
 f(s)\ge c q^r .
```
The same conclusion holds for $f(-s)$. In fact the positive part $f_+=\max(0,f)$ satisfies
```math
 \liminf_{M\to\infty}
 \frac{1}{2M+1}
 \sum_{\substack{x,y\in\mathbb Z,\ |x|\le M\\ r-B<mx+ny\le r}}
 f_+(mx+ny)\ \ge\ c q^r \tag{3}
```
after adjusting $c$. The limit is over positive integers $M$. Each $x$ contributes at most $1+B/n$ terms, so (3) implies the first claim, with a possible further decrease of $c$. For negative levels reflect both axes, which preserves products. The clock constructed in [CRITICAL.md](CRITICAL.md#4-a-positive-gain-in-27-steps) has $f(s)=O(q^{|s|})$, attaining this rate.

Throughout the proof take $m\le n$ by interchanging the coordinates. No local boundedness of $f$ needs to be assumed. Both products $g=1,-1$ can occur in a first read at any given level, by choosing the cell colour. The endpoint levels of a single step differ by at most $n$, so the bound on $J$ in (1) bounds $|f|$ on every bounded interval.

## 2. A nonnegative linear combination using two staircases

We first produce a positive average of finitely many translates of $f$. For each integer $j\ge0$ put
```math
 w_j=jm-n\lfloor jm/n\rfloor\in[0,n).
```
For any $s\in\mathcal G$, take two paths whose starting levels are $s$ and $s+n$, both with an incoming step to the right. Each round is a vertical step followed by a step to the right. The two levels before round $j$ are $s+w_j$ and $s+w_j+n$, in some order. The upper path goes down. The lower goes up if $w_j+m<n$, and down otherwise. This gives the stated pair of levels at the next round. Each path separately has distinct sites, since the two reads of a round occur in one column and the column then increases.

The two reads of a given path in one round have product equal to its vertical sign. Thus the terms $-g f$ of the two paths cancel if the lower goes up. If it goes down their sum is
```math
 f(s+w_j-n)+2f(s+w_j)+f(s+w_j+n).
```
For an integer $L\ge1$ let $G_L(s)$ be the sum of these expressions over $0\le j<L$ with $w_j+m\ge n$, divided by $L$. At fixed $R>0$ the endpoints for $0\le s\le R$ stay in a bounded band, independently of $L$. Adding the two telescoped inequalities gives
```math
 G_L(s)\ge4-O_R(1/L)\quad(0\le s\le R). \tag{4}
```
All the shifts $\eta$ in this linear combination are in $\mathcal G\cap[-n,2n]$. The coefficients are nonnegative and sum to $4\lfloor Lm/n\rfloor/L$, since the downward rounds of the lower path are precisely the wraps of $jm$ modulo $n$. This total is between $2m/n$ and 4 for $L\ge2n/m$.

## 3. The convolution forced by two peaks

Put $\ell=m+n$. Define a locally finite signed sum of point masses on $[0,\infty)$,
```math
 D=\delta_0+\delta_{n-m}+\delta_n
 -\sum_{j\ge0}
 \big(\delta_{m+j\ell}+\delta_{2n-m+j\ell}+
       \delta_{\ell+j\ell}+\delta_{2n+j\ell}\big).
```
Coincident terms are counted with multiplicity. For $u$ vanishing on negative inputs, define
```math
 (D*u)(r)=\sum_{d\le r}D_d\,u(r-d),\quad D_d=D(\{d\}).
```
All these sums are finite. For every shift $\eta\in\mathcal G\cap[-n,2n]$ let $f_\eta(r)=f(r+\eta)$ when $r\ge0$, and zero when $r<0$. For large $r\in\mathcal G$,
```math
 (D*f_\eta)(r)\ \ge\ 4r/\ell-O(1) , \tag{5}
```
uniformly in $\eta$.

Indeed use the path in [§6 of the critical-curve proof](CRITICAL.md#6-a-two-peak-obstruction) translated so the first peak has level $r+\eta$. The first peak, second peak and valley have negative products and occur at offsets $0,n-m,n$ below that level. The two positive-product arms have the four lists of offsets in the negative part of $D$. Take $h=\lfloor r/\ell\rfloor$ pairs of reads on each arm, with indices $0\le j<h$. All $4h+3$ read sites are distinct. The endpoint levels stay within a fixed bounded interval because $0\le r-h\ell<\ell$. Replacing this selection of arm terms by the exact cutoff $d\le r$ changes at most a bounded number of terms, all at bounded levels. The correction and these changed terms are uniformly bounded. Applying (1) proves (5).

For the rest of the proof fix a large upper cutoff $R$ and choose $L\ge2n/m$ so large, using (4), that $G_L(s)\ge1$ for $0\le s\le R$ in $\mathcal G$. Write $G(s)=G_L(s)$ for $s\ge0$ and zero below. Combining (5) with the nonnegative coefficients of §2 gives, for a fixed $R_0$ independent of $R,L$,
```math
 G\ge0\ \text{on }[0,R]\cap\mathcal G,\qquad
 (D*G)(r)\ge1\quad(r\in\mathcal G,\ R_0\le r\le R). \tag{6}
```

## 4. A positive tilted kernel

Define $C(t)=\sum_{d\le t}D_d q^{-d}$, zero for $t<0$. The infinite tilted sum is zero. To check this put $a=q^m,b=q^n$. Multiplying the sum by $b$ gives
```math
 b\sum_{d\ge0}D_d q^{-d}
 =1+a+b-\frac{a(a+1)+b(b+1)}{ab-1}
 =\frac{(a-1)(b-1)(a+b+3)-4}{ab-1}.
```
It follows that positive constants $c_0,C_0$ satisfy
```math
 c_0\le q^t C(t)\le C_0\qquad(t\ge0). \tag{7}
```
Indeed before $t=n$ the initial mass is at least 1 and at most one negative term, of size $q^{-m}$, has occurred. For $t\ge n$ all positive terms have occurred. The partial sum is the absolute mass of the omitted negative tails. The next term of the progression starting at $m$ is at most $\ell$ farther on, and the four geometric tails give an upper bound. One may take
```math
 c_0=\min(1-q^{-m},q^{-\ell}),\qquad C_0=\max(3q^n,4/(1-q^{-\ell})).
```

## 5. Summing on a strip of lattice positions

This step makes no regularity or equidistribution assumption on $f$. To cover irrational slopes we keep the original lattice indices. For any function $F$ of bounded support in $\mathcal G$ bounded on that support, write
```math
 \langle F(s)\rangle_M=
 \frac1{2M+1}\sum_{\substack{x,y\in\mathbb Z\\|x|\le M}}F(mx+ny).
```
For every fixed $d\in\mathcal G$,
$\langle F(s-d)\rangle_M=\langle F(s)\rangle_M+O(1/M)$.
In fact choose any representation $d=mi+nj$. A shift of the column range by $i$ changes only $O(|i|)$ columns and each column has boundedly many summands. Repeated levels when $m/n$ is rational cause no problem.

For $0\le t\le R$ put
```math
 U_M(t)=\left\langle
 \mathbf 1_{0\le s\le t} q^{-s}G(s) C(t-s)\right\rangle_M.
```
Expanding $C$ as a finite sum at these arguments and translating the column ranges separately gives, whenever $0\le u\le t\le R$,
```math
 U_M(t)-U_M(u)
 =
 \left\langle \mathbf 1_{u<s\le t}\,q^{-s}(D*G)(s)\right\rangle_M
 +o(1). \tag{8}
```
Here $M\to\infty$ with $R,L$ and all cutoffs fixed. In particular, the error need not be uniform as $R$ grows.

For $R\ge R_0+n$, equation (8) with $u=R_0,t=R$ and (6) give
```math
 U_M(R)\ge q^{-(R_0+n)}-o(1).
```
Each column has a lattice level in $(R_0,R_0+n]$ and $U_M(R_0)\ge0$. Also $U_M(u)\le U_M(R)+o(1)$ whenever $R_0\le u\le R$.

Choose $B_0>0$ with $(C_0/c_0)q^{-B_0}\le1/2$ and take $R$ large enough that $u=R-B_0\ge R_0$. By (7) the terms with $s\le u$ in $U_M(R)$ contribute at most $U_M(u)/2$. Using (7) again on the remaining terms yields
```math
 \liminf_{M\to\infty}
 \left\langle\mathbf 1_{R-B_0<s\le R}G(s)\right\rangle_M
 \ge \frac{q^{R-(R_0+n)}}{2 C_0}.
```
Expand the definition of $G$, replace $f$ by $f_+$, and translate each of the finitely many shifts by the column estimate. All shifted levels lie in $(R-B_0-n,R+2n]$ and the sum of coefficients is at most 4. Setting $r=R+2n$ proves (3) with $B=B_0+3n$ and, for example, $c=q^{-(R_0+3n)}/(8C_0)$.

For coprime positive integer $m,n$ there is a shorter version. Replace every bracket by an ordinary sum over the integer level variable. Translation is then exact and the error terms in (8) vanish. Equivalently $q^j C(j)$ is the coefficient of $z^j$ in
```math
 \frac{1}{1-qz}
 \left(1+z^{n-m}+z^n-\frac{z^m+z^{2n-m}+z^{m+n}+z^{2n}}{1-z^{m+n}}\right).
```

## 6. Consequence for clock ranges in integer directions

Let $m,n$ be coprime positive integers and consider the centered lattice rectangles $[-X,X]\times[-Y,Y]$ with $X,Y$ positive integers tending to infinity. The maximum level is $R=mX+nY$. Use the theorem at $r=R-(m-1)n$. Every integer $s$ in the resulting fixed-width interval $r-B<s\le r$ occurs inside the rectangle for all sufficiently large $X,Y$. Indeed $R-s=mi+nj$ with $0\le j<m$ chosen by the residue modulo $m$ and $i\ge0$ bounded independently of $X,Y$.

Keep the ant at the origin and toggle just one cell at the selected level in the initial board. The absolute difference of the field parts of the two clocks is at least $c q^r$. Their corrections at level zero differ by at most a constant. Thus the range of this fixed clock over initial boards supported inside the rectangle is $\Omega(q^{mX+nY})$. Conversely the clock of [CRITICAL.md](CRITICAL.md) has range $O(q^{mX+nY})$ by summing the geometric weights and bounding its head term. This gives the matching rate for the class in (1). The statement concerns the range of a fixed clock, and does not assert that actual paths attain that range.


## Reproduction

The hand proof does not rely on enumeration. The optional [profile_check.py](profile_check.py) tests the exact kernel identity, the two paths and sample translations at irrational slope. The recorded output is [profile-check.txt](profile-check.txt).

~~~text
python -B profile_check.py
~~~
