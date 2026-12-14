# Testing finite readings in one or more passes

Use the binary words, anchors and profile convention of [NINE](NINE.md).
As in [DYNAMICS](DYNAMICS.md), $\mathcal F_b$ denotes finite physical
words with at most $b$ internal bad nine-starts, and $X_H$ the pure
two-sided component. Write $\mathcal E_{b,d}$ as in [GROWTH](GROWTH.md)
for finite-seed pre-entry words at exact budget $N_9=b$ with exactly
$d$ finite standard lengths at least 149.

**Theorem.** For every sufficiently large length $n$ the following
recognition problems require
\[
                          \Omega_\epsilon(n/p)
                       \quad\text{bits of memory}                   \tag{1}
\]
in $p$ left-to-right passes, even allowing public randomness and
worst-case error $\epsilon<1/2$.

1. Any binary language consisting only of physically readable words
   and containing all factors of $X_H$. This includes checking finite
   physicality alone, $\mathcal F_b$ for every $b\ge0$, and the
   two-sided factor languages of $X_H$ and $X_b$.
2. Membership in $\mathcal E_{b,d}$ for every fixed $b\ge1$ and
   $0\le d\le b$, or in the union over any nonempty selection of
   these strata at a fixed budget. The lower bound persists for the
   upper-budget version. In the exact case, for each $n$ we can fix
   **one complete profile** $\pi_n$ in advance and ask if the word
   occurs at that profile. All candidates, including the negative ones,
   have exactly that formal profile under a common prescribed
   continuation by the standard tail.

In particular the cost is linear in one pass. The finite physical,
$\mathcal F_b$ and fixed-budget pre-entry problems have deterministic
upper bounds $O_b(n/p+\log(n+1))$ bits. This matches (1) for
$p\le n/\log(n+1)$. We do not impose a small running-time bound.
Read-only parameters such as $n$ and the target profile may be given
in advance. The lower bound counts the number of bits needed to
represent the state between input pieces, so it also applies to
nonuniform algorithms.

## 1. Disjointness on the two sides of a single fold

The alphabet for straight arms consists of $B,C$ with bit lengths
18 and 28. Set $g=128$, $r=2g$, and
\[
          M_0=B^r C^r,\qquad M_1=C^r B^r .
\]
For binary strings $x,y$ of the same length $m$ use the token program
\[
       M_{x_m}\cdots M_{x_1}\ C^{g-3}\ D\
                       B^{g-4}\ M_{y_1}\cdots M_{y_m}.                \tag{2}
\]
Every such word is nine-legal internally. It is physical if and only
if $x_i y_i=0$ for all $i$. In the positive case it extends to a
word of $X_H$ by constant $C$ tails on both sides.

Here is the proof. As in [GRAMMAR §2](GRAMMAR.md) use the anchor just
before $D$ as origin, with nominal north before the fold. For Cartesian
coordinates $(a,b')$ the transformed coordinates are
\[
                         U=-a,\qquad V=(3a-b')/4 .
\]
Follow the old arm **backwards** and the new arm forwards. On each
of them $B,C$ travel one unit east and north, respectively, in $U,V$.
The beginning of old stage $i$ is
\[
                   ((i-1)r,\ (i-1)r+g-3).
\]
The beginning of new stage $i$ is translated from this by $(g,-g)$,
because the reversal ends at $(4,-3)$ and the next $B$ run has
length $g-4$.

Relative to the old stage origin, the old path passes from $(0,0)$
to $(r,r)$ via $(0,r)$ for $x_i=0$ or via $(r,0)$ for $x_i=1$.
The new path from $(g,-g)$ to $(r+g,r-g)$ goes via $(r+g,-g)$
for $y_i=0$ or via $(g,r-g)$ for $y_i=1$.

* For $x_i y_i=0$ each old segment stays at maximum-norm distance
  at least $g$ from each new one. For unequal indices the later new
  stage is separated by at least $g$ in $U$, or the later old stage
  is separated by at least $g$ in $V$. The initial old $C$ and new
  $B$ runs have the same separation from the opposite stages in $U$
  and $V$, respectively. The two exterior $C$ tails preserve this
  separation. In particular the old tail is above the last new stage
  by $g$ and the new tail lies to the right of the last old stage by
  $g$. The coordinate transformation has maximum-norm operator norm
  one. The read footprints extend by at most 6 from straight-token
  anchors. All local contacts at the fold are covered by the test of
  $C^{128}DB^{128}$, including the shorter runs here. On either arm
  arbitrary straight words pass, by [NINE §6](NINE.md). These checks
  also give the nine-test independent of $x,y$. As in
  [DYNAMICS §1](DYNAMICS.md), the constant $C$ tails ensure that a
  physical two-sided extension lies in $X_H$.
* If $x_i=y_i=1$, the old horizontal $B$ and new vertical $C$ have
  a common interior anchor at $(g,0)$ relative to the old stage,
  with margins $g$ from each endpoint. All intervening other stages
  are at distance at least $g$ in $U$ or $V$, as are the earlier
  connectors by the fold. The site contradiction in
  [GRAMMAR §3](GRAMMAR.md) applies directly. In the old north-facing
  frame with true pose $(0,0)$ at the common anchor, site $(1,-3)$
  has last read 0 in the preceding $B$ and first read 0 in the
  preceding south-facing $C$. No other intervening read reaches that
  site. This contradiction lies entirely inside (2).

## 2. Fixed histogram at every large length

For a pair $X,Y$ of $k$-bit messages, encode $x,y$ in blocks of five,
one for each input coordinate, by the respective substitutions
\[
 \begin{array}{c|cc}
        &0&1\\\hline
  X\text{ to }x&00101&01001\\
  Y\text{ to }y&00010&01000 .
 \end{array}
\]
Thus $m=5k$ and an intersection occurs exactly when some $X_i=Y_i=1$,
at the second bit of that block. For each substitution the two code
words have the same first and last bit, the same single-bit counts,
and the same ordered adjacent-pair counts. This is also true after
reversing the order of the stages in the old arm. The bit length
of the stage portions combined is
\[
                    2\cdot 5k\cdot46r=117760k.
\]
All candidates are distinct, since the token code is prefix-free
and the cuts, lengths and possible deleted first bit below are known.

For the first problem in the theorem take
$k=\lfloor n/235520\rfloor$ and complete (2) to $n$ bits using a
prefix of the right $C$ tail. This is possible for all sufficiently
large $n$. The promised positive and negative alternatives from §1
prove the disjointness reduction.

For the second problem take the same $k$. If $d=b$ prepend
$W^{16}J$ to (2). Otherwise prepend nothing. In both cases append
\[
      C^c B^j C^{16} S (T')^{16} I\
          (WP)^{b-1-t}(W^{16}P)^t W^\infty,\qquad t=\min(d,b-1).      \tag{3}
\]
Use $c\ge g$, $16\le j\le29$, and delete $s=0$ or 1 letters at the
beginning of the entire program. The prescribed pre-entry cut is at
the start of the final $W^\infty$ when $b=1$, and seven letters
earlier when $b>1$. Its position is
\[
 \begin{split}
 n={}&117760k+6632+118(b-1)-7\,1_{b>1}\\
    &\quad +1725\,1_{d=b}+1560t+28c+18j-s.                          \tag{4}
 \end{split}
\]
Choose $s$ by parity and $j$ by the remaining congruence modulo 28.
The resulting $c$ grows linearly with $n$. The continuation from the
cut is a fixed phase of $W^\infty$ independent of the messages.

To check the geometry let $y_0$ be the Cartesian anchor height at
the start of (2). The old arm then moves monotonically north at its
boundaries. As $b'=-3U-4V$, the final anchor of (2) has height
$y_0+g$ and lies $g$ to the west of the initial anchor. The outgoing
$C^c$ moves south to height at most $y_0-3g$. It passes the old arm
and the optional initial $W^{16}J$ with horizontal clearance. Indeed
the latter lies within 64 horizontally and vertically of the initial
anchor by the displacements and ranges of [NINE §6](NINE.md).
It enters a $C$ run since the last bit of $x$ is 1. Its contacts
are just the tested initial seam. The rest of (3) stays below the
old arm and has only straight or terminal contacts, as in
[GRAMMAR §5](GRAMMAR.md). Thus the positive instances are realizable
on finite seeds. Deleting one leading bit leaves the folded collision
strictly internal in every negative instance.

In fact every candidate has exactly $b$ bad nine-starts and exactly
$d$ finite standard lengths at least 149 as a **formal binary word
with the prescribed continuation**. No internal 149-word of (2)
is standard by the marker gaps of [GRAMMAR §5](GRAMMAR.md).
The joins and standard overlaps are those of [NINE §§6–7](NINE.md).
The letter at the cut is the first permanent standard letter.

Even the entire multiset of 149-words starting strictly before that cut
is independent of the two messages. Each $M_0,M_1$ has length
$46r>149$. Thus words wholly within the stage portions either see a
single stage or one adjacent pair, with counts fixed by the code.
The first and last stage types and all outside neighborhoods are
fixed, including the possible deleted bit. All match lengths below
149 are determined by these 149-words, and all longer ones come from
the fixed exterior. This proves the common formal profile assertion.
In particular the $3^k$ positive pairs give different pre-entry words
with one profile.

## 3. A communication bound, including multiple passes

Split (2) just before $D$. Alice can prepare the left part from $X$,
and Bob the right part from $Y$, including the fixed exterior pieces.
For a $p$-pass machine using $s_0$ bits, send its state at the cut and
between passes, and send the answer bit at the end. This gives a
public-coin protocol of at most $(2p-1)s_0+1$ bits. We can supply
independent public random tapes for each piece, also simulating a
machine using fresh private randomness. The output decides disjointness
with the same error guarantee.

Here is a self-contained lower bound on the protocol length. Use
natural logarithms for information. Take a uniform independent
selector $D_i'$ at every coordinate. If it selects Alice, put a fair
bit at $X_i$ and zero at $Y_i$, with the roles reversed otherwise.
Let $D'$ denote the selector vector, $R$ the public randomness and
$Z$ the transcript including the output. A protocol sending $s_1$
bits in a fixed format satisfies
\[
 s_1\log 2\ge H(Z\mid D',R)\ge I(X,Y;Z\mid D',R)
                  \ge \sum_i I(X_i,Y_i;Z\mid D',R).                 \tag{5}
\]
The last inequality uses independence of the coordinates conditional
on $D',R$ and subadditivity of conditional entropy.

Fix all selectors except coordinate $i$. For $a,b'\in\{0,1\}$
let $P_{ab'}$ be the distribution of $(R,Z)$ with this coordinate
set to $(a,b')$ and all others chosen as above. For fixed randomness
and fixed transcript the set of compatible inputs is a Cartesian
product, since each message imposes a condition on just its sender's
input. All the other random bits of the two parties are independent
given their selectors. Hence the four densities at a given $(R,Z)$
factor into a common density for $R$ times one factor depending on
$a$ and one depending on $b'$.

Use the Hellinger distance
$h(P,Q)^2=1-\int\sqrt{dP\,dQ}$, equivalently the squared Euclidean
distance of the square-root densities divided by two. The factorization
implies
\[
                  h(P_{00},P_{11})=h(P_{01},P_{10}).
\]
The output distinguishes $00$ from $11$, since all other coordinates
are disjoint even under this counterfactual change. Total variation
is therefore at least $1-2\epsilon$, and at most $\sqrt2\,h$ by
Cauchy–Schwarz on the sum and difference of the square roots.
The triangle inequality gives
\[
         h(P_{00},P_{01})^2+h(P_{00},P_{10})^2
                    \ge (1-2\epsilon)^2/4.                          \tag{6}
\]

For an equiprobable binary choice between laws $P,Q$ the information
in the observation is at least $h(P,Q)^2/2$. Indeed it equals the
average of the two relative entropies to $M=(P+Q)/2$. Each relative
entropy is at least twice the corresponding squared Hellinger distance,
by $-\log t\ge1-t$ applied to the square-root likelihood ratio.
Now apply the triangle inequality through $M$. In (5), when selector
$i$ chooses Alice the two laws are $P_{00},P_{10}$, and when it chooses
Bob they are $P_{00},P_{01}$. Including the independent $R$ in the
observation is equivalent to conditioning on it. By (6), averaging
over this selector gives at least $(1-2\epsilon)^2/16$ nats per
coordinate. This proves
\[
               ((2p-1)s_0+1)\log 2
                        \ \ge\ k(1-2\epsilon)^2/16 .
\]
Together with §2 this gives (1).

## 4. Upper bounds for the finite recognition problems

Partition the input positions into $p$ consecutive chunks of size
at most $\lceil n/p\rceil$. In pass $i$ remember the starting pose
and bits of chunk $i$. Reconstruct its internal visits by repeated
scans of the stored bits and check consecutive reads at each site.
For each later letter rescan the chunk for the last occurrence of its
site. If present and not already marked for that occurrence, check
alternation across the gap and set a mark. One bit per chunk position
suffices. Each consecutive visit pair is thus checked in the pass of
its earlier occurrence. Pose and time counters take $O(\log(n+1))$
bits. Bad internal nine-starts can be counted directly.

For the pre-entry problems try all 104 phases as fixed continuations,
maintaining separate validity flags and checking that the last
pre-entry bit disagrees with the preceding standard letter. This last
test is necessary and sufficient for exact entry when $n>0$, since
distinct phases are distinct infinite sequences. In every pass simulate
$n+105$ further whole periods at the end for the chunk's future marks.
No later visit can meet a prefix site. Relative to the entry pose all
prefix sites are at maximum-norm distance at most $n$, the phase
period has displacement of maximum norm 2 and returns to the same
heading, and its entire footprint is within 104 of its start.
The tail alone is physical and needs only finitely many black first
reads by the standard-period check of [NINE](NINE.md). Thus these
tests are sufficient as well as necessary.

A length-149 rolling window with the given continuation counts the
short match histogram and detects the runs of standard 149-starts.
Each run of $u$ such starts before entry contributes match lengths
$149,\ldots,u+148$. Reject a phase with more than $b$ runs, which
is impossible on a physical word with that budget by [NINE §1](NINE.md).
The short histogram, these at most $b$ lengths, and the bad nine-count
therefore suffice for checking the complete profile in $O_b(\log(n+1))$
additional bits. These checks also apply when the phase is prescribed.
This proves the claimed upper bounds.

The local and numerical checks are reproduced by `python -B stream.py`.
The unbounded reductions and information estimate use §§1–4 above.

