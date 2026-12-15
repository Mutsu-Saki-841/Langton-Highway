# Physical nine-letter languages and entropy

We use the words, bit convention and geometric checks of
[NINE](NINE.md). Lower-case $b$ denotes a nonnegative defect budget.
Upper-case $B$ is the length-18 block throughout this note.
All logarithms are natural.

Let $\mathcal F_b$ consist of physically readable finite binary words
with at most $b$ internal bad nine-starts. Let $X_b$ be the two-sided
shift of sequences all of whose factors lie in $\mathcal F_b$.
Here the initial background is unrestricted. Equivalently the sequence
is physically readable in both time directions. At each site prescribe
the bit of the first nonnegative read, or the complement of the last
negative read if there is no later read. Alternation gives precisely
the desired configuration at time zero.

Let $X_H\subset X_0$ consist of sequences whose length-149 windows all
belong to the component $H$ in [NINE §1](NINE.md). Let $Y$ consist
of bi-infinite concatenations of $B,C$ with arbitrary phase. Write
$\mathcal L_n(X)$ for the length $n$ factors of a shift $X$.
Finally let $\mathcal E_b$ be the language of finite **pre-entry**
words $w[0:E]$ over finite seeds with finite $E$ and **exactly**
$N_9=b$. Here one counts readings, ignoring how many seeds realize them.

The main conclusions are as follows.

* Every word of $X_H$ has at most two quarter turns in total, counting
  $A$ once and $D$ twice. This is sharp.
* For $\lambda>1$ determined by $\lambda^{-18}+\lambda^{-28}=1$,
  \[
       |\mathcal L_n(X_H)|\asymp n^2\lambda^n.
  \]
  The exponential growth rates of $\mathcal F_b$ and $X_b$ are also
  $\lambda$, as is that of $\mathcal E_b$ for $b\ge1$.
* Each $X_b$ has the same unique invariant probability of maximal
  entropy. It chooses a new $B$ or $C$ at each boundary with probabilities
  $\lambda^{-18},\lambda^{-28}$ and takes the stationary phase. It has
  period two. All periodic points can be counted exactly.
* Neither $X_H$ nor $X_b$ is sofic. The languages $\mathcal F_b$ and
  $\mathcal E_b$ (the latter for $b\ge1$) are not context-free.
  [GRAMMAR](GRAMMAR.md) strengthens this to non-context-freeness of
  both two-sided factor languages, using only a single reversal.
  [STREAM](STREAM.md) codes set disjointness on the two sides of
  such a reversal, giving an $\Omega(n/p)$ randomized space lower
  bound for $p$ passes.

The shift statements concern arbitrary backgrounds. In particular
invariant measures here are not required to arise from finite black
seeds. For finite seeds, the pre-entry assertion is a separate construction.

## 1. Unique tokenization and turns

The four letters $A,B,C,D$ are prefix-free as binary words. On each
of their sixteen possible joins, a marker $M$ starting in the first
letter occurs precisely as its suffix of length eight. Hence in $X_H$
the token boundaries are intrinsic. Indeed there are markers in each
direction by the 45-letter gap bound of [NINE §1](NINE.md). Parse
forward from any one of them. No later boundary can be skipped or added.
The physical $B,C$ words form a single subsystem, since arbitrary
concatenations pass both tests by the triple and height check of
[NINE §6](NINE.md). Along these concatenations the marker gaps are
18 and 28. In $T^\infty$ there is no marker. In $W^\infty$ the cyclic
gaps are $28,15,61$.

The periodic $B$ and $C$ sequences are therefore in $X_H$ by the graph
enumeration. So is every bi-infinite $B,C$ concatenation. For example
one can extend any finite whole-token substring on the left and right
by constant $C$ tails. The graph path is then from $H$ to $H$, and must
stay in that component. The same argument applies to any of the
physical nine-legal examples below with both tails in $Y$.

### 1.1 Uniform bounds on turns

Each finite $H$ stretch of $n$ bits has
$\#A+2\#D=O(\sqrt{n+1})$. Indeed use its simple interior anchor
polygon from [NINE §3.2](NINE.md). The total turning is
$\frac\pi2(\#A+2\#D)+O(1)$ and each endpoint bearing has variation
$O(\sqrt{n+1})$ by the shell argument of [NINE §4](NINE.md).
The same bound with constant depending on $b$ holds for the sum
in any word of $\mathcal F_b$. There are only $O_b(1)$ graph stretches.
Thus turn frequency vanishes uniformly on long windows, even when
the finite word admits no legal extension on one side.

For a whole sequence in $X_b$ the sum is in fact **bounded by a constant
depending only on $b$**, including at both unbounded ends. To see this,
use the same decomposition in both time directions. The component
graph is finite and acyclic after contraction. At most $141b$ vertices
are deleted. Hence there are $O_b(1)$ regular stretches and exceptional
positions globally, with a regular stretch at either infinite end.
The nonintersection proof of [NINE §3](NINE.md) is local in its
neighborhoods and takes four passes for each run separation, so applies
unchanged to two-sided runs. Alternatively apply it to larger finite
truncations, taking the artificial marks outside the region of interest.
Each end is proper, because a straight ray or a simple path with
distinct half-lattice vertices eventually leaves every fixed disk.
Consequently the concatenated polygon has only $O_b(1)$ intersecting
nonadjacent edge pairs in total.

Take a finite portion of this polygon. Extend at both ends to the
first hits of a common sufficiently large circle enclosing that portion.
Choose the radius to avoid vertices, tangencies, and crossing points.
The intervening arc is in the open disk except for its endpoints.
As in [NINE §4](NINE.md), generic perturbation of interior vertices
is allowed and adds no crossing between formerly disjoint closed edges.
From each endpoint all other points are in an open half-plane. The two
net changes of bearing therefore have magnitude less than $\pi$.
The secant argument bounds net turning by $2\pi$ plus $2\pi$ times
the crossing count. The telescoping angle formula then gives the
assertion on the entire sequence, since the original portion was arbitrary.

### 1.2 Sharp two-turn bound in the pure component

In $X_H$ the polygon is simple throughout. In particular no perturbation
is needed. By §1.1 the total $K=\#A+2\#D$ is finite. The ends consist
of $B,C$ rays. Rotate the incoming nominal heading to north and use
tangent angles measured counterclockwise from east. With
$\theta=\arctan(1/3)$ the incoming tangent is
$\alpha\in[\pi/2-\theta,\pi/2]$. The final nominal heading has increased
by $K\pi/2$, with deviation again between $-\theta$ and zero.
Use a large circle as above, cutting both ends in straight tokens and
including all turns. Total turning has absolute value below $2\pi$,
so $K\le4$.

Let $\phi$ be the argument of the chord from the first cut point to
the last, and $\beta$ a representative of the last tangent angle.
The simple-arc secant formula gives total turning as the sum of
the principal rotations from $\alpha$ to $\phi$ and from $\phi$
to $\beta$. Both are principal because of the two endpoint half-planes.

If $K=3$, the last ray has nominal heading east. The chord points
strictly northeast for all sufficiently large radii. Indeed relative
to the center, the initial endpoint of radius $R$ has horizontal
coordinate at most $O(1)$ and vertical coordinate at most
$-3R/\sqrt{10}+O(1)$. The final endpoint has horizontal coordinate
at least $3R/\sqrt{10}-O(1)$ and vertical coordinate at least
$-R/\sqrt{10}-O(1)$. These bounds follow from the two cones of angular
width $\theta$. Thus $0<\phi<\pi/2$ and one may take
$\beta\in[-\theta,0]$. Both rotations are the ordinary differences,
so net turning is $\beta-\alpha$, contradicting the lifted value
$\beta-\alpha+2\pi$.

If $K=4$ the outgoing ray points north within $\theta$, and the
chord has positive vertical component. Now $0<\phi<\pi$ and
$\beta\in[\pi/2-\theta,\pi/2]$. Again the ordinary differences
are principal, with the same contradiction. Therefore
\[
                        \boxed{K\le2.}
\]
For sharpness the words with a left-infinite $C$ run, one $D$ or
one $CAABB$, and a right-infinite $B$ run are physical by the
corner tests of [NINE §6](NINE.md). The incoming and outgoing rays
separate as they recede. In particular the positive whole-turn returns
searched for between two long axial arms cannot persist with both
arms extended to infinity.

## 2. Exponential growth and the polynomial factor in $X_H$

Let $r_n$ count complete concatenations of $B,C$ of total length $n$.
They are distinct since the initial bits of $B,C$ differ. With
$r_0=1$ and $r_j=0$ for $j<0$, we have
\[
         r_n=r_{n-18}+r_{n-28}\quad(n>0).
\]
The positive root $\lambda$ is between 1.031119645691 and
1.031119645692. Normalizing by $\lambda^n$ makes the recurrence a
convex combination. Thus $r_n\le\lambda^n$ always and
$r_n\gg\lambda^n$ for all sufficiently large even $n$. For the latter
start with 14 consecutive even indices beginning at 224, all positive
because $9,14$ are coprime. Odd lengths in the factor language are
obtained by appending one bit of a following token to even words.
Trimming incomplete tokens at the ends costs a bounded factor.

By §1.2 a pure two-sided $H$ factor has at most two exceptional tokens.
There are $O(n^2)$ choices of their positions, and each intervening
complete straight run costs at most $\lambda$ raised to its bit length.
Hence the upper bound $O(n^2\lambda^n)$.

For the lower bound let $R=BBBCAB$ in token notation. It has length
115, advances the anchor by 16, and turns left. Use the following finite
piece with constant $C$ tails on both sides.
\[
               U\, C^{16} R C^{16}\, V\, C^{16} R C^{16}\, Z.          \tag{10}
\]
Here $U,V,Z$ are arbitrary complete $B,C$ words. Take the total length
$n$ even. Independently choose the even lengths of $U,Z$ in
$[n/20,n/10]$, assigning the remaining length to $V$. The incoming
arm points north, the middle west, the last south. The middle moves
west by at least $|V|/7$. The initial part $U$ moves east by at most
$|U|/18$, and the last arm can only move farther west. Thus the
nonconsecutive arms are separated for large $n$. At the first corner
the incoming height and at the second corner the middle horizontal
coordinate separate each arm from the nonlocal part of its neighbor.
More explicitly, before the first bend the vertical coordinate is
at least 64 below that corner outside its last 16 copies of $C$.
The middle arm never decreases in height. Before the second bend it
stays east of that corner by at least 64 outside the same buffer.
The final arm never increases in horizontal coordinate. The corner
footprints are within 18 of their starting anchors. Thus possible
contacts are contained in the already tested constant $C$ neighborhoods.
This makes (10) physical and nine-legal with both tails. Its graph
path stays in $H$ by §1. There is no counting ambiguity. At the fixed
initial boundary the code is prefix-free, and the two occurrences
of $A$ locate the two displayed bends. The choices give
$\gg n^2\lambda^n$ words. The first bit of the terminal $C$ tail
handles odd $n$. This proves
\[
                |\mathcal L_n(X_H)|\asymp n^2\lambda^n .
\]

For arbitrary $X_b$ the global turn bound of §1.1 gives
$|\mathcal L_n(X_b)|\le (n+1)^{O_b(1)}\lambda^n$. Specify the
boundedly many cut points and types of straight stretches, turns
and exceptional pieces. Periodic stretches have boundedly many choices
per length. For $\mathcal F_b$ the same argument uses
$O_b(\sqrt{n+1})$ cut points. Thus
\[
 \log |\mathcal F_b\cap\{0,1\}^n|
      =n\log\lambda+O_b(\sqrt n\log(n+1)).
\]
The lower bounds follow from $Y$.

For $\mathcal E_b$, $b\ge1$, the same logarithmic estimate holds,
even if restricted to profiles with no finite standard length at least
149. Indeed each pre-entry word is in $\mathcal F_b$. For the lower
bound take
\[
            C^{16} U C^{16} S (T')^{16} I (WP)^{b-1} W^\infty,          \tag{11}
\]
where $U$ is any complete $B,C$ word. All seam checks, including
the finite-seed assertion, are those in [NINE §§6–7](NINE.md).
The tail starts at time
$1302+|U|+118(b-1)-7\mathbf1_{b>1}$. A possible deletion of the
first bit adjusts the entry parity. For each sufficiently large
entry this gives $\gg_b\lambda^n$ distinct pre-entry words. It also
gives the same growth rate for distinct whole readings at entry $n$,
since a pre-entry word has at most 104 choices of permanent phase.

The sharper estimate in [GROWTH](GROWTH.md) gives a positive
$\Theta_b(n^{1/3}(\log n)^{4/3})$ correction to $n\log\lambda$
in the logarithmic counts of $\mathcal F_b$ and $\mathcal E_b$,
including every nonempty fixed long-interval stratum in the latter.
There we also give a quantitative convergence estimate for
fixed-pattern frequencies under uniform sampling of finite readings.

## 3. Invariant measures and periodic points

For an invariant probability on $X_b$, the probability of a bad
nine-start is zero by averaging over arbitrarily many starts.
More generally, the probability is supported on
\[
                      Y\ \cup\ {\cal O}_T\ \cup\ {\cal O}_W,
\]
where the two orbits consist of periodic sequences.
In fact any fixed finite pattern absent from that union must meet a
cut between the boundedly many straight or periodic pieces, a turn,
or an exceptional position. Its frequency in any length $n$ segment
is $O_b(1/n)$ with a constant depending also on the pattern.
Invariance gives probability zero. Taking the countable union of
these exclusions proves the claim, since the indicated union is closed.

### 3.1 Stationary decoding

Use a graph with a single hub, one directed loop of 18 edges labeled
by $B$ and one of 28 edges labeled by $C$, and no other shared vertices.
It has 45 vertices. The labels give a bijection from its two-sided edge
paths onto $Y$. Indeed the markers are precisely the token endings.
A radius of 35 bits suffices to find both boundaries of the current
token and hence the exact edge. Thus periodic overlap does not identify
distinct edge paths. In particular the entropy rates for edge and bit
processes coincide, since blocks determine one another with at most
bounded extra end data.

Write $p$ for the conditional probability of taking the shorter loop
at the hub and $q$ for the probability of being there at a given time.
Stationarity gives probability $qp$ to each shorter-loop edge and
$q(1-p)$ to each longer-loop edge. Therefore
$q=1/(18p+28(1-p))$. For the stationary edge process the entropy rate
is at most $qH(p)$, where
$H(p)=-p\log p-(1-p)\log(1-p)$ with the usual continuous endpoint values.
Indeed the rate is the limit of the one-step conditional entropies
given pasts of increasing length, by the chain rule and stationarity.
The current vertex is known from the preceding edge. Only the hub
has a choice, and concavity of $H$ gives the inequality.
Equality requires the same probabilities $p,1-p$ on every positive
finite past ending at the hub. This follows from strict concavity
and monotonicity of the conditional entropies. It is also sufficient.

Put $p_*=\lambda^{-18}$, so $1-p_*=\lambda^{-28}$. Then
\[
  qH(p)=\log\lambda-q\left(
   p\log\frac{p}{p_*}+(1-p)\log\frac{1-p}{1-p_*}\right).
\]
The parenthesis is nonnegative with equality exactly at $p=p_*$
by the elementary logarithm inequality. Hence the unique maximizing
law on $Y$ is the stationary Markov law just described, with
$p_*\simeq0.5760191127$. This law exists by assigning the displayed
stationary edge weights and the specified transitions. Those weights
and transitions determine every finite path probability. The graph
has period $\gcd(18,28)=2$. The two cyclic classes are interchanged
by one time step, so stationarity gives each mass $1/2$. The two
phases do not give separate maximizing invariant probabilities.

The periodic orbits have entropy zero and are disjoint from $Y$.
For a mixture the finite-block entropy differs from the weighted
component entropies by at most the entropy of the three-valued
component indicator. The unique maximizing law on $Y$ is therefore
also the unique invariant probability of maximal entropy on every
$X_b$ and on $X_H$. Its entropy is $\log\lambda$.

### 3.2 Periodic counts

The uniform measure on a periodic orbit forces it into the same union.
For every $n\ge1$ the number of points of $X_b$ fixed by the $n$th
shift power, including smaller periods, is
\[
  24\mathbf1_{24\mid n}+104\mathbf1_{104\mid n}
        +18r_{n-18}+28r_{n-28}.
\]
For the renewal term choose the loop through the marked time, its
edge offset, and the complete intervening loops before that edge returns.
Unique labels prevent overcounting, even for a repeated shorter cycle.
For $X_H$ keep only the renewal term. Equivalently the formal dynamical
zeta function $\exp(\sum_{n\ge1}|\operatorname{Fix}(\sigma^n)|z^n/n)$
of $X_b$ is
\[
      \frac{1}{(1-z^{24})(1-z^{104})(1-z^{18}-z^{28})}.
\]
This follows by logarithmic differentiation and
$\sum r_n z^n=(1-z^{18}-z^{28})^{-1}$.

## 4. The two-sided physical language is not sofic

Here a sofic shift means the labels of bi-infinite paths in a finite
directed graph. A prefix of a factor determines a subset of possible
current vertices, so a sofic shift has only finitely many different
sets of finite right continuations.

Use $R=BBBCAB$ as above. Consider the prefix and continuation
\[
             u_p=M B^p C^{16} R,\qquad v_q=C^q R C^{3q+64}.
\]
Take $p=128j$ for $j\ge4$ and $q=(p+64)/4$. Then $u_p v_q$ is a
factor in $X_H$. To see this, put the first corner at $(0,0)$,
with incoming heading north. The earlier $B$ arm runs from
$(-p,-3p-80)$ to $(0,-80)$. The last arm descends at
$x=-4q-16=-p-80$. There is an 80-unit clearance between these
nonconsecutive arms. The two corners are local as in (10).
Extend by $C$ forever at both ends, taking the initial $M$ as the
suffix of the preceding $C$.

For $p'\ge p+128$ the same continuation is impossible even as a
finite physical word. The descending arm intersects the earlier
$B$ arm at the common anchor
\[
                   (-4q-16,-12q-128).
\]
Both are interior token boundaries, hence [NINE §3.2](NINE.md)
already gives a contradiction. There is a direct two-read check.
Normalize the earlier true pose there to $(0,0)$ facing north.
Anchor equality gives the later true pose $(1,-5)$ facing south.
The site $(1,-3)$ was read at local $(2,0)$ in the preceding $B$,
with last read 0. In the preceding southbound $C$ it is local
$(0,2)$ with first read 0. No intervening copy of either arm touches
the site by their height ranges. The middle arm and corners are far
above it. This violates alternation.

Thus the prefixes $u_p$ have pairwise distinct finite continuation
sets. The same argument applies to $X_b$ for every $b$, since the
positive instances belong to $X_H$ and the negative ones are physically
impossible.

## 5. A stronger obstruction for finite readings

The following argument does not need the nonintersection closure
computation. It applies to the finite word language and the specified
finite-seed pre-entry language. The positive five-turn examples are
not claimed to extend to $X_H$ on both sides.

Use the family
\[
    U=C^p R C^q R C^r R C^s R C^t R C^u,
             \qquad R=BBBCAB.
\]
Denote its six consecutive ideal side lengths by
\[
 a=4p+16,\quad b'=4q+16,\quad c=4r+16,\quad d=4s+16,\quad
 h=4t+16,\quad f=4u.
\]
The directions are north, west, south, east, north, west. The letter
$b'$ denotes a length here. With $N$ arbitrarily large take
\[
         p=q=N,\qquad r=s=N+64,\qquad t=N+128,\qquad u=N+132.
\]
Then $a=b'$, $c=d=a+256$, $h=f=a+512$. This is the outward rectangular
spiral with corners at
\[
 (0,a),\quad(-a,a),\quad(-a,-256),\quad(256,-256),\quad(256,a+256).
\]
The last point is $(-a-256,a+256)$. The same disjointness and local
corner checks as in [NINE §6](NINE.md) show that $U$ is physical
and nine-legal. Its last arm can continue by arbitrarily many $C$ copies.

To obtain instead an element of $\mathcal E_b$ for any fixed $b\ge1$,
append the **fixed** suffix
\[
              S(T')^{16}I(WP)^{b-1}
\]
with its last seven letters removed if $b>1$. This is the exact
pre-entry prefix of the reading obtained by using the full suffix
and then $W^\infty$. The terminal joint from (11) now faces west
along the last straight arm, outside the earlier rectangle.
All remaining displacement away from the old spiral follows by
rotating the vertical range table in [NINE §6.3](NINE.md).
This realizes exact budget $b$, with no finite standard length
at least 149.

### 5.1 Why some first-arm growth can be pumped

Suppose either target language had a context-free grammar. Tag each
bit position within a copy of $C$ by its arm number and its offset
in that copy. Give the five separators $R$ and the optional fixed
suffix separate bit tags. Restrict to the regular syntax just displayed,
with one or more copies per arm. The tagged words projecting into the
target still have a context-free grammar. Indeed replace each terminal
by the finite choice of tags projecting to it. For the regular
restriction attach a pair of start and end automaton states to each
nonterminal and require matching states at each concatenation.
The resulting grammar generates exactly the restricted set.

Mark all bits of the first arm's $C^p$. A parse tree with arbitrarily
many marked leaves has a path to a marked leaf with arbitrarily
many branching ancestors having at least two children with marked
descendants. This follows by choosing at each step a child with
most marked leaves, since the production arities are bounded.
Two of these branching ancestors have the same nonterminal.
Repeating the intervening derivation increases at least one
marked part and inserts a repeated substring on either side of
the lower subtree, with one of those two substrings possibly empty.
Each repetition must still have the prescribed regular syntax.
No repeated substring contains a separator tag or a fixed-suffix
tag, since their total counts are fixed. Each nonempty one therefore
lies within a single arm, and its repetitions increase integer
numbers of whole copies in that arm. Consequently the first exponent
$p$ increases without bound, and at most one of the five other
exponents can increase.

### 5.2 All such growth makes an actual collision

For large enough pumping there are three cases.

1. If $q$ also grows, then $b'>d$ by a large margin. The fifth
   side crosses the second at $(d-b',a)$. Its vertical offset on
   the fifth side is $c$, leaving $h-c=256$.
2. If $r$ also grows, eventually $c>h$ by a large margin. The
   sixth side crosses the third at $(-b',a-c+h)$. Its offset on the
   sixth side is $d$, leaving $f-d=256$.
3. Otherwise $a>c$ by a large margin and $d-b'\ge256$.
   The fourth side crosses the first at $(0,a-c)$.

In all cases the intersection is far inside two straight $C$ parts
at a multiple of four from each ideal corner. The two intervening
sides and all intervening bends are at distance at least 256 from
the intersection for sufficiently large $N$ and pumping count.
For instance in case 1 the intervening sides are at $x=-b'$ and
$y=a-c$, at distances $d$ and $c$ respectively. In case 2 they
are at $y=a-c$ and $x=d-b'$, at distances $h$ and $d$.
In case 3 they are at $y=a$ and $x=-b'$, at distances $c$ and $b'$.

At the common anchor normalize the old true pose to $(0,0)$ facing
north. Three quarter turns make the later true pose $(3,-2)$ facing
east. Consider the site $(1,-2)$. In the preceding northbound $C$
it is local $(1,2)$, last read 0 at offset 25. In the preceding
eastbound $C$ it is local $(0,2)$, first read 0 at offset 12.
No other copy on either straight arm can reach the site, by the
$[-1,3]$ range and the four-unit step. There is no intervening visit,
contradicting physicality. This disproves the grammar assumption.

It follows also that the language of all finite physically readable
words without any defect restriction is not context-free. The same
positive and negative examples apply. For $\mathcal E_b$ the proof
still works after restricting to no finite standard length at least
149, or replacing exact positive budget by an upper bound $b\ge1$.

## Checks

Run the [NINE](NINE.md) checks and then
`python -B dynamics.py` in this directory. The
[supplementary script](dynamics.py) verifies all marker incidences,
the rational root bracket, the periodic formula through 300, the
three local visit records, and illustrative positive and negative
instances. The proofs of the unbounded statements use the arguments
of §§1–5.

