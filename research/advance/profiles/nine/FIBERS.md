# How many large resource classes fit in one profile?

Fix $b\ge1$ and $0\le d\le b$. We count entire readings at exact
$N_9=b$, first entry $E=n$ and exactly $d$ finite standard intervals
of length at least 149. Each reading is equivalent to its unique
minimal initial black seed for the prescribed starting pose.
Use the six integers from [BOX](BOX.md),
\[
                         z=(m,v,x_-,x_+,y_-,y_+).
\]
Here $m$ is the number of black first visits over the entire reading,
$v$ counts distinct sites read before entry, and the last four
coordinates are the signed extrema of the minimal seed.

Write $\lambda^{-18}+\lambda^{-28}=1$, $\lambda>1$ and
\[
           F_n=n^{1/3}(\log n)^{4/3},\qquad
           R_n(t)=\min\{n,F_n+t\}.
\]
For each complete profile $\pi=(N_r)_{r\ge1}$ write $a_n(\pi,z)$ for
the number of different minimal seeds realizing it with statistics $z$.

**Theorem.** Uniformly for all real $t\ge0$ and all sufficiently
large $n$,
\[
 \boxed{\displaystyle
     \max_{\pi}\#\{z:a_n(\pi,z)\ge\lambda^n e^{-t}\}
                           \asymp_b n^4 R_n(t)^2.}                   \tag{1}
\]
In particular the order at threshold $\lambda^n$ is
$n^{14/3}(\log n)^{8/3}$. There is even a constant $c_b>0$ such that
(1) holds with $\lambda^n\exp(c_b F_n-t)$ in place of the threshold.

The orders for $(m,v)$ alone and for $(m,v,\text{radius})$ are
respectively $R_n(t)^2$ and $nR_n(t)^2$, with radius taken in maximum
norm. More generally, retaining any $i$ of the first two coordinates
and any $j$ of the last four gives order $R_n(t)^i n^j$.
The lower examples can all be required, for any **fixed** $r\ge149$,
to have a common multiset of length $r$ words starting before entry
and the same entire standard tail. In that version constants and entry
thresholds may also depend on $r$.

The proof combines two local contacts, a high-entropy spiral and a
final family of four movable left bends. The four bend positions give
the four extremal coordinates independently on the linear scale.
The two contact lengths operate on the smaller scale $R_n(t)$.

## 1. An exponentially weighted upper estimate

From the profile put $h_i=N_{i+1}-N_i$ and set
\[
 B_\pi=h_9,\qquad C_\pi=h_{18}-h_{12}+h_{54},\qquad
 \Delta(\pi,z)=|m-2B_\pi-5C_\pi|+|v-10B_\pi-14C_\pi|.
\]
There are positive constants $c,C_b$ such that
\[
            \sum_{\pi,z}a_n(\pi,z)e^{c\Delta(\pi,z)}
                         \le \lambda^n\exp(C_b F_n).                \tag{2}
\]
Indeed the sparse identities of [GROWTH §9](GROWTH.md) recover the
straight token counts with error $O_b(1)$. In the notation of
[MASS §2](MASS.md),
\[
                  \Delta\le C_b(K+1)+2L_0+C H_*.
\]
Use the same records and independent probabilities
$p=\lambda^{-18},q=\lambda^{-28}$ as there. The inverse trial
probability of a compatible assignment is at most $\lambda^{n-L_0}$,
since $L_0$ is the total length of the $T,W$ periods. Take $2c<\log\lambda$
to absorb this term and take $c$ small enough to apply the contact
moment (7) of [MASS](MASS.md) with Cauchy–Schwarz. The exponential
penalty $\exp(-c_bK^4/n)$ survives with a smaller positive constant.
Summing over the $(n+1)^{O_b(K+1)}$ records and then over $K$ proves
(2), including the factor at most 104 for the terminal phase.

Every class above the threshold in (1) therefore satisfies
$\Delta\ll_b F_n+t$. There are only $O_b(R_n(t)^2)$ possible integer
pairs $(m,v)$ at that profile, and the coordinate extrema are $O(n)$
by [BOX](BOX.md). This proves the upper bound. For a projection,
sum (2) over the omitted coordinates, retaining only the relevant terms
in $\Delta$.

## 2. Four movable bends on a long straight word

Take a large even bit length $L\asymp n$ and a complete word $V$ on
$B,C$ of that length. Write $M$ for its token count,
$\alpha=p,\ \beta=4-p$, $\ell=18p+28q$, $T=L/(12\ell)$.
Let $P(j)$ count $B$ among the first $j$ tokens and
$Q(j)=4j-P(j)$. The northbound displacement at token boundary $j$
is exactly $(P(j),Q(j))$.

Fix a small absolute $\eta>0$ and an integer $s_0\ge\max\{128,r\}$.
At least $c_r\lambda^L$ words $V$ have both properties below.

* For all $j\le M$, $|P(j)-pj|\le\eta T$. In particular
  $M=12T+O(\eta T)$ by $L=28M-10P(M)$.
* In each of the four token-index intervals of radius $\eta T$
  about $T,3T,6T,10T$ there are at least $c_r T$ cuts with at least
  $s_0$ consecutive copies of $C$ on each side.

For proof draw independent $B,C$ tokens with probabilities $p,q$.
The probability of hitting bit length $L$ is bounded below by a
positive constant by [DYNAMICS §2](DYNAMICS.md), with probability
$\lambda^{-L}$ for each such prefix. Until $\lceil 20T\rceil$
tokens the probability of a deviation above $\eta T$ is $O_\eta(1/T)$
by the first-crossing second-moment estimate of [GROWTH §4](GROWTH.md).
A word hitting $L$ has $M\le L/18<20T$. In each cut interval take
a fixed positive fraction of possible centers with disjoint tests
of the $2s_0$ adjacent tokens. Each succeeds with fixed probability
$q^{2s_0}>0$. By Chebyshev, failure to reach half their expected
number has probability $O_{r,\eta}(1/T)$. For large $L$, on the
deviation bound all these tests are inside the prefix hitting $L$.
Subtract the exceptional probabilities to obtain the assertion.

Choose one cut $j_i$ in each of the four intervals in increasing
order. Insert the same word $G=BBBCAB$ from [NINE §6](NINE.md) at
each cut. This adds 460 bits. The four bends are identifiable from
their $A$ letters, since the old word has no $A$. There are
$\gg_r n^4$ choices per word. Each insertion changes the complete
internal $r$-word multiset by the same signed vector, since only the
$s_0$-buffers and the fixed $G$ can be seen there.

### 2.1 Geometry of the five arms

In the frame of the initial northbound arm the five directions are
north, west, south, east, north. The nominal numbers of tokens,
divided by $T$, are $1,2,3,4,2$. In the similarity coordinates of
[GROWTH §5](GROWTH.md), sending $(\alpha,\beta)$ to $(0,1)$, the
successive ideal vertices divided by $T$ are
\[
         (0,0),\quad(0,1),\quad(-2,1),\quad(-2,-2),\quad(2,-2),
                           \quad(2,0).
\]
The actual paths stay within $O(\eta T+1)$ of these sides before
division, by the prefix bounds, the four cut tolerances and the fixed
bend displacements. Thus for small enough $\eta$ nonincident arms
have disjoint footprints. Incident contacts are exactly those allowed
by the straight and corner tests in [GROWTH §5.2](GROWTH.md).

For the signed coordinate extrema use the **original** Cartesian frame
of the first arm. In units of $T$ the five ideal vertices after its
start are
\[
 \begin{array}{c|rr}
    &x&y\\\hline
  1&\alpha&\beta\\
  2&\alpha-2\beta&\beta+2\alpha\\
  3&-8&2\alpha-2\beta\\
  4&2\beta-2\alpha&-8\\
  5&2\beta&-2\alpha .
 \end{array}
\]
They give strictly separated extrema. The maximum $y$ is at vertex
2, the minimum $x$ at 3, the minimum $y$ at 4 and the maximum $x$
at 5. The same choices hold under the small relative errors above.
Both true coordinates are monotone along each straight arm. Each
extremum thus agrees to $O_b(1)$ with its **actual** endpoint value,
for essential black sites as well as for the positions. Indeed nearby
isolated straight tokens have black first visits, and the bend
footprints are bounded.

The endpoint at vertex 5 has $x+y=(2\beta-2\alpha)T$ in the ideal
model, strictly greater than the maximum $4T$ through the first four
arms. On the fifth arm height is nondecreasing. Therefore the
standard ending $C^{16}$ followed by (5) of [BOX](BOX.md) is safe
even though the fifth arm is lower than the top of the rectangle.
The final $W$ periods preserve $x+y$, the intervening $P$ words
increase it, and all deviations within a period are bounded.
The last arm itself is handled by height and the local seam check.

These assertions remain valid in the presence of an earlier path
contained in a sufficiently small fixed multiple of $T$ about the
start, provided the first northbound arm continues straight above
that path, with only the tested local contacts. This is how the
prefixes of §3 will enter.

### 2.2 One word gives order $n^4$ different extremal vectors

We need bounded ambiguity at the lattice scale, which does not follow
from an $O(\eta T)$ approximation. Write $P_i=P(j_i),Q_i=Q(j_i)$.
Ignore a bounded displacement from each bend. Put $X_i,Y_i$ for the
resulting exact endpoint coordinates of the five straight arms.
The four relevant quantities are
\[
 \begin{array}{rl}
         Y_2 &= Q_1-P_1+P_2,\\
         X_3 &= 4j_1-(Q_2-P_2)-P_3,\\
     Y_4-Y_2 &= Q_2-(Q_3-P_3)-P_4,\\
     X_5-X_3 &= -Q_3+(Q_4-P_4)+P(M).
 \end{array}                                                         \tag{3}
\]
These follow by adding the exact displacements in the five frames.

For two lists of cuts in the **same** word let
$p_i=(P(j_i)-P(j_i'))/(j_i-j_i')$ when the denominator is nonzero,
and set $p_i=0$ otherwise. Put $a_i=4-2p_i$ and $q_i=4-p_i$.
Then $0\le p_i\le1$, $a_i\ge2$. The differences in (3) are the
following matrix times the differences of cut positions.
\[
               \begin{pmatrix}
                 a_1&p_2&0&0\\
                 4&-a_2&-p_3&0\\
                 0&q_2&-a_3&-p_4\\
                 0&0&-q_3&a_4
               \end{pmatrix}.                                      \tag{4}
\]
Its leading principal determinants are
\[
 D_1=a_1,\quad D_2=-a_2D_1-4p_2,\quad
 D_3=-a_3D_2+p_3 q_2D_1,\quad D_4=a_4D_3-p_4 q_3D_2.
\]
In particular $D_4\ge16$, and all entries are bounded. Its inverse is
uniformly bounded. Equality of the four signed extrema implies bounded
differences of (3) by §2.1, hence only boundedly many integer cut lists.
This proves the claim for each fixed word and incoming frame.

## 3. A prefix supplying the two contact lengths

Use the word (4) of [BOX](BOX.md) **up to** its final free word $V$,
omitting that $V$ and the following $C^{16}$ for now. Keep its optional
$W^{16}J$, and use the same prescribed initial deletion $s$. Call the
result $P_0$. Take
\[
                   N=\lfloor\delta R_n(t)\rfloor
\]
for a sufficiently small fixed $\delta>0$, and keep $a,h,k,t$ in the
notation of [BOX](BOX.md) fixed at any eligible choices. The letter
$t$ there is a token exponent independent of the threshold parameter.
Let the two contact lengths $f,q$ there vary independently in
$[N/4,N/3]$. Thus there are $\gg N^2$ pairs. In this section $q$
as a contact length is distinct from the probability $1-p$.

The length of $P_0$ is $1412N+O_b(1)$, independent of $f,q$.
Its footprint fits within $C_b N$ of its endpoint. The final
northbound run continues above all earlier parts, with a positive
linear margin in $N$ outside the final straight runs. In a fixed
outside continuation starting by further northbound straight tokens
and avoiding all other contacts with $P_0$, its two resource
contributions are fixed up to the terms
\[
                         -f-2q+O_b(1),\qquad
                         -3f-2q+O_b(1),                              \tag{5}
\]
respectively, by (9) of [BOX](BOX.md). This matrix has determinant
$-4$. The interior $r$-word multiset and both $r$-letter ends of
$P_0$ are independent of these choices, for large $n$. The only
variable powers have constant total exponents by token type and
are eventually longer than $r$.

### 3.1 When $t\ge F_n$

Attach the five arms of §2 directly to $P_0$, then $C^{16}$ and the
terminal words (5) of [BOX](BOX.md). Choose the initial deletion by
parity, so $L$ is the exact remaining even bit length in (6) of
[BOX](BOX.md) after deducting the four bends. The footprint of the
prefix occupies at most a small fixed multiple of $T$ by taking
$\delta$ small. Here $L=n-1412N-O_b(1)\asymp n$.
The number of possible $V$ before choosing the cuts is at least
\[
                       c_r\lambda^{n-1412N-O_b(1)}.
\]
Since $N\le2\delta t$, this is at least $\lambda^n e^{-t/4}$ for
large $n$ and sufficiently small $\delta$.

### 3.2 When $0\le t<F_n$

Here we need the positive correction to the entropy. Insert between
$P_0$ and the five arms the $k_0$-bend spiral and its straight exit
from [GROWTH §5](GROWTH.md), ending just before that construction's
free filling word. Write $P_1$ for this inserted piece. Use
$k_0=4\lfloor\delta_0(n\log n)^{1/3}/4\rfloor$ and
$w=\lfloor n/(1000k_0^2)\rfloor$ as there. The two small constants
are chosen first $\delta_0$, then $\delta$.

To leave room for $P_0$ in this spiral, add the same
$\Delta_0=C_0 N$ to the ideal lengths of all sides from side 3
onward. Use the similarity coordinates of [GROWTH §5](GROWTH.md).
The top and left extrema of the original ideal spiral are unchanged.
The bottom moves downward and the right side moves rightward by
$\Delta_0$. This follows immediately by summing each group of four
steps. The first new horizontal bottom side is at
$-2w-\Delta_0$ and the first return to a northbound side is at
$x=2w+\Delta_0$. Taking $C_0$ large compared with the absolute
footprint constant of $P_0$ in this frame keeps all those sides
clear of the prefix. The upper and left sides are already distant,
since $N=O(F_n)=o(k_0w)$. The first side goes north from the terminal
straight run of $P_0$. Thus the same tube proof applies. Each duration
is still in $[k_0w/2,3k_0w]$ for large $n$, so all confinement and
weight estimates in that proof are uniform. The exit finishes well
above the earlier path. The combined prefix has diameter $O(k_0w)=o(n)$
and fits into the required small fraction of $T$.

The proof of (14) in [GROWTH](GROWTH.md), **before** appending a
filling word, gives
\[
                 \sum_{P_1}\lambda^{-|P_1|}\ge\exp(c_1 F_n).
\]
Indeed the $k_0$ duration factors and confinement probabilities occur
before the filling word, and the fixed buffers and bends cost only
$\exp(-O(k_0))$. The piece is uniquely parsed by the $A$ locations
and the fixed-size exit. Its bit length is even and below $n/2$.
Choose a single length $l$ retaining at least $1/(n+1)$ of this weight.
The choices of $P_1$ are independent of $f,q$ by the uniform prefix
clearance. The remaining even length for $V$ is now
$L=n-1412N-l-O_b(1)\asymp n$, with deletion prescribed by parity.
Consequently the number of pairs $(P_1,V)$ before choosing the cuts
is at least
\[
                 \frac{c_r}{n+1}\lambda^{n-1412N-O_b(1)}\exp(c_1 F_n).
\]
This exceeds $\lambda^n\exp(c_1 F_n/2)$ for large $n$ after reducing
$\delta$, since $N\le2\delta F_n$.

## 4. A single class of bulk words

In §3.1 let $P_1$ be empty. In either case take the pairs $(P_1,V)$
and group them by the following data.

* the internal $r$-word multisets and the first and last $r$ bits of
  each of the two words, using empty data for the empty word,
* the isolated distinct-site count and black first-visit count of
  $P_1$, and the total token counts of $B,C$ in $V$.

There are at most $(n+1)^{O_r(1)}$ groups. Fix one of largest
cardinality $D$. For a positive constant $c_2$ the bounds of §3
give
\[
                  D\ge
           \begin{cases}
            \lambda^n\exp(c_2 F_n)&0\le t<F_n,\\
            \lambda^n\exp(-t/2)&t\ge F_n
           \end{cases}                                               \tag{6}
\]
eventually. Polynomial division is harmless in both cases.

For every member of this group use all the $f,q$ pairs and all the
permitted cut lists. The common buffers at those cuts, the group
data and §3 show that the $r$-word multiset, including starts near
the terminal cut, is fixed. The only longer standard intervals are
the fixed exterior ones of [BOX](BOX.md). The axial and terminal
joints are unchanged. Hence the readings have one common full
profile, with the exact $b,d,n$ and fixed terminal phase.
All are physical and need only finite seeds by §§2 and 3.

Every choice gives a distinct reading. Undo the fixed deletion
and parse the initial part by the argument of [BOX §5](BOX.md).
Its total length is known. The length of $P_1$ is fixed as well.
In the remaining five-arm word the four $A$ letters identify the four
$G$ insertions. Removing them recovers $V$ and the four original cut
positions.

For this entire group the $m,v$ values are fixed centers plus (5).
Indeed the core contributions were included in the group data, and
inserting four bends into an isolated $B,C$ word changes its resources
by bounded amounts only, by the straight and incident checks. Hence
there are $O_b(N^2)$ possible pairs $(m,v)$ and $O_b(n^4N^2)$ possible
six-tuples altogether.

For each **fixed** pair $(P_1,V)$ the number of lists producing any
one given six-tuple is $O_b(1)$. First invert (5) up to bounded
ambiguity. Once $f,q$ are chosen the incoming frame for the five
arms is fixed, and §2.2 gives the bounded ambiguity of the cuts.
On the other hand each pair of words gives $\gg_{b,r}n^4N^2$
different choices of parameters and cuts.

Summing over the $D$ pairs of words, there are $\gg_{b,r} Dn^4N^2$
readings on $O_b(n^4N^2)$ tuples, with at most $O_b(D)$ per tuple.
Thus $\gg_{b,r}n^4N^2$ tuples each have $\gg_{b,r}D$ realizations.
By (6) this implies even the increased threshold in (1) for a sufficiently
small positive $c_b$. The projection statements follow by dividing by
the upper bounds on the numbers of omitted coordinates within this
group. For the radius, at most $O(n^3)$ signed bounding boxes can
have a given maximum absolute coordinate. This proves the theorem.

## Checks

Run `python -B fibers.py` for a replay of the five-arm construction,
the fixed-window assertion on explicit words and the finite algebra
in (3)–(4). The asymptotic bounds are proved above.

