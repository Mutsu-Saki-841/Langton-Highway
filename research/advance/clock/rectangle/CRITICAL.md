# The critical curve for products of two geometric weights

We prove a family of bounds for the time spent by the ordinary Langton ant in a finite region. All initial colourings and internal starting poses are allowed. A segment of $T$ reads in the region may include a last update stepping out. The signs of the coordinate axes can be chosen independently and their order interchanged.

The antecedents are Hao Ke's [*An Ant on the Clock*, version 0.4.1](https://www.kehao.me/papers/langtons-ant-clock/paper-v0.4.1.pdf#page=4), §§4–5, for the checkerboard field and anisotropic weights, and K. R. Etse's [two-row analysis](https://doi.org/10.4230/LIPIcs.MFCS.2026.49), §4.3.1, for the behaviour of a narrow strip. Here a finite-state refinement uses the [two-row return](README.md) and fifteen impossible short sequences. A single arithmetic certificate covers a continuum of parameters.

## 1. Statement

Let $a,b>1$ satisfy
```math
 \boxed{\ (a-1)(b-1)(a+b+3)=4.\ } \tag{1}
```
For any finite nonempty set $D\subset\mathbb Z^2$ put $w(x,y)=a^x b^y$. Then every segment of consecutive reads inside $D$ has length at most
```math
 C_{a,b}\sqrt{\left(\sum_D w\right)\left(\sum_D w^{-1}\right)} . \tag{2}
```
In particular, with the notation of the [rectangle note](README.md),
```math
 S(N,H)=O_{a,b}\!\left(a^{(N-1)/2}b^{(H-1)/2}\right).
```
The estimate holds **at equality** in (1), with no additional polynomial factor in $N,H$. For a rectangle the same order bound holds above the curve by replacing $(a,b)$ with $(a^\tau,b^\tau)$ at equality, $0<\tau<1$. For squares use $a=b=\alpha=(3+\sqrt{17})/4$. The [square certificate](../BOUND.md) gives the better explicit coefficient $18$ at this base. For fixed-height rectangles the [first moment recurrence](README.md) supplies a uniform polynomial without sending $a$ to one in (2).

For $m,n>0$ real, let $q>1$ be the unique solution of
```math
 (q^m-1)(q^n-1)(q^m+q^n+3)=4 . \tag{3}
```
Uniqueness follows by strict increase from zero to infinity. Taking $a=q^m,b=q^n$ gives $w=q^s$ at level $s=mx+ny$. A region of $M$ sites with level spread at most $R$ therefore has residence time $O_{m,n}(M q^{R/2})$. For fixed positive integer $m,n$, if each level contains at most $J$ sites, the geometric series sharpen this to $O_{m,n}(J q^{R/2})$. The statements are unchanged under reflection or interchange of the axes. Zero coefficients are excluded.

Equation (1) gives the minimal radial parameter for a uniform upper bound on a signed sum by the two endpoint weights, as proved in §6. The [profile obstruction](PROFILES.md) treats nongeometric scalar fields. For arbitrary weights depending on both coordinates, the [plane-field lower bound](FIELD.md) proves optimality of the minimizing exponential rate at every fixed rectangle aspect ratio. These obstructions concern proof methods and clock ranges. They give no lower bound on the residence time itself.

## 2. A finite language for the directions

For a step record $+1$ for east or north, $-1$ for west or south. Include the incoming sign at the beginning of the interval. Each of the $T$ transitions between successive signs is one read. Let $g$ be the product of the two signs at that read. By the checkerboard relation of the [rectangle note](README.md), products at successive visits to the same cell alternate. Consequently for every real field $f$,
```math
 \left|\sum_{t=0}^{T-1} g_t f(P_t)\right|\le\sum_{p\in D}|f(p)| . \tag{4}
```
The alternation property also holds in any of the axis choices above.

The following finite automaton retains a superset of all physical sign sequences.

**Short forbidden words.** A digit string denotes successive run lengths in a contiguous factor of the sign sequence, with either initial sign. Forbid the fifteen patterns and their reversals.
```math
\begin{array}{c|l}
\text{length in signs}&\text{run lengths}\\ \hline
6&33,\ 222,\ 1221,\ 11211\\
10&4213,\ 23212,\ 1132111,\ 132121\\
14&113123111,\ 313214,\ 421124\\
18&31312314,\ 42113214\\
22&4211312314\\
26&421131321314
\end{array}
```
For each entry, the steps strictly between the first and last signs return to their starting point with no earlier return, by counting horizontal and vertical signs separately. The product of the initial two signs equals the product of the last two. This contradicts alternation at the two visits. The test is preserved by reversal, global sign negation and exchanging the first axis. There are 50 distinct binary words. The two scripts below check all of them.

**A further rule for arbitrarily long factors.** Within the subsequence on either axis, at each pair of consecutive identical signs $A,A$, store the record $(A,B)$ where $B$ is the sign of the intervening step on the other axis. Two successive records on that same axis cannot be exact negatives of one another.

Indeed take the recorded axis vertical and the first $A$ positive, reflecting axes as needed. The first pair of vertical steps goes up through a row. Before the next recorded pair there are only alternations of vertical sign, so if the next pair is negative the path leaves through that row downwards after remaining in a two-row band. Its first and last horizontal signs agree by the return lemma. Equivalently, writing a dot for either sign, the additional forbidden factors are
```math
 A\,B\,A\,(\,.\ {-A}\ .\ A\,)^*\,.\ {-A}\ {-B}\ {-A},
 \qquad A,B\in\{-1,1\}.
```

**States.** Store the longest suffix that is a proper prefix of any of the 50 short forbidden words, and the two latest records, possibly absent, in the order of the next axis and the other axis. All four two-bit words occur as proper prefixes, so the suffix contains the last two signs when these exist. Begin with either single sign and empty records. Append signs in order $-1,+1$, rejecting a completed forbidden word or a violation of the record rule. This yields 628 reachable states. Mark also the axis of the next step, doubling the number to 1,256. Each transition $i\to j$ carries the appended sign $k$, sign product $g$ and multiplier $r^k$, where $r=a$ for a horizontal step and $r=b$ for a vertical step. There are 1,692 transitions.

## 3. The exact finite certificate

Interchange coordinates so $a\le b$. Then $1<a\le\alpha$ since the left side of (1) is increasing. Write $X=a-1$. The sign checks work on the larger open interval $0<X<4/5$. Eliminate $b$ using
```math
 X b^2+X(X+3)b-(X+2)^2=0,\qquad b>0. \tag{5}
```

The data [critical.json](critical.json) give each state $i$ a nonempty finite set $C_i$ of labels. Each is an integer Laurent polynomial in $a,b$ divided by $ab-1$. Let $h_i$ be the minimum of their values. We verify
```math
 d(i,j)=r^k h_j-h_i-g\ge0,\qquad
 \text{any path of zero-slack edges has at most 13 sign changes}. \tag{6}
```

For every transition $i\to j$ and every label $v\in C_j$, seek a label $u\in C_i$ with
```math
 r^k v-u-g>0
```
throughout the parameter interval. If no strict witness is found, require at least one identity $r^k v-u-g=0$ on the whole interval. In this case record an edge from $(i,u)$ to $(j,v)$ for every such identity. Verify that the recorded edges admit an integer rank between 0 and 13 which never decreases and rises by at least one if $g=-1$.

To deduce (6), take $v$ minimizing at the target state. The comparison and $h_i\le u$ prove nonnegativity. If the slack is zero, a strict witness is impossible, and each identity forces $u=h_i$ in value. A zero-slack path thus lifts **backwards**, starting with any minimizing label at its last vertex and using recorded edges. The rank proves the bound on changes. Retaining the label at each vertex matters because choices at a shared state need not agree.

| Check | Count |
|---|---:|
| Distinct Laurent numerators | 209 |
| Pairs of a state and a label | 1,469 |
| Largest number of labels at a state | 6 |
| Coverage checks | 1,934 |
| Checks with a strict witness | 462 |
| Recorded edges with $g=1$ | 780 |
| Recorded edges with $g=-1$ | 692 |

All comparisons use integer arithmetic. Multiply a difference by $ab-1$ and sufficient powers of $a,b$ to clear negative exponents. Then multiply by $X^J$ for the largest power $J$ of $b$ and reduce by (5), obtaining $P(X)+Q(X)b$. To prove the sign of a univariate polynomial $p$, substitute $X=4t/(1+5t)$ and multiply by $(1+5t)^{\deg p}$. Nonnegative coefficients, at least one positive, imply strict positivity for all $t>0$. Reverse signs for negativity. A mixed coefficient test may be inconclusive. All required witnesses pass the following sufficient tests.

* If $P,Q$ have a common weak sign, use that sign. Equality is certified only for $P=Q=0$ as polynomials.
* Otherwise use
```math
 \mathcal N=XP^2-X(X+3)PQ-(X+2)^2Q^2=X(P+Qb)(P+Qb')
```
where the other root $b'$ of (5) is negative. If $\mathcal N>0$ the two factors have the sign of $P$ by linear interpolation to zero. If $\mathcal N<0$ the factor at $b$ has the sign of $Q$.

The finite check proves (6) directly, independently of how the candidate sets were discovered.

## 4. A positive gain in 27 steps

For a positive constant $\rho$ put $W=\rho w$. Run the automaton on both the signs and their negatives using the same axes. If their current states are $i,i'$ define the head term
```math
 H=W h_i+ W^{-1}h_{i'}.
```
The second copy uses $W^{-1}$ as its weight. Put $M=\max_i|h_i|$. Let $\delta$ be the least **positive** one-sided slack in (6). This exists since the graph is finite and some paths have more than 13 changes. For example, a constant alternation of signs can be realized along a staircase of distinct sites. Define
```math
 \Gamma=b(ab)^6,\qquad
 \epsilon=\min\{1,\delta/(28\Gamma)\},\qquad
 f=W+W^{-1}-\epsilon .
```
Write $d_t,d'_t$ for the edge slacks in the two copies. Then
```math
 \Delta_t=H_{t+1}-H_t-g_t f(P_t)=
 W_t d_t+W_t^{-1}d'_t+\epsilon g_t . \tag{7}
```

In any 27 consecutive reads, choose the copy whose weight is at least one at the middle read. Every read in the block is at most 13 steps from the middle, and axes alternate, so the chosen weight stays at least $1/\Gamma$. If the chosen copy has a positive slack the sum of (7) is at least $\delta/\Gamma-27\epsilon\ge\epsilon$. If every slack there vanishes, there are at most 13 changes, and $\sum g_t\ge27-26=1$. The sum of (7) is again at least $\epsilon$.

To obtain a gain at every step put $\lambda=\epsilon/27$ and define
```math
 R_0=0,\qquad R_{t+1}=\max(0,R_t+\lambda-\Delta_t).
```
Equivalently, $R_t$ is the largest sum of $\lambda-\Delta_j$ over a suffix ending just before $t$, including the empty suffix. Deleting its first 27 terms cannot decrease that sum. Hence only the last 26 terms are needed and $0\le R_t\le26(\lambda+\epsilon)=R_*$. Now
```math
 (H_{t+1}+R_{t+1})-(H_t+R_t)-g_t f(P_t)\ \ge\ \lambda. \tag{8}
```

In the original east/north coordinates, the checkerboard relation is $g_t=(-1)^{\kappa+x_t+y_t}\sigma_t$, with $\sigma_t=1$ on white and $-1$ on black. Thus the field $-(-1)^\kappa\sum_{p\in B}(-1)^{p_x+p_y} f(p)$ changes by $-g_t f(P_t)$ at a read. Adding $H+R$ and dividing by $\lambda$ gives a unit-increment clock on finite-support boards with the specified memory. For arbitrary exterior colours it suffices to sum over the finite region until exit.

## 5. Summation over the region

Apply (8) to $T\ge1$ consecutive reads in $D$. The position after the last read has weight at most a factor $b$ larger than the last internal weight, in either copy. Since $0\le f\le W+W^{-1}$ and (4) holds,
```math
 \lambda T\le \big(1+(1+b)M\big)\sum_D(W+W^{-1})+R_* .
```
Minimizing the sum by taking $\rho=\sqrt{\sum_D w^{-1}/\sum_D w}$ gives (2), for example with
```math
 C_{a,b}=\frac{2(1+(1+b)M)+R_*}{\lambda}.
```
Here $\sqrt{(\sum_D w)(\sum_D w^{-1})}\ge1$. On a rectangle evaluate the two geometric sums, or center $W$ at $((N-1)/2,(H-1)/2)$. This gives the claimed bound including the exit move. It also rules out indefinitely many internal reads.

## 6. A two-peak obstruction

Suppose the one-sided estimate
```math
 \sum_{t=0}^{T-1}g_t w(P_t)\le C\big(w(P_0)+w(P_T)\big) \tag{9}
```
holds uniformly on finite physical paths. At equality in (1), the one-sided part of (6) proves this with $C=M$. Any bounded history coefficient multiplying $w$ in the head term of a nondecreasing one-sided clock would also imply (9).

Take a path coming from the southwest by alternating positive steps to $(0,1)$, then going south to $(0,0)$ and east to $(1,0)$, then alternating negative steps starting south. Arrive at the first peak from the west. The two arms have $`x-y\in\{-2,-1\}`$ and $`x-y\in\{1,2\}`$, respectively. Every site is distinct, so every finite part is realizable with a finite initial colouring. Both peaks and the valley have negative products and all other products are positive. As both ends recede the endpoint weights vanish. The limit on the left is
```math
 \frac{b(b+1)+a(a+1)}{ab-1}-(a+b+1)
 =\frac{4-(a-1)(b-1)(a+b+3)}{ab-1}.
```
The numerator must be nonpositive. This proves optimality along each ray $(a,b)=(q^m,q^n)$ for (9).

## 7. Reproduction

Run either check with Python 3.10 or newer. No packages are required.

~~~text
python -B critical.py
python -B critical_audit.py
~~~

The [first script](critical.py) reconstructs all states and labels, checks the comparisons and proves the rank bound. Its output is [critical.txt](critical.txt). For reconstruction it starts at each all-negative two-cycle with the exact constant-tail solution. Other labels are generated backwards as $r^k v-g$. A new label is dropped if covered by a smaller or equal existing one, and any uniformly larger old labels are removed.

The [second script](critical_audit.py) uses only [critical.json](critical.json). It checks the impossibilities by direct simulation of turns and flips. It builds a nondeterministic union of the 50 literal words and the four regular tests, then uses subsets of states. For the arithmetic it first substitutes $X=u/v=4t/(1+5t)$, writes $E=uv,\ F=u(u+3v),\ G=(u+2v)^2$ and uses $B=Eb$ with $B^2+FB-EG=0$. For a polynomial of bidegree $(I,J)$, clearing $v^I E^J$ gives $P+QB$ of degrees at most $d=I+2J$ and $d-2$ respectively, with $Q=0$ allowed. The norm $P^2-FPQ-EGQ^2$ has degree at most $2d$. The script obtains the coefficients by integer Newton interpolation and checks the same sign implications. Finally it iterates reachable sets after each sign change, allowing arbitrarily many intervening same-sign edges. After 14 changes the set is empty. See [critical-audit.txt](critical-audit.txt).

To export the canonical JSON, run `python -B critical.py --export` and capture standard output as ASCII. The SHA-256 digest excluding trailing whitespace is `ca2e1b26b88e85287f32a76f998947dc374ab4e662d8690fade10d6ecebcf4be`. The first JSON list stores Laurent numerators as triples $[i,j,c]$ for $c a^i b^j$. The second stores their zero-based indices at each state, in breadth-first order of the two starts and then of appended signs $-1,+1$, horizontal next axis before vertical.
