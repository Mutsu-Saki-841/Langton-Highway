# Counting finite readings beyond the entropy

Use the words and graph checks of [NINE](NINE.md) and the languages
of [DYNAMICS](DYNAMICS.md). In particular $\mathcal F_b$ consists of
all physical finite words with at most $b$ bad **internal** nine-windows.
Write $\mathcal E_{b,d}$ for the finite-seed readings up to but excluding
the first permanent standard letter, with **exactly** $N_9=b$ and
$d$ finite standard lengths at least 149. We count binary words, so
a word has weight one however many seeds give it. Put
\[
 p=\lambda^{-18},\qquad q=\lambda^{-28},\qquad p+q=1,\qquad
 a_n=(n\log n)^{1/3},\qquad F_n=a_n\log n.
\]
Here $\lambda>1$. The notation $B$ always denotes the 18-bit token.

**Theorem.** For each fixed integer $b\ge0$,
\[
 \boxed{\displaystyle
    \log|\mathcal F_b\cap\{0,1\}^n|
        =n\log\lambda+\Theta_b\big(n^{1/3}(\log n)^{4/3}\big).}       \tag{1}
\]
For fixed $b\ge1$ and every $0\le d\le b$ the same formula holds for

* $\mathcal E_{b,d}$ at length $n$,
* different entire infinite readings at entry $E=n$ on that stratum,
* the greatest number of different such readings realizing one
  complete profile $(N_r)_{r\ge1}$, including when just their pre-entry
  words are counted.

All estimates hold for **every** sufficiently large integer $n$. The
correction to $n\log\lambda$ in (1) is positive. The corresponding
ordinary generating functions in $n$ are transcendental. Compare the
two-sided $H$-factor count $\asymp n^2\lambda^n$ and the two-sided
$X_b$-factor upper bound $(n+1)^{O_b(1)}\lambda^n$ in
[DYNAMICS §2](DYNAMICS.md). Finite admissibility and extendibility in
both directions give different sizes already on the logarithmic scale
after subtraction of $n\log\lambda$.

A turn statistic distinguishes a uniform reading from a uniform profile.
Define $h_i=N_{i+1}-N_i$ and
\[
                 \tau=h_{20}-h_{21}+h_{28}-h_{35}+2h_{54}.          \tag{2}
\]
On any fixed $\mathcal E_{b,d}$ stratum at entry $n$, under the uniform
distribution on **entire readings**,
\[
      \Pr\{c_b a_n\le\tau\le C_b a_n\}
                  \ge 1-\exp(-c'_b F_n).
                                                                        \tag{3}
\]
Under the uniform distribution on **complete profiles** on the same
stratum, for a sufficiently large constant $k_b$ and
$k_b\le k\le\sqrt n$,
\[
     \Pr\{\tau\le k\}\asymp_b
     \begin{cases}
       (k/\sqrt n)^6 & d<b,\\
       (k/\sqrt n)^5 & d=b .
     \end{cases}                                                       \tag{4}
\]
In fact $\tau=O_b(\sqrt n)$ and is bounded below by a constant
depending only on $b$. Thus the two distributions have asymptotically
disjoint typical sets even after retaining only five histogram entries.
For example one can separate them at $n^{5/12}$.

## 1. A geometric cost of many turns

Apply the decomposition of [NINE §1](NINE.md) to the fully contained
length-149 windows of a word in $\mathcal F_b$. The last 148 letters
can be exceptional. There are $O_b(1)$ runs of $T,W,H$, together with
$O_b(1)$ exceptional bits. Choose a fixed convention for bounded end
truncations. Let
\[
                          K=\sum_H(\#A+2\#D).
\]
Inside each $H$ run discard two tokens at each end, or the whole run if
it has fewer than five tokens. The anchor polygon of the remainder is
simple by [NINE §3.2](NINE.md). This uses only the physicality and
internal token rules of a **single** run. We need no comparison between
different runs.

For $K$ large enough in terms of $b$, at least one trimmed polygon has
at least $c_b K$ quarter turns, counting $D$ twice. Its total signed
turning is $\pi/2$ times this number up to a bounded error, by the
tangent lift in [NINE §4](NINE.md). The secant formula there expresses
its turning as the sum of the two net changes of bearing from its ends.
Thus for one endpoint $O$ we have
\[
             \sum_z(1+\|z-O\|_\infty)^{-1}\ge c_b K.                  \tag{5}
\]
Here and below constants can change from line to line. The sum is over
edge starts. Indeed the magnitude of the bearing change of each edge
is bounded by a constant times its summand because its length is at most
4. This also bounds the contribution at the incident edge by a constant.

Relative to $O$ the vertices are distinct integer points. The at most
$K$ summands from $A,D$ together are $O(\sqrt K)$, by counting at most
$8j$ vertices on each shell of positive integer radius $j$ through
$\sqrt K$ and using the total count outside. Thus (5) still holds with
a smaller constant on the straight tokens $B,C$ alone.

Let $L(r)$ count these straight starts in the closed square of
maximum-norm radius $r$ around $O$. For some integer $1\le r\ll_b n/K$,
\[
                       \frac{L(r)^3}{r^4}\gg_b\frac{K^4}{n}.           \tag{6}
\]
To see this take the first dyadic radius $R\ge C_b n/K$ with $C_b$
large. The tail of (5) beyond $R$ is at most $n/R$. If $J$ is the
largest $L(r)^3/r^4$ over dyadic radii from 1 to $R$, the sum inside
is bounded by
\[
       2\sum_{r=1,2,4,\ldots,R}L(r)/r
        \ll J^{1/3}R^{1/3}.
\]
Together these estimates prove (6) without a logarithmic loss.

Inside each maximal $B,C$ arm, selected edge starts form one interval,
possibly empty, since each Cartesian coordinate is monotone. All
their endpoints have distance at most $r+4$ from $O$. Orient the
selected intervals to the north or east by reversing the order and
direction of the edges if necessary. Take coordinates relative to $O$.
For the two orientations define the clock $u$ and transverse position
$z$ as follows.

| Orientation | $u$ | $z$ | Change under $B$ | Change under $C$ |
|---|---|---|---|---|
| North | $x+y$ | $x$ | $(4,1)$ | $(4,0)$ |
| East | $x-y$ | $-y$ | $(4,1)$ | $(4,0)$ |

Group by orientation and residue of $u$ modulo 4. One of the eight
families has at least $L(r)/8$ edges. Use the integer time
$t=(u-\mathrm{residue})/4$ for this family. Its total clock span
is $O(r)$, and the site interval for $z$ has size $H_0=2r+9$.
Simultaneously active walkers have pairwise distinct positions at every
common integer time, since $(u,z)$ determines the Cartesian vertex and
the polygon is simple. This remains true when some arms have been reversed.

## 2. Probability cost of the simultaneous walks

Consider a family of independent Bernoulli walks on $H_0$ consecutive
sites, each with prescribed start and finish times and positions. In
one step the probability of staying is $q$ and of moving one site to
the right is $p$. Let $m_t$ be the number taking the step from $t$
to $t+1$. The **unconditional** probability of making all prescribed
finishes, remaining in the interval and staying disjoint at common
integer times is at most
\[
               \exp\!\left(-c H_0^{-2}\sum_t m_t^3\right).           \tag{7}
\]

Here is a proof using finite matrices. On a single step, the transition
matrix on the interval is $P_{ij}=q\,1_{j=i}+p\,1_{j=i+1}$. Missing
mass at the right boundary is killed. For $m$ walkers with distinct
sites at each end of the step, their order cannot change. Consequently
the matrix of transitions between sorted $m$-subsets has entries the
$m$ by $m$ minors of $P$. In each determinant only the order-preserving
matching can give a nonzero term. At a time when an interval ends, remove
its prescribed site from the subset, killing the term if that site is
missing. When an interval starts, add its prescribed site, killing if
already occupied. These are partial permutations of subset bases, of
operator norm at most one. This prescription can ignore label checks
at removal, and can remove before inserting, since we need an upper
bound. Every valid labeled assignment contributes its probability to
the resulting matrix product from the empty state back to the empty
state. Its record is injective, as labels are introduced at known sites
and follow the sorted order on each step.

The singular norm of the matrix of minors is the product of the largest
$m$ singular values of $P$. Indeed the minors respect products by the
determinant expansion, preserve orthogonality and on a diagonal matrix
are the $m$-fold products. Apply a singular value decomposition. In
quadratic-form order $PP^\top$ is bounded above by the tridiagonal
matrix with diagonal $p^2+q^2$ and neighboring entries $pq$. Only its
last diagonal term was increased. Using the sine vectors with components
$\sin(\pi i j/(H_0+1))$, the decreasing singular values satisfy
\[
 \sigma_j(P)^2\le 1-2pq\big(1-\cos(\pi j/(H_0+1))\big)
        \le 1-\frac{4pq\,j^2}{(H_0+1)^2}.
\]
Their product through $m$ is at most $\exp(-cm^3/H_0^2)$.
Multiplying norms proves (7), also for steps with no active walkers.

In §1, $\sum_t m_t\ge L(r)/8$ over $O(r)$ steps. By convexity the
exponent lost in (7) is at least
\[
             cL(r)^3/r^4\ \ge\ c_b K^4/n.                             \tag{8}
\]

## 3. Counting straight-token choices

Let $f_{b,K}(n)$ count the words of $\mathcal F_b$ at the given $n,K$.
For some positive constants we have
\[
       f_{b,K}(n)\le
       \lambda^n\exp\big(C_b(K+1)\log(n+1)-c_bK^4/n\big).              \tag{9}
\]

To justify the bookkeeping, fix the cuts, phases, exceptional bits and
ordered turns of the decomposition, the numbers of tokens on its
straight arms, the chosen polygon, endpoint, dyadic square and family,
and the subintervals in the chosen arms with both endpoint coordinates
relative to $O$. These are $O_b(K+1)$ integers or fixed-alphabet symbols
of size $O_b(n+1)$, including empty-arm information. One may fix bit
lengths as well. Thus there are at most $(n+1)^{O_b(K+1)}$ such records.
Given a record the remaining choices are arrays of $B,C$ tokens,
and these choices and the record determine the binary word.

Assign independent probabilities $p,q$ to $B,C$ on every such array.
Every compatible assignment has probability $\lambda^{-L}\ge\lambda^{-n}$
where $L$ is its total straight bit length. Crucially, the probability
space is **not conditioned** on the lengths, the geometric record, or
the endpoints. The valid assignments are a subset of the event in
§2 on the selected intervals, read in reverse order when necessary.
All other requirements can be dropped. This proves (9) by (8), enlarging
$C_b$ for bounded $K$.

Optimizing over $K$ gives the upper bound in (1). More explicitly,
$K^4/n=(K/a_n)^4 F_n$ and $K\log n=(K/a_n)F_n$. The loss dominates
for $K\gg_b a_n$. There are only $n+1$ possible values of $K$.
The pre-entry words are in $\mathcal F_b$, and their infinite extensions
permit at most 104 choices of phase. These facts give all other upper
bounds in the theorem.

## 4. A lower bound on the mass of a narrow arm

For a word of $m$ independently chosen $B,C$ tokens write
$D_j=\#B[1..j]-pj$. For any fixed $C_0>0$ and $\eta>0$ there are
constants $A_0,C_1$ such that for all sufficiently large $s$,
all $m\ge s^2$ and all real $|t|\le C_0 s$,
\[
    \Pr\big\{|D_m-t|\le\eta s,\quad
                  \max_{j\le m}|D_j|\le A_0s\big\}
               \ \ge\ \exp(-C_1m/s^2).                               \tag{10}
\]

For a direct proof split the steps into $\lfloor m/s^2\rfloor$
blocks of nearly equal integer lengths $L\asymp s^2$. Ask for
$|D|\le\eta s$ at every intermediate block endpoint and
$|D_m-t|\le\eta s$ at the last endpoint. Given any allowed preceding
value, the next endpoint condition has probability at least some
$c>0$. Indeed for the binomial count of length $L$ every integer
within $C_2\sqrt L$ of $pL$ has probability $\gg_{C_2}L^{-1/2}$.
Chebyshev gives a fixed mass near the mean, hence one such value with
the required lower bound in a fixed enlarged interval. Adjacent
probability ratios $(L-j)p/((j+1)q)$ are $1+O_{C_2}(L^{-1/2})$
throughout that interval, which proves the bound at every required
integer. There are $\gg_\eta\sqrt L$ eligible integers.

The probability that the centered increment anywhere inside the block
exceeds $A' s$ in absolute value is at most $Lpq/(A's)^2$. To see
this, partition by the first such crossing. The conditional second
moment of the final centered increment on each crossing is at least
$(A's)^2$ by the independent mean-zero remainder. Take $A'$ so large
that the exceptional probability is below $c/2$ and put
$A_0=A'+\eta$. Multiplying the conditional lower bounds proves (10).

## 5. An expanding spiral with many durations per arm

Use the north-facing anchor frame of [NINE §3](NINE.md). In an
arbitrary $B,C$ word the Cartesian displacement at the $j$th boundary is
\[
                    jv+(1,-1)D_j,\qquad v=(p,4-p).
\]
Use an orientation-preserving linear similarity $S_0$ taking $v$ to
$e_y=(0,1)$. It commutes with quarter turns, and it has inverse norm
$\|v\|_2\le4$. In its coordinates the displacement is
$j e_y+d_0D_j$ where $d_0=S_0(1,-1)$ is independent of $e_y$.

For a small fixed $\delta>0$ let
\[
       k=4\lfloor\delta a_n/4\rfloor,\qquad
       w=\left\lfloor n/(1000k^2)\right\rfloor.
\]
In particular $w\to\infty$ and $k/w\to\infty$. In the similarity
coordinates take ideal successive arms of lengths $(k+i)w$,
$i=1,\dots,k$, initially north, turning left after every arm. After
$4j$ arms the vertex is $(2j,-2j)w$. The next four sides reach in turn
the top $y=(k+2j+1)w$, the left $x=-(k+2j+2)w$, the bottom
$y=-(2j+2)w$ and the right $x=(2j+2)w$. Each side after the first
lies beyond the preceding nonincident sides by at least $w$ in one
coordinate, since the preceding side extended the corresponding
extreme. In particular distinct nonincident sides have maximum-norm
distance at least $w$. The ideal exit goes north from $(k/2,-k/2)w$,
also strictly to the right of every side except the last.

### 5.1 Steering with a fixed endpoint error

Put $G=BBBCAB$, a left turn of 115 bits with local anchor displacement
$(0,16)$. Each actual arm, including its terminal turn, is
\[
                        C^{128}\ U_i\ C^{128}\ G,                      \tag{11}
\]
where $U_i$ is an independently weighted straight word with a number
$m_i$ of tokens to be specified. Let $s=\epsilon w$. We maintain
Euclidean endpoint error at most $s$ in the similarity coordinates.

Given an allowed previous endpoint, express its error in the current
local frame, add the constant displacement $S_0(0,1040)$ of the
buffers and the bend, and write this sum as $\alpha e_y+\beta d_0$.
Then $|\alpha|,|\beta|\le C_0s$ with a fixed $C_0$ for large $n$.
Choose **any integer** $m_i$ within $\eta s$ of $(k+i)w-\alpha$,
where $\eta(1+\|d_0\|_2)<1$. Require
\[
            |D_{m_i}+\beta|\le\eta s,\qquad
                            \max_{j\le m_i}|D_j|\le A_0s .
\]
These inequalities restore the endpoint error, by the triangle
inequality. For each allowed history there are at least $c w$ different
choices of $m_i$. Each lies between $kw/2$ and $3kw$, hence exceeds
$s^2$ eventually, and the allowed $U_i$ at that duration have Bernoulli
mass at least $\exp(-C k/w)$ by (10).

Every point of the arm, including every read, is within $C_3s+O(1)$
of the ideal side. This follows from the partial-displacement formula,
the initial error, the bound on $m_i-(k+i)w$, and the bounded footprints
of the buffers and bend. The constants $C_0,\eta,A_0,C_3$ can all be
fixed **before** choosing $\epsilon$. Choose $\epsilon$ so small that
this last bound is less than $w/10$ for large $n$.

After the $k$th turn the local heading is north. Use a straight exit
\[
                              C^{128}\ U_*\ C^{128},
              \qquad |U_*|_{\rm tokens}=100kw .
\]
Use (10) with $t=0$, of mass at least $\exp(-Ck/w)$, so this exit lies
within $w/10$ of the ideal exit line, decreasing $\epsilon$ once if
needed. The end of the exit is above the entire spiral also in the
original Cartesian height. Indeed the spiral in the similarity frame
lies in the square of radius $3kw$ about the start. Its Cartesian
heights relative to the start have magnitude at most $18kw$, whereas
the exit advances by at least $300kw$ in Cartesian height. We can
now append an arbitrary complete straight word $V$ and $C^{16}$.

### 5.2 Physicality and the terminal pieces

Nonincident arms have disjoint footprints by the separation just
proved. At any bend take its incoming Cartesian frame as north and its
initial anchor as the origin. The previous straight part has
nondecreasing height up to 0, and its portion outside the last 128
copies of $C$ is at least 512 lower at its outermost boundary. The
next part heads west, with nondecreasing height from 16 and
nonincreasing horizontal coordinate from 0. Beyond its first 128
copies of $C$ this coordinate is at most $-512$. The intervening
straight buffers and the bend have exactly the contacts covered by
the local $C^{128}G C^{128}$ replay. Straight runs of $B,C$ are
unrestricted by the triple and height check of [NINE §6](NINE.md).
The same checks cover the nine-windows. No standard length-149
interval occurs here. Away from the bends only marker gaps 18 and
28 occur, and the bend neighborhoods can be checked directly. Equivalently
every five-token piece belongs to the table of [NINE §2](NINE.md)
and its first token has all match lengths at most 59.

For (1) we may stop at $V C^{16}$, obtaining a word of $\mathcal F_0$.
For $\mathcal E_{b,d}$ take $b\ge1$. If $d=b$, prepend
$W^{16}J$ and append
\[
                  S(T')^{16}I (W^{16}P)^{b-1} W^\infty.              \tag{12}
\]
The initial $W^{16}J$ approaches the spiral from below in the frame
of [NINE §6](NINE.md), and its terminal contact with $C^{128}$ is
the checked join. It is bounded in size and hence clear of the rest of
the spiral, since every other side stays at distance at least $w$
from the initial point. If $d<b$, omit the initial $W^{16}J$ and append
\[
          S(T')^{16}I (WP)^{b-1-d}(W^{16}P)^d W^\infty .             \tag{13}
\]
All suffix contacts and lengths are as in
[NINE §§6–7](NINE.md). The suffix heads upward and is separated from
the spiral by the exit. It has exactly $b$ bad nine-starts. The
initial long interval when present and the long intervals in (12)
or (13) give exactly $d$ finite lengths at least 149. The entry
is at the start of the displayed final $W^\infty$ for $b=1$, and
seven letters earlier for $b>1$. All infinite words so constructed
need only finite black seeds.

For each version, remove zero or one initial bit to give the required
parity of the target length $n$, using only the parity of the fixed
pieces. The $k$ bends together have even length, and all variable
tokens have even lengths. A truncation preserves realizability and the
specified costs, with the initial pose restored by a rigid motion.
All prescribed pieces before the target cut, excluding $V$, have
total bit length at most $n/2$ for large $n$, since there are at most
$3k^2w+100kw$ variable tokens outside $V$ and $O_b(k+1)$ fixed bits.
Choose $V$ of precisely the remaining even bit length. The total
Bernoulli mass of all such $V$ is bounded below by a positive constant
by the recurrence of [DYNAMICS §2](DYNAMICS.md).

### 5.3 Counting without multiplicity

Restore the known deleted bit if necessary. Remove the fixed initial
and terminal pieces and parse the prefix-free code of $A,B,C$.
Each $A$ locates exactly one $G$ with a prescribed offset. Hence all
$U_i$ with their durations can be recovered, since the buffers are
fixed. The token length of $U_*$ is fixed as well, so $V$ is recovered.
These choices give distinct words even when only the pre-entry letters
are retained.

Each straight array has Bernoulli weight $\lambda^{-L}$ for its bit
length $L$. The fixed bits cost a factor at worst $\exp(-O_b(k+1))$
when normalizing the word count by $\lambda^n$. Summing the positive
weights successively, using the uniform lower estimates for every
allowed history including the exit and filling word, gives
\[
       \lambda^{-n}\#\{\text{words constructed}\}
             \ \ge\ (cw)^k \exp(-Ck^2/w-C_b(k+1)).                  \tag{14}
\]
The different durations contribute separate summands by the
injectivity argument. They may overlap as events in an infinite
Bernoulli trial.
Now $\log w=(1/3+o(1))\log n$ and
$k^2/w=O(\delta^3 k\log n)$. Choose $\delta$ small after the previous
constants have been fixed. Then (14) is at least $\exp(c_b F_n)$.
This proves all lower bounds except the assertion about the largest
fiber, which follows by dividing by the polynomial upper bound for the
number of profiles in [NINE §7](NINE.md). That division costs only
$O_b(\log n)$ in the logarithm.

Finally if any corresponding ordinary generating function $f(z)$
were algebraic, its polynomial equation would bound it polynomially
in $1/(z_0-z)$ on the real line just below $z_0=1/\lambda$.
Indeed the leading coefficient in $f$ can vanish only to finite order
there, and one can divide the equation by the next-to-highest power
of $f$ whenever $f\ge1$. But (1) gives radius $z_0$ and the $n$th
term alone at $z=z_0(1-1/n)$ exceeds every power of $n$ eventually.
This proves transcendence.

## 6. Reading the turn scale from a profile

For any pre-entry word as in the theorem,
\[
 \begin{split}
   K &= h_{20}-h_{21}+h_{28}-h_{35}+2h_{54}+O_b(1)\\
     &= -2h_9+h_{11}+2h_{12}-2h_{13}+h_{20}
                                  -h_{27}+h_{28}+O_b(1).             \tag{15}
 \end{split}
\]
Indeed on each of the nine cyclic basis words in [NINE §2](NINE.md)
the two displayed combinations return respectively
$0,0,0,2,2,2,2,1,1$. On $T$ they both vanish. These are exactly the
linear weights of the counts in that section for the number of
quarter turns, namely
\[
                 (0,0,0,2,2,2,1,1,1).
\]
An $A$ is preceded by $A,C,B$ up to the ends, and a $D$ begins one
of $DB,DCB,DCC$. The cyclic count matrix is invertible. Hence (2)
of [NINE](NINE.md) proves both identities up to bounded end errors
on each run. Standard interiors have no such short scores. In a
finite pre-entry word the interpretation of the final 148 boundary
scores using the infinite extension also costs only a bounded error.
This proves (15), and shows that phase ambiguities only affect these
bounds by a constant.

By (9) the number of words with $K$ outside $[c a_n,C a_n]$, for
$c$ small and $C$ large, is at most
$\lambda^n\exp(c_1 F_n/2)$ where $c_1>0$ is the constant from the
lower bound. The factors $n+1$ and 104 can be absorbed by reducing
the positive gap. This proves (3) by (15). It also proves the analogous
assertion on pre-entry words, with any rule choosing an allowed extension,
and on $\mathcal F_b$ with $K$ itself.

For (4), fix a large constant $k_b$ and suppose $k_b\le k\le\sqrt n$.
It is enough to count profiles with $K\le k+O_b(1)$ for an upper
bound, and construct examples with $K\le k-O_b(1)$ for a lower bound.
If $d<b$ the estimate in [NINE §5](NINE.md) now gives
$O_b(n^{d+3} k^6)$ profiles. When $d=b$ distinguish the chronological
first finite length $l$. By (4) of [NINE](NINE.md) the resulting bound is
\[
      O_b\!\left(n^{b+2}\sum_{l=149}^{n+148}
                  \min\{k,1+n/l\}^6\right)
                   =O_b(n^{b+3} k^5),                              \tag{16}
\]
splitting at $n/k$.

For the matching constructions use the two spirals of
[NINE §§6–7](NINE.md). In both cases set each of the
six multiplicities in $[q_0,2q_0]$ at multiples of four, where
$q_0=\lfloor c_0 k\rfloor$ and $c_0>0$ is small. The specified turns
contribute at most $24q_0$, and by the token score identity the
difference between their contribution and $\tau$ is $O_b(1)$.
Take $k_b$ large enough that these choices yield $\gg_b k^6$
multiplicity lists with $\tau\le k$. If $d=b$ choose the initial
exponent $n_1$ freely in $[c_0 n/k,2c_0 n/k]$. Then the prescribed
spirals cost $O(q_0(n_1+q_0))=O(c_0^2 n)$ bits, their required clearance
is $O(n_1+q_0)$, and the initial standard part costs $O(c_0 n/k)$.
If $d<b$ omit the initial standard part as in [NINE §7.2](NINE.md)
and keep the fixed geometric value 16 for $n_1$. The same estimates
on the cost hold up to smaller-order terms.

In either case take the three free exponents for the axial word,
$B$ and $BC$, and the remaining $d-1$ or $d$ long standard exponents
in small intervals of linear length. Fill the positive linear
remainder by $C$, using the initial deletion and one residue of the
$B$ exponent modulo 14. As in [NINE §6.4](NINE.md) the margin holds
and the number of parameter lists per profile stays bounded.
The cases give respectively
\[
        \gg_b k^6(n/k)n^{b+2}\quad(d=b),\qquad
        \gg_b k^6 n^{d+3}\quad(d<b).
\]
Division by the total counts of [NINE §7.2](NINE.md) proves (4).

The finite equalities in (15), the local bends and the clock increments
can be verified with `python -B growth.py`. The estimates (1)–(4) are
consequences of the arguments above.

## 7. Local estimates in the turn variable

Both far sides of the typical turn scale admit estimates in bands of
bounded width. Let $Z_n(k)$ count entire readings at $E=n$ in a fixed
stratum $(b,d)$, $b\ge1$, with
$k\le\tau\le k+C_*$, for a sufficiently large fixed $C_*=C_*(b)$.
The same estimates apply to words in $\mathcal F_b$, $b\ge0$, when
using $K$ instead of $\tau$. With positive constants independent of
$n,k$ there are uniform bounds
\[
 \log Z_n(k)-n\log\lambda=
 \begin{cases}
    \Theta_b(k\log n) & 1\le k\le c_1 a_n,\\
    -\Theta_b(k^4/n)  & C_1 a_n\le k\le c_2\sqrt n .
 \end{cases}                                                         \tag{17}
\]
Here $c_1,c_2$ can be small and $C_1$ large. The same first line holds
for counts with $\tau\le k+C_*$, and the same second line for
$\tau\ge k$, with the analogous statement for $K$.

For the upper bounds sum (9) over the allowed range, using (15) if
necessary. For the lower bounds use §5 with its number of arms replaced
by a multiple of four $j=k+O_b(1)$ chosen just above $k$.
The weighted token turn count in the construction is exactly $j$.
The observed $\tau$ differs by $O_b(1)$ by the same local identity as
in (15), applied directly to its prescribed token run. For $\mathcal F_b$
take the construction without the external pieces. Its initial and final
149-windows are in the $C$ cycle within $H$, so its entire graph path
is in $H$, and the parsed $K$ agrees up to bounded ends. Thus $C_*$
can be chosen uniformly to allow such a $j$.

Set $w=\lfloor n/(1000j^2)\rfloor$ and now take
\[
                  s=\epsilon\min\{w,\sqrt{jw}\}.
\]
All the steering and clearance conditions in §5 hold as long as $w$
and $s$ exceed fixed constants. This follows by reducing $c_2$.
Every arm length exceeds $s^2$. The same argument gives at least $cs$
durations per arm and a normalized lower bound
\[
                    (cs)^j\exp(-Cj^2w/s^2-C_b(j+1)).                 \tag{18}
\]
For $j\le c_1 a_n+O_b(1)$ we have $\log s\gg\log n$ and
$j^2w/s^2=O(j+j^4/n)$. Decrease $c_1$ to get the first line of (17).
For $j\ge C_1 a_n$ we have $j^2w/s^2=O(j^4/n)$ and $s$ is bounded
below, giving the second line. The two cumulative assertions follow
since the same constructions occupy the indicated bands.

## 8. Frequencies in uniform readings

Let $\nu_*$ be the stationary renewal law of [DYNAMICS §3](DYNAMICS.md).
For any fixed finite binary word $v$, let $\operatorname{freq}_n(v)$
be its number of fully contained occurrences divided by $n$.
On each of the uniform finite-word or entire-reading ensembles in (1),
and on any largest profile fiber there, the following estimates hold
outside an event of probability $\le\exp(-c_b F_n)$ for large $n$.
\[
 \begin{split}
    &\text{bit length outside the straight }B,C\text{ arms}
                                                   = O_b(F_n),\\
    &\operatorname{freq}_n(v)=\nu_*[v]
                      +O_{b,v}\big(\sqrt{F_n/n}\big),\\
    &\frac{\#B}{\#B+\#C}=p+O_b\big(\sqrt{F_n/n}\big).
 \end{split}                                                         \tag{19}
\]
For entire readings use their first $n$ bits. Here
$\sqrt{F_n/n}=n^{-1/3}(\log n)^{2/3}$.

By (9) we may restrict to $K\le C_b a_n$ at the stated cost.
There are then at most $\exp(C'_b F_n)$ records in §3.
For the first assertion, choices with at least $L$ bits outside the
straight runs have at most $\lambda^{n-L}$ possible straight arrays per
record, by their Bernoulli weights. Use $L=C''_b F_n$ with $C''_b$ large.
All the ensembles in question have at least $\lambda^n$ elements for
large $n$, even after a polynomial loss in the lower bound (14).

For a fixed record before enforcing compatibility, concatenate the
straight arrays. This is an independent $p,q$ sample of some specified
number $m$ of tokens. For its random bit length $J$ and number of
internal occurrences $H_v$ we have
\[
                 \mathbb E[H_v-\nu_*[v]J]=O_v(1).
\]
Indeed, if the array were continued independently, the expected number
of $v$ starts in one token would be $(18p+28q)\nu_*[v]$. This follows
by summing over the two kinds of token and their offsets, with the
stationary edge weights of [DYNAMICS §3.1](DYNAMICS.md). Truncation
loses at most $|v|-1$ starts. Changing any one token changes
$H_v-\nu_*[v]J$ by at most a constant depending on $v$, since all
occurrences away from the changed block and its two boundaries survive.

For completeness, if a function of $m$ independent variables changes
by at most $D$ on altering one variable, successively revealing them
gives a conditional-expectation martingale with increments in
$[-D,D]$ and conditional mean zero. By convexity each conditional
exponential moment at parameter $u$ is at most
$\cosh(uD)\le\exp(u^2D^2/2)$. Multiplying these bounds and optimizing
in $u$ gives tail probability $2\exp(-t^2/(2mD^2))$ for absolute
deviation at least $t$. Apply this to $H_v-\nu_*[v]J$ and to
$\#B-pm$, with $t=C_{b,v}\sqrt{nF_n}$. As in §3, each compatible
array weighs at least $\lambda^{-n}$. Thus a large enough $C_{b,v}$
absorbs the record count without conditioning the sample. Restoring the
omitted pieces changes $H_v$ by at most $O_{b,v}(F_n)$ and replaces $J$
by $n$ up to $O_b(F_n)$. In particular $m\gg n$. This proves (19).
The same estimates hold for any fixed finite list of patterns.

## 9. Sparse inversion and a joint profile estimate

The following table uses only coefficients $1,-1$. It holds up to
$O_b(1)$ in each row on the pre-entry strata. Here $\#T$ counts
complete 24-bit axial laps.

| Quantity | Histogram expression | Quantity | Histogram expression |
|---|---|---|---|
| $\#B$ | $h_9$ | $\#D$ | $h_{54}$ |
| $\#C$ | $h_{18}-h_{12}+h_{54}$ | $\#A$ | $h_{20}-h_{21}+h_{28}-h_{35}$ |
| $\#CB$ | $h_{39}-h_{40}+h_{46}-h_{47}$ | $\#T$ | $h_{27}-h_{28}$ |
| $\#DB$ | $h_{11}-h_9$ | $\#AA$ | $h_{28}-h_{35}$ |
| $\#DCB$ | $h_{46}-h_{47}$ | $\#CA$ | $h_{47}-h_{54}$ |
| $\#DCC$ | $h_{41}-h_{46}$ | $\#BA$ | $h_{40}-h_{41}$ |

One can verify the table either by evaluating the combinations on
the cyclic basis in [NINE §2](NINE.md) or by checking the 253 edges
directly. The supplied [checker](growth.py) does the latter by
subtracting each direct count from its histogram expression and
integrating the residual along the finite graph from $BBBB$.
The resulting integer vertex functions for these twelve identities
all have absolute value at most 1. They telescope on every path.
The last four tokens and the boundedly many exterior seams have only
bounded effects, and one complete cyclic $T$ contributes exactly the
column of axial indicators.

Put $\sigma=h_{27}-h_{28}$. Under the uniform profile distribution
used in (4), for $k_b\le k\le\sqrt n$ and $t_b\le t\le n$,
\[
       \Pr\{\tau\le k,\ \sigma\le t\}\asymp_b
            \frac{t}{n}
            \begin{cases}
             (k/\sqrt n)^6 & d<b,\\
             (k/\sqrt n)^5 & d=b .
            \end{cases}                                               \tag{20}
\]
For the upper bound in §6 fix the $T$ count at $O_b(1+t)$ possibilities
and omit the choice of the single-token $C$ count. Indeed the total
bit length gives this count up to $O_b(1)$ once $B,A,D$, the axial
count and the long standard lengths are fixed. This replaces one factor
$n$ by $t$. For the matching lower bound vary the axial exponent in
a small interval $[\gamma t,2\gamma t]$ instead of one of linear
length, with $\gamma>0$ small and $t_b$ large. This loses exactly the
same factor and all previous clearances and congruences still hold.
This proves (20). In particular the axial time can also distinguish
the two probability laws by (19).

### 9.1 Conditioning on the shortest long standard interval

When $d=b$, impose the additional equality $L=l$ for the shortest long
standard interval $L$. For some $c_b>0$ and all
$149\le l\le c_b n$, with $k,t$ as above, the number of complete
profiles under these three restrictions is
\[
   \boxed{\displaystyle
       \asymp_b\ n^{b+1}t\,\min\{k,n/l\}^{6}.}                        \tag{21}
\]
The upper bound holds through $l=n+148$. Indeed fix one length at $l$,
use that the chronologically first length is at least $l$, and apply
the proof of (20). There are $O_b(n^{b-1})$ remaining length lists,
$O_b(n^2 t)$ choices of straight and axial data, and
$O_b(\min\{k,n/l\}^6)$ turning data.

For the lower bound use [NINE §7.1](NINE.md) with
$q_0=\lfloor c_0\min\{k,n/l\}\rfloor$. This chooses the first length
exactly $l$ by a deletion of at most 103 letters and uses $S$ or
$S'=11$ to handle parity. Since the axial exponent may now be short,
make one change to the final straight part. In the notation of (5)
of [NINE](NINE.md), replace
\[
     C^c B^j C^{16}(BC)^f C^{16}
                   \quad\text{by}\quad
     C^{c_0'} B^j C^{16}(BC)^f C^c,\qquad
               c_0'=\left\lceil(2Y_m+256)/4\right\rceil .
\]
Here $j$ denotes the free $B$ exponent. The final $c$ is the filling
variable. This puts the large reserve of northbound travel **after**
the free sideways drift. The revised $CB$ count of this part is still
$1+f$, and $c_0'$ is determined by the turn counts and first exponent.
The same bounded ambiguity proof therefore applies.

For clarity, choose the later standard exponents in sufficiently small
positive intervals of length proportional to $n$, the axial exponent
in $[\gamma t,2\gamma t]$, and $j,f$ in small positive linear intervals.
Take $c_0$ small, then $c_b$ small and $k_b,t_b$ large. As in
[NINE §7.1](NINE.md) the two spirals cost $O(q_0(l+q_0))$ bits,
and $X_{m+1},Y_m=O(l+q_0)$. All choices can thus be made with a
remaining positive linear length for $28c$ and the extra margin
\[
                      4c\ge 2X_{m+1}+j+f+512 .
\]
Indeed by decreasing the small constants the right side can be made
an arbitrarily small positive fraction of $n$ for large $n$, whereas
a fixed positive fraction remains for $28c$. The usual class of $j$
modulo 14 enforces the exact length.

For $S$ this only increases the outward clearance. For $S'$ the axis
goes west from near the end of $C^c$, then the final $W,P$ steps go
southwest. The vertical column $C^c$ is met only near the tested join,
since the axial part moves west and the later steps move still farther
west. All earlier reads have horizontal coordinate at least
$-X_{m+1}-32$ and lie at most a constant above the height
at the start of $C^c$. Starting at horizontal coordinate
$X_{m+1}+j+f+O(1)$ near the top, the southwest part loses at most
one unit of height per unit of westward progress, up to a fixed error
of less than 64 by the displacement and range table for $S'$.
Consequently it is west of the whole earlier path before it can descend
to its upper height. This proves the required clearance even at the
smallest allowed axial exponent.

The six multiplicities give $\gg_b\min\{k,n/l\}^6$ choices, the
remaining exponents give $\gg_b n^{b+1}t$, and both observed bounds
on $\tau,\sigma$ follow by the sparse table for the constructed runs,
with bounded end errors. This proves (21).
