# Minimal black population and visited area

Fix the bit convention and words of [NINE](NINE.md). For any finite
physical reading $w$ of length $n$ let $m$ be the number of sites
first read black and $v$ the number of distinct sites read. For a
whole reading with first permanent standard letter at $n$, take $v$
over the first $n$ letters and $m$ over the whole reading. The latter
is the size of the unique minimal initial seed. Replacing it by the
count on the first $n$ letters changes $m$ by a bounded amount. In
the standard tail, after phase alignment and two complete periods,
all sites new to the tail itself are first read white.

We consider three possible ensembles $\mathcal R_n$.

* $\mathcal F_b$ at length $n$, all physical words with at most $b$
  bad internal nine-windows, for fixed $b\ge0$,
* the finite-seed pre-entry words at exact $N_9=b$, $E=n$, and fixed
  $0\le d\le b$, for fixed $b\ge1$, or
* the corresponding entire readings, counted once per reading.

Here $d$ is the number of finite standard lengths at least 149. We
use the pre-entry definition of $m$ for pre-entry words and the
whole-reading definition for entire readings. Put
$F_n=n^{1/3}(\log n)^{4/3}$.

**Theorem.** Write $\lambda(s,u)>0$ for the unique root
\[
            e^{2s+10u}\lambda^{-18}+e^{5s+14u}\lambda^{-28}=1.        \tag{1}
\]
For all fixed $s,u\ge0$, and on some open neighborhood of $(0,0)$,
\[
  \boxed{\displaystyle
       \log\sum_{w\in\mathcal R_n}\exp(sm(w)+uv(w))
             =n\log\lambda(s,u)+\Theta_{b,s,u}(F_n).}               \tag{2}
\]
For the unweighted ensembles put
$p=\lambda(0,0)^{-18}$, $q=1-p$ and $\ell=18p+28q$.
Uniform sampling gives the following outside a set of probability
at most $\exp(-c_b F_n)$.
\[
 \begin{split}
     \frac m n&=\frac{2p+5q}{\ell}
                 +O_b\big(\sqrt{F_n/n}\big),\\
     \frac v n&=\frac{10p+14q}{\ell}
                 +O_b\big(\sqrt{F_n/n}\big),\\
     14m+17v&=11n+O_b(F_n).
 \end{split}                                                        \tag{3}
\]
The two ratios tend respectively to about 0.14712099 and 0.52590036.
The estimates also hold on any one largest complete-profile fiber
in the pre-entry or entire-reading cases. Compare [BOX](BOX.md),
where a specially chosen profile allows order $n^2$ different
pairs of resources.

The deterministic upper frontier is linear to first order, and has a
sharp square-root error.
\[
                    \max_{w\in\mathcal R_n}(14m+17v)
                                =11n+\Theta_b(\sqrt n).             \tag{4}
\]
Section 5 also gives sharp logarithmic counts at prescribed mass
or area densities on the upper side of the typical value and slightly
below it.

## 1. Local charges and the deterministic upper frontier

Use the decomposition of [NINE §1](NINE.md) into $H,T,W$ runs and
exceptional letters. Denote by $n_A,n_B,n_C,n_D$ the numbers of the
four tokens, by $n_T,n_W$ the complete period counts in the periodic
runs, and by $K=n_A+2n_D$ the total quarter-turn count.

For a piece of a path count all of its distinct sites, and those
among them first read black, **ignoring** visits before the tested
history. Extending the tested history backwards can only remove
contributions from sites already visited. For each $H$ token after
the first in its run, retain just its immediate predecessor as history.
A direct check of all allowed adjacent pairs gives the same two
numbers for each target type irrespective of the predecessor. For
$T,W$ use one and two preceding copies respectively. The vertical
read ranges and advance imply that earlier copies cannot reach these
sites. Here are the resulting upper charges. The last column is the
weighted charge minus 11 times the bit length.

| Piece | Black first visits | Distinct sites | Weighted excess |
|---|---:|---:|---:|
| $A$ | 0 | 6 | $-63$ |
| $B$ | 2 | 10 | 0 |
| $C$ | 5 | 14 | 0 |
| $D$ | 13 | 24 | 84 |
| $T$ | 2 | 8 | $-100$ |
| $W$ | 0 | 22 | $-770$ |

Exceptional letters and initial pieces of runs cost $O(1+b)$.
In particular
\[
      14m+17v\le 11n+84n_D-63n_A-100n_T-770n_W+O(1+b).              \tag{5}
\]
Together with [WEIGHTED §3](WEIGHTED.md) this yields the upper bound
$11n+O(\sqrt n+1+b)$ even when $b$ grows. The same table bounds
$m$ by $5n/28+O(\sqrt n+1+b)$ and $v$ by $5n/9+O(\sqrt n+1+b)$.
All points on the line segment between $(1/9,5/9)$ and $(5/28,1/2)$
are limiting ratios $(m/n,v/n)$ already on each fixed stratum.
To attain them use a single long $B,C$ arm with prescribed limiting frequencies
and bounded end pieces as in [GROWTH §5.2](GROWTH.md).
Use the parity deletion and the congruence for $18,28$ to impose
$n$, allowing bounded changes at the two pure endpoints.
Thus this line segment is the limiting upper boundary for increasing
both resources.

For sharpness of the error in (4), use [NINE §§6–7](NINE.md) with
only the first reversal type $D$ repeated
$2\lfloor\delta\sqrt n\rfloor$ times, followed by four quarter bends
$BBBCAB$. Use initial geometric input 16. Include the initial
$W^{16}J$ if $d=b$ in the pre-entry construction and omit it otherwise.
Use the fixed terminal suffix of [GROWTH §5.2](GROWTH.md) for the
specified exact stratum, or stop after a straight run in the finite
$\mathcal F_0$ case. The spiral costs $O(\delta^2 n+\delta\sqrt n+1)$
bits and requires only $O(\delta\sqrt n+1)$ clearance. Take $\delta$
small and fill the remaining length by a long $C$ run, a $B$ run
of 16 to 29 copies, and $C^{16}$, with a leading parity deletion.
All contacts at $D$ are in isolated $C^{128}DB^{128}$ neighborhoods.
Their replay gives exactly the charges in the table for the central
$D$ and the adjacent straight tokens, apart from the artificial first
$C$ if the test is taken in isolation. Nonincident sides are disjoint
by the construction. The four quarter bends and the exterior contribute
only $O_b(1)$ to the defect from equality in (5). The result is
$14m+17v=11n+84n_D+O_b(1)$, proving (4).

## 2. Contact loss under independently chosen straight tokens

We give details because a deterministic estimate from straight
frequencies alone would be insufficient. The contacts in [BOX §1](BOX.md)
can save a linear number of both resources.

Fix a record as in [GROWTH §3](GROWTH.md). We may add cuts, token
counts and anchor coordinates for the straight arms below to the
record. There are at most $(n+1)^{O_b(K+1)}$ records. Test arrays of
independent $B,C$ letters on the remaining arms with probabilities
$p',q'>0$ adding to 1. The constants in this section can be chosen
uniformly when both probabilities have a fixed positive lower bound.
An assignment compatible with its record has every geometric property
imposed in the next two paragraphs. We never condition the independent
array law on these properties.

Discard the first and last two tokens of each $H$ run. The remaining
paths are simple. Across different runs remove all whole tokens incident
to a repeated mesh vertex from [WEIGHTED §3](WEIGHTED.md).
This costs $O(1+b)$ tokens, since every multiplicity $r\ge2$ satisfies
$r\le2(r-1)$ and each occurrence is on at most two incident edges.
Alternatively for fixed $b$ use the $O_b(1)$ intersection pairs
of [NINE §3.3](NINE.md). On now deleting the $A,D$ edges the
remaining maximal straight arms have **disjoint** anchor paths.
There are $O(K+1+b)$ such arms. Remove from the resource accounting,
but keep for the geometry, a buffer of 128 tokens at both ends of
each arm, or the whole arm when shorter.

Let $H_*$ count pairs of tokens on distinct arms, outside the buffers,
whose read footprints meet. Put $L_0=24 n_T+104 n_W$. Then
\[
 \begin{split}
   |m-(2n_B+5n_C)|&\le C(K+1+b)+L_0+C H_*,\\
   |v-(10n_B+14n_C)|&\le C(K+1+b)+L_0+C H_* .                       \tag{6}
 \end{split}
\]
Indeed, first sum the counts for the separate retained interiors.
On each straight interior the counts differ from the linear rule by
a bounded end error. A site visited on $r\ge1$ interiors can cause
an overcount at most $r-1$, bounded by the number of pairs. Each
meeting token pair accounts for only boundedly many sites. Inserting
the excluded letters in their original places can affect the first
read at at most one site per inserted letter. The tail adds at most
a constant number of black first reads in the entire-reading version.

We claim for the event $\mathcal A$ of compatibility with any given
record that there exist absolute positive $c,C'$ for the stated
probability range such that
\[
                      \mathbb E[1_{\mathcal A}e^{c H_*}]\le C'.       \tag{7}
\]

### 2.1 Only parallel arms need testing

Reverse the order and direction of south and west arms so that each
is oriented north or east. Their anchors are in the common half-lattice
coset $(1/2,1/2)+\mathbb Z^2$. An oriented token's footprint is within
10 in maximum norm of its initial anchor, also in the reversed case.
Thus a contact requires initial anchors within 20.

In north and east orientations respectively the paths are graphs
$x=f(y)$ and $y=g(x)$ with Lipschitz constants at most $1/3$.
They cannot have such a contact in their interiors. In fact take the
north-oriented anchor $(x_0,y_0)$ in question, with the east-oriented
anchor $(x_1,y_1)$ within 20. For $|y-y_0|\le45$ we have
$|f(y)-x_1|\le35$ and $|g(f(y))-y_0|\le20+35/3<45$.
The intervals are in the domains because of the buffers. The
intermediate value theorem would give a common vertex or intersection,
contrary to disjointness.

### 2.2 A fixed chance to force a crossing

Within either orientation use the following continuous and transverse
coordinates $(\theta,z)$ below.
\[
      (\theta,z)=
       \begin{cases}
            ((x+y)/4,\ x)   &\text{north},\\
            ((x-y)/4,\ -y)  &\text{east}.
       \end{cases}
\]
Every token adds 1 to $\theta$ and adds 1 or 0 to $z$ according as
it is $B$ or $C$. The fractional part of $\theta$ is fixed on each
arm and belongs to $\{0,1/4,1/2,3/4\}$. For integer $t$ let $z_i(t)$
be the transverse position at the start of arm $i$'s token with
$\lfloor\theta\rfloor=t$, whenever present.

A contacting pair of tokens has integer times differing by at most 10.
At the first token's integer time $t$ the other arm is also active,
and
\[
                          |z_i(t)-z_j(t)|\le30.
\]
Both arms have at least 102 tokens available from $t$, including the
current one. At each integer time consider all pairs so available
with transverse distance at most 32. For a compatible assignment the
resulting graph has bounded degree. Indeed the interpolated positions
at the common time $t+3/4$ differ by at most one from their respective
$z_i(t)$, are all distinct, and lie on the quarter lattice.
Choose a deterministic maximal matching of this graph, also on trial
arrays that do not respect the record. Write $k_t$ for its size.
On compatible arrays the number of edges is at most a constant
times $k_t$. Each such edge at $t$ accounts for at most 42 possible
contact pairs of tokens, by the bound on time difference. Therefore
$H_*\le C\sum_t k_t$ summed over the two orientations.

Reveal the independent tokens in increasing integer time, using
the reversed order on reversed arms. Initial positions and durations
are fixed in the record, including for reversed arrays. Thus
$k_t$ and its matching are known **before** revealing time $t$.
For a selected pair, choose a fixed ordering of the two arms. The
next 34 letters on the first arm being all $B$ and on the second
all $C$, followed by 68 letters with the choices interchanged,
has conditional probability
\[
                              \rho=(p'q')^{102}>0 .
\]
The transverse difference after 34 increments is at least 2, and
after 102 increments is at most $-2$. At the common continuous
times $t+34$ and $t+102$ the same signs hold, because each individual
endpoint is displaced by less than one when shifting to the common
time. This forces intersection, impossible on $\mathcal A$. For
different pairs of the matching the trials are conditionally independent.

Use one orientation and one residue of $t$ modulo 102 at a time. The
successive trial blocks use disjoint time intervals. Given the past,
the probability of avoiding all the indicated events in one block
is $(1-\rho)^{k_t}$. Multiplying conditional bounds, with
$\alpha=-\log(1-\rho)$, gives
\[
                 \mathbb E\!\left[1_{\mathcal A}
                    \exp\Big(\alpha\sum_{t\text{ in class}} k_t\Big)
                            \right]\le1 .
\]
For example the indicator of compatibility can first be replaced by
the larger indicator that all trials in this class were avoided.
This justifies the estimate with random, history-dependent matchings.
There are 204 classes. Bounding their sum by 204 times their largest
and then summing the 204 exponential bounds proves (7).

## 3. The weighted count

Set $\lambda=\lambda(s,u)$ in this section. Use in the independent
arrays the probabilities
\[
                    p'=e^{2s+10u}\lambda^{-18},\qquad
                    q'=e^{5s+14u}\lambda^{-28}.
\]
For a compatible assignment let $L$ be the total bit length of its
straight tokens, including those in the straight buffers. Equivalently
keep all $B,C$ arrays of the decomposition as in [GROWTH §3](GROWTH.md),
marking the cuts for the preceding contact test. Their probability is
\[
                \exp\big((2n_B+5n_C)s+(10n_B+14n_C)u\big)\lambda^{-L}.
\]
If $s,u\ge0$, the local upper charges in §1 show that the actual
weight $e^{sm+uv}$ divided by this probability is at most
\[
              \lambda^n\exp\big(O_{s,u}(K+1+b)-c_{s,u} L_0\big).
\]
Indeed
\[
           \log\lambda>\frac{2s+10u}{18}
               \ge\max\{(2s+8u)/24,\ 22u/104\}.
\]
The nonstraight and nonperiodic pieces have total length $O(K+1+b)$.
For $s,u$ in a sufficiently small neighborhood of zero, (6) gives
the same upper estimate with an additional factor $e^{c H_*/2}$
using $c$ from (7). Continuity gives such a neighborhood where the
probabilities remain bounded away from zero, $C(|s|+|u|)\le c/2$
can be enforced, and $\log\lambda>|s|+|u|$ holds near zero.

As in [GROWTH §§1–3](GROWTH.md), the compatibility probability at
each record is at most $C_b\exp(-c_b K^4/n)$. The new record fields
only restrict this event. In the second parameter range apply
Cauchy–Schwarz to get
\[
        \mathbb E[1_{\mathcal A}e^{cH_*/2}]
                 \le (C'\Pr(\mathcal A))^{1/2}.
\]
The same number $(n+1)^{O_b(K+1)}$ of records suffices, counting all
extra cuts. Summing over $K$ as before gives the upper bound in (2).

For the lower bound use [GROWTH §§4–5](GROWTH.md) with probabilities
$p',q'$ and corresponding mean displacement $(p',4-p')$.
The confinement estimate holds for any fixed probabilities in
$(0,1)$. The filling word lengths have total probability bounded below
for every sufficiently large even target, by the convex recurrence
with coefficients $p',q'$. In these constructed words the arms have
no contacts except in the fixed buffers near their joins. Thus
\[
             m=2n_B+5n_C+O_b(K+1),\qquad
             v=10n_B+14n_C+O_b(K+1).
\]
The bit length outside the independently weighted arrays is
$O_b(K+1)$. The ratio between the actual weight and the array
probability is at least $\lambda^n\exp(-O_{b,s,u}(K+1))$.
This factor, combined with (14) of [GROWTH](GROWTH.md), gives the
positive lower correction in (2).

## 4. Concentration

The root in (1) is analytic near zero by implicit differentiation,
with
\[
      \partial_s\log\lambda(0,0)=(2p+5q)/\ell,\qquad
      \partial_u\log\lambda(0,0)=(10p+14q)/\ell .
\]
The upper bound in (2) is uniform near zero by the proof above.
A quadratic Taylor estimate and the exponential Markov inequality
with positive and negative parameters of order $\sqrt{F_n/n}$
give the first two assertions of (3), since the denominator has
size at least $\lambda(0,0)^n$ for large $n$. More explicitly the
logarithmic error from tilting with a parameter $t$ is at most
$C_b F_n+C_b n t^2$. A sufficiently large constant in the permitted
deviation absorbs these terms.

For the third assertion restrict first to $K\le C_b(n\log n)^{1/3}$
and $L_0\le C_b F_n$ using [GROWTH §§6 and 8](GROWTH.md).
On the remaining records (7) bounds the number of compatible words
with $H_*>t$ by
\[
                      \lambda(0,0)^n\exp(C_b F_n-c t).
\]
Choosing $t$ a sufficiently large multiple of $F_n$ and using (6)
gives the desired relation, since
\[
                 14(2n_B+5n_C)+17(10n_B+14n_C)
                                  =11(18n_B+28n_C).
\]
This argument also gives
$m=2n_B+5n_C+O_b(F_n)$ and $v=10n_B+14n_C+O_b(F_n)$
with the same error probability. The bounds on the exceptional
counts hold for every subset, and [GROWTH §5.3](GROWTH.md) gives
the needed denominator even on a largest profile fiber.

## 5. Counts at a prescribed mass or area density

Take a resource $J=m$ or $J=v$ with token values
\[
        (\alpha_B,\alpha_C,w_0)=
             \begin{cases}
                (2,5,17) & J=m,\\
                (10,14,14) & J=v.
             \end{cases}
\]
Let $\rho_*$ be its typical density from (3) and
$\rho_{\rm top}=\max\{\alpha_B/18,\alpha_C/28\}$.
For some $\eta>0$ and every fixed
$\rho_*-\eta<\rho<\rho_{\rm top}$ let $p_\rho\in(0,1)$ solve
\[
            \rho=\frac{\alpha_B p_\rho+\alpha_C(1-p_\rho)}
                            {18p_\rho+28(1-p_\rho)} .
\]
Then for every ensemble in the theorem,
\[
 \boxed{\displaystyle
 \log\#\{w:\rho n\le J(w)\le\rho n+w_0\}
       = n\,\frac{H(p_\rho)}{18p_\rho+28(1-p_\rho)}
                                     +\Theta_{b,\rho}(F_n),}         \tag{8}
\]
where $H(x)=-x\log x-(1-x)\log(1-x)$. For $\rho\ge\rho_*$
the same estimate holds on $J\ge\rho n$.

To see this, write $\lambda_t$ for the one-variable specialization
of (1) using $t$ on the selected resource and zero on the other.
Choose $t$ so that $e^{t\alpha_B}\lambda_t^{-18}=p_\rho$.
Indeed the required solution is
\[
        t=\frac{28\log p_\rho-18\log(1-p_\rho)}
                         {28\alpha_B-18\alpha_C}.
\]
This has $t\ge0$ for $\rho\ge\rho_*$ and is small for $\rho$ just
below $\rho_*$. The identity
\[
             \log\lambda_t-t\rho
                 =\frac{H(p_\rho)}{18p_\rho+28(1-p_\rho)}
\]
follows by multiplication of the two log-probabilities by their
probabilities and addition. The upper bound in (8) now follows from
(2), with the same argument on the upper half-line for $t\ge0$.

For the lower bound use the tilted construction of §3, but change the
choice of the final filling word $V$. Write $k$ for the number of
bends, $w$ for its spacing parameter in [GROWTH §5](GROWTH.md)
and $L$ for the even bit length still to fill. Uniformly over the
allowed earlier choices $L\ge n/2$ for large $n$. If $J_0$ is the
resource with $V$ empty, then
\[
                         J_0=\rho(n-L)+O_{b,\rho}(kw).
\]
In fact each array has its number of $B$ tokens within $O(w)$ of
$p_\rho$ times its token count by the confinement bounds. There are
$O(k)$ fixed buffers, bends and joins. With $V$ inserted and containing
$r$ letters $B$ and $s'$ letters $C$, the resource increases by
**exactly** $\alpha_B r+\alpha_C s'$. The $C$ buffers on both
sides and the uniform upward clearance give the same boundary
charges before and after insertion. The terminal contacts are just
translated, including in the whole-reading case.

Among integer solutions to $18r+28s'=L$ a step $(14,-9)$ changes
$\alpha_Br+\alpha_Cs'$ by $-17$ for mass, or by $14$ for area.
We can therefore reach the specified band. The chosen solution
differs from
\[
          \frac{L}{18p_\rho+28(1-p_\rho)}(p_\rho,1-p_\rho)
\]
by $O_{b,\rho}(kw)$ in each component by the invertible two by two
system. Both counts are positive for large $n$ since $kw=o(n)$.

Use all orders of those letters. Their combined tilted probability is
at least
\[
            \binom{r+s'}r p_\rho^r(1-p_\rho)^{s'}
                       \ \ge\ \exp(-C\log n-C(kw)^2/n).
\]
For the bound, change the binomial parameter to $r/(r+s')$. Then
$r$ is a mode and its probability is at least $1/(r+s'+1)$.
Changing back costs the sample size times the relative entropy in
the exponent, bounded by a constant times $(kw)^2/n$ by the
quadratic Taylor estimate inside $(0,1)$. The loss is $o(F_n)$
since $(kw)^2/n=O(w)$. Therefore the positive correction in the
tilted lower bound survives. Removing the weights costs $t\rho n+O(1)$
in the logarithm, proving (8).

## Verification

The local charges and numerical values in this note are checked by
`python -B mass.py`. The probability estimates are proved directly
in §§2–5. For the underlying geometric certificates and the explicit
spirals see [NINE](NINE.md) and [GROWTH](GROWTH.md).

