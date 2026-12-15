# Visits to a square via reversals of the diagonal projection

We use the ordinary two-colour Langton rule on the square lattice. No legality restriction on the turn word is imposed. No search is needed for the proof.

**Theorem.** Let $S(n,n)$ be the maximum number of updates up to and including the exit from an $n$ by $n$ square, over all initial colourings, starting sites in the square and initial headings. Let $\beta$ be the positive root greater than two of
```math
 \beta^3=2\beta^2+1,\qquad \beta=2.20556943\ldots .
```
Then $S(n,n)=O(\beta^n)$. An explicit bound for every $n\ge1$ is given in (8). An accompanying estimate for a finite orbit segment uses only its two endpoint states. The continuation [CLOCK-SHARP.md](CLOCK-SHARP.md) replaces this base by $(3+\sqrt{17})/4$ using eleven short forbidden patterns.

**Relation to earlier work.** Hao Ke, [*An Ant on the Clock*, version 0.4.1](https://www.kehao.me/papers/langtons-ant-clock/), Theorems 1.1 and 2.1, gives an integer clock based on the two sides of a diagonal and a square bound with leading term $(13/6)3^n$. We use the same axis and checkerboard relation. The step polynomial below is related to Ke's [clock calculations](https://www.kehao.me/papers/langtons-ant-clock/paper-v0.4.1.pdf#page=2). The extra ingredient is a constraint between successive reversals forced by a four-step return to the same site. Using it before evaluating the polynomial improves the exponential base. We make no optimality claim.

## 1. A short return near a local extremum

At time $t$ the ant reads at $P_t$ with incoming unit heading $h_t$ and leaves in direction $h_{t+1}$. We study a finite interval of $T$ updates, indexed $0,\ldots,T-1$. Put
```math
 s(x,y)=x+y-c,\qquad s_t=s(P_t)
```
for an integer $c$. Everything below also applies to $-s$. At a read write $a_t$ and $b_t$ for the incoming and outgoing changes in level, both in $\{1,-1\}$. The given heading defines $a_0$ even at the first read. At $T$ the incoming sign $a_T=b_{T-1}$ is known. A peak has $(a_t,b_t)=(1,-1)$, a valley has $(-1,1)$.

**Short-return lemma.** Each peak at $2\le t\le T-3$ has an adjacent valley one or two steps away on one of the two sides, with no intervening extremum. A valley cannot have two such neighbouring peaks both two steps away.

Indeed a change of slope one step on either side of the peak already gives the first assertion. Otherwise the four steps from time $t-2$ to $t+2$ have signs $++--$. The axes of the steps alternate, so the path goes round a unit square and $P_{t-2}=P_{t+2}$. It does not visit this site in between. The two reads at that site have opposite colours.

To interpret the last statement, let $\sigma_t=1$ for a white read and $-1$ for a black one. The rule gives
```math
 a_tb_t=(-1)^{\kappa+x_t+y_t}\sigma_t,\qquad
 \kappa=x_t+y_t+|h_{t,x}|\pmod 2. \tag{1}
```
The value of $\kappa$ is constant as each step changes both parities. For a vertical arrival a white turn preserves the level sign, and for a horizontal arrival it reverses the sign. A black turn interchanges the two cases. Thus of the two visits at $t-2$ and $t+2$, exactly one changes slope. If it is the former it is a valley since its outgoing sign is positive. If it is the latter it is a valley since its incoming sign is negative. This proves the first assertion. Applying the same argument to $-s$ rules out a valley with two adjacent peaks at distance two.

## 2. Level counts and two polynomial identities

Use an indeterminate $q$ and finite Laurent polynomials. Define
```math
 A=\sum_{t<T}q^{s_t},\quad
 P=\sum_{\text{peaks }t<T}q^{s_t},\quad
 V=\sum_{\text{valleys }t<T}q^{s_t},\quad
 L=\sum_{t<T}a_tb_t q^{s_t}.
```
Let $Z$ count the peaks at indices in $\{0,1,T-2,T-1\}\cap[0,T)$ with the same weights, each index used once. Put $K=q^2+q$ and
```math
 G=K V+Z-P. \tag{2}
```
The polynomial $G$ is a sum of monomials and differences $q^{j+1}-q^j$. To see this, assign each peak outside $Z$ to one valley from the short-return lemma. Each valley at level $r$ has two available terms $q^{r+1}$ and $q^{r+2}$. It can receive at most one assigned peak from either side. A peak at distance two needs the second term, and at most one assigned peak needs it. Use the remaining terms for peaks at distance one. Any unused term contributes a monomial. When the second term covers a peak only one level higher, the surplus is the indicated difference. In particular a linear functional taking nonnegative nondecreasing values on $q^j$ is nonnegative on $G$ and on $(q+1)G$.

The first identity is
```math
 L=A-2(P+V)
   =\sum_z(-1)^{\kappa+x+y}
       \big(\mathbf1_{B_T}(z)-\mathbf1_{B_0}(z)\big)q^{s(z)}. \tag{3}
```
Here $z=(x,y)$. The first equality counts the changes of slope. The second follows by summing (1) site by site. Only the finite symmetric difference contributes.

For the second identity put
```math
 J(r,a)=\big(q-1-(q+1)a\big)q^r,\qquad
 E'=J(s_0,a_0)-J(s_T,a_T).
```
The four choices of $a,b\in\{-1,1\}$ give
```math
 J(r,a)-J(r+b,b)
 =\big((q+1)ab+(q-3)+4(q+1)\mathbf1_{\{a=-1,\ b=1\}}\big)q^r.
```
For example $J(r,1)=-2q^r$ and $J(r,-1)=2q^{r+1}$. The four coefficients on the right in order $++,+-,-+,--$ are $2(q-1),-4,4q,2(q-1)$. Consequently
```math
 E'=(q+1)L+(q-3)A+4(q+1)V. \tag{4}
```

Eliminating $P$ and $V$ between (2)–(4) gives the exact identity
```math
 \boxed{\quad
 (q^3-2q^2-1)A
 =-(q^3+2q^2-1)L+(K+1)E'+4(q+1)(Z-G).
 \quad} \tag{5}
```
For verification one can first substitute $L=A-2(P+V)$ in (4) to obtain $2(q+1)(P-V)=2(q-1)A-E'$. Substitute $P-V=(K-1)V+Z-G$ and use (4) again.

## 3. Using the critical base without a loss

Define a sequence on all integers by
```math
 u_r=0\quad(r\le2),\qquad
 u_{r+3}=2u_{r+2}+u_r+
 \begin{cases}
 1,&r=0,\\
 2,&r>0
 \end{cases}
 \quad(r\ge0).
```
It is nonnegative and nondecreasing. It starts with $u_3=1,u_4=4,u_5=10,u_6=23$. For $r\ge1$, adding 1 to the sequence gives a homogeneous recursion with characteristic polynomial $q^3-2q^2-1$. In particular $u_r+1\le\beta^{r-1}$ for $r\ge1$, by induction from $1,1,2$.

Let $\mathcal U$ be the linear functional $q^r\mapsto u_r$. For each integer $r$,
```math
 \mathcal U\big((q^3-2q^2-1)q^r\big)=
 \begin{cases}2&r>0,\\1&r=0,\\0&r<0.\end{cases}
```
Thus applying $\mathcal U$ to (5) for $s$ and $-s$ and adding gives exactly $2T$ on the left. The $G$ terms on the right are nonpositive. This avoids dividing by a vanishing factor at $q=\beta$.

Write
```math
 b_r=u_{r+3}+2u_{r+2}-u_r,\qquad
 d_r=u_{r+2}+u_{r+1}+u_r,\qquad
 z_r=u_{r+1}+u_r.
```
All are nonnegative, and $d_r,z_r$ are nondecreasing. Moreover $b_r=0$ for $r<0$ and $b_0=1$.

Let $S=B_0\mathbin\triangle B_T$. The board term in the sum of the two identities is at most $\sum_{w\in S}(b_{s(w)}+b_{-s(w)})$. The combined endpoint terms are at most
```math
 2d_{|s_0|+1}+2d_{|s_T|}. \tag{6}
```
Indeed at the start the positive term $2q^{s_0+1}$ occurs for just one of the two projections, and at the end the positive term $2q^{s_T}$ occurs for just one. For the exceptional peaks an index can be a peak for at most one projection. The first two indices have $|s_t|\le|s_0|+1$ and the last two $|s_t|\le|s_T|+2$. We get the bound using just the endpoints
```math
 \boxed{\quad
 2T\le\sum_{w\in S}(b_{s(w)}+b_{-s(w)})
  +2d_{|s_0|+1}+2d_{|s_T|}
  +8z_{|s_0|+1}+8z_{|s_T|+2}.
 \quad} \tag{7}
```
It holds for every integer centre and also with the other diagonal, by rotating the plane.

## 4. The square

Translate the square to $\{0,\ldots,n-1\}^2$ and put $c=n-1$. Up to first exit, all reads have $|s_t|\le n-1$. The terminal position has $|s_T|\le n$. Only cells of the square have changed. In place of the last two terms of (7) use $16z_{n-1}$ directly, since all exceptional peaks are reads inside the square. There are $n-|r|$ cells at each level $r$. Dividing by two now gives
```math
 \boxed{\quad
 S(n,n)\le n+\sum_{r=1}^{n-1}(n-r)b_r+2d_n+8z_{n-1}.
 \quad} \tag{8}
```
The same bound applies to every prefix that has not yet exited. Hence an infinite stay is impossible. All three sequences grow at most as $O(\beta^r)$ for nonnegative $r$ and $\sum_{k\ge1}k\beta^{-k}$ converges, proving the theorem.

The improvement uses genuine local dynamics through the identity of the two sites four steps apart. An estimate based solely on the sizes of the diagonal layers would not supply the relation (2).

## Short independent checks

Run `python -B clock_check.py` from this directory. It verifies the signed polynomial identities and both estimates on finite physical traces. These arithmetic and sign tests are supplementary. The argument above covers all lengths.

