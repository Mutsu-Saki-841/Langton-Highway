# One reversal already rules out context-free recognition

This note strengthens the language obstructions in
[DYNAMICS §§4–5](DYNAMICS.md). The proof in this file uses neither the
relative-position closure nor an asymptotic estimate. The only geometry
needed for the obstruction is a straight-arm collision at a single site.

Use the block literals of [NINE](NINE.md), with $B$ the 18-bit block.
A word is physically readable if the bits at every site alternate under
repeated visits. This condition is necessary for every initial coloring,
and suffices for finite words by setting the first-read bits. Write
$X_H,X_b,\mathcal F_b,\mathcal E_b$ as in [DYNAMICS](DYNAMICS.md).

**Theorem.** Every binary language consisting entirely of physically
readable words and containing all finite factors of $X_H$ is
non-context-free. This holds in particular for the factor languages
of $X_H$ and $X_b$, the languages of finite admissible readings
$\mathcal F_b$ for all fixed $b\ge0$,
and the unrestricted finite physical language.

For each fixed $b\ge1$ the language $\mathcal E_b$ of finite-seed
pre-entry words at exact cost $N_9=b$ is also non-context-free.
This remains true if the budget is only an upper bound, or if one
restricts to no finite standard interval of length at least 149.

The examples for the first assertion extend in both time directions,
with only one reversal in the entire bi-infinite token sequence.
The second assertion uses finite seeds and a fixed terminal suffix.
For randomized recognition in several passes,
[STREAM](STREAM.md) uses the same site contradiction to encode
disjointness while keeping the complete formal profile fixed.

## 1. A small grammar fact

Give the bits in each variable arm a separate tag alphabet, disjoint
from the others. Within a repeated token the tag records the offset
and hence the binary letter. Fixed separators and a possible fixed
suffix receive their own tags. We will restrict to the regular syntax
of these tagged pieces in a fixed order, with positive arbitrary
exponents for all variable arms.

If the binary language is context-free, so is the tagged language in
this syntax projecting to it. Replace each terminal in the grammar
by a finite choice of tags projecting to it. For the regular restriction
attach start and end states of the syntax automaton to every grammar
variable. Each production requires matching states at concatenations
and the prescribed state transition at a terminal. An empty production
leaves the state unchanged. Choose the initial and an accepting state
for the root. This constructs the restricted grammar.

We record the following consequence for **each parse tree** of this
fixed grammar. There is a constant $K$ depending only on the grammar
such that its tag counts are a sum of the counts from a remainder of
length at most $K$ and a collection of nonnegative increments. These
increments have the following properties.

1. Each has total size at most $K$ in bits and can be added to the
   **original word** any number of times by insertion, preserving the
   language. On each arm the increment is an integer number of copies.
2. An increment touches at most two variable arms, and no fixed tags.
3. Two supports cannot be $\{i,k\}$ and $\{j,l\}$ with $i<j<k<l$
   in the order of the arms.

For a proof, if there is a repeated variable on a path choose a deepest
node whose subtree has any path with a repeated variable. The repetition
necessarily involves that node and a proper descendant. With $v$ variables
and maximum production length $d$ (raised to 2 if smaller), the
subtree has at most $K=d^{v+2}$ terminal leaves. Indeed every proper
child subtree has no path with a repeated variable.
The upper and lower occurrences of some variable $A_0$ define a context
$A_0\Rightarrow^* u A_0 v'$ with $u,v'$ terminal strings. Replace the
upper subtree by the lower one and record the two side strings and the
upper node. This decreases the tree size even for empty side strings.
Repeat until all paths have distinct variables. The remaining word has
length at most $K$, and the removed leaves give the stated additive
decomposition.

Each recorded upper node was a node of the original tree. Even if
there were earlier contractions inside it, the recorded derivation can
be inserted around that occurrence in the original tree, retaining
the original subtree in the central variable. This proves the repetition
property in the original word. No side string can contain a fixed tag.
Nor can it span two arm alphabets, since repeating it would reverse
their order at the join. The regular syntax gives whole-copy increments
on each arm. If two arms $i<k$ are touched then $u$ lies in arm $i$
and $v'$ in arm $k$. The original upper subtree has retained leaves
from both those arms. Its original yield cannot include an earlier or
a later arm, since inserting $u,v'$ around it must preserve the arm
order. Thus the extremal arm indices of that original subtree are
exactly $i,k$. Original subtrees are nested or disjoint, so interlacing
support pairs are impossible. This proves all three properties directly.

## 2. A folded pair with two independent clearances

The seven powers in the syntax are
\[
                    B^{l_1} C^{l_2} B^p C^q D B^r C^s B^{l_3}.         \tag{1}
\]
Importantly, the three $l_i$ are **independent positive variables in
the syntax**. Only after the grammar and the number $K$ of §1 have
been fixed do we choose a particular word with $l_1=l_2=l_3=L$.

Normalize the heading before $D$ to north. At each block boundary
use the local anchor $(1/2,-5/2)$ rotated into the current heading.
Take the anchor just before $D$ as the origin and use coordinates
\[
                       U=-x,\qquad V=(3x-y)/4.
\]
A north-facing $B,C$ advances by $(-1,0),(0,-1)$ in these coordinates.
The displacement of $D$ in Cartesian anchor coordinates is $(-4,0)$
and it changes the heading to south. Consequently the path before
the fold, read **backwards** from the origin, has vertices
\[
 (0,0),\ (0,q),\ (p,q),\ (p,q+L),\ (p+L,q+L).
\]
The path after the reversal has vertices
\[
 (4,-3),\ (r+4,-3),\ (r+4,s-3),\ (r+4+L,s-3).
\]

Set $g=128$ and choose integers
\[
 L>2gK+4g,\qquad N>(64L+1)K+4g.
\]
Choose the four central exponents by
\[
 p=q=N,\qquad r+4=p+g,\qquad s-3=q+L-g.                                \tag{2}
\]
This is a physical nine-legal word with two-sided $C$ extensions.
Here are the contact details.

* All $B,C$ concatenations along one arm are physical and nine-legal.
  In the initial frame the respective read heights are $[0,2]$ and
  $[-1,3]$ with advances 3 and 4. Nonadjacent copies are disjoint,
  and a direct check of the eight triples suffices.
* The old horizontal ledge at height $q$ reaches $U=p$, whereas
  the new vertical line is at $U=p+g$. The old second ledge is at
  height $q+L$, while the outgoing horizontal line has height
  $q+L-g$. Their final vertical extensions have coordinates
  $p+L$ and $p+L+g$. Thus, away from the initial $C,D,B$ join,
  all pairs from opposite arms have maximum-norm clearance at least
  $g$. The $U,V$ map has maximum-norm operator norm 1. In Cartesian
  coordinates every read of $B,C,D$ lies within 6 of the starting
  anchor of its own token. The only nearby pair of supporting arms
  is the first vertical at $U=0$ and the first outgoing horizontal
  at $V=-3$. Their contacts, including $D$, are covered by replay of
  $C^{128}DB^{128}$, which also passes the nine-test.
* Both exterior $C$ tails have 149-vertices in $H$. This follows
  from the graph in [NINE §1](NINE.md), since the periodic $C$ word
  is neither $T$ nor $W$ up to phase. A path from $H$ to $H$ stays
  inside it. Thus the bi-infinite extension belongs to $X_H$.

## 3. A forbidden crossing

When a northbound $B$ arm and a later southbound $C$ arm intersect
at a shared interior anchor, normalize the old true pose there to
$(0,0)$ north. Equality of the anchors puts the new true pose at
$(1,-5)$ south. In the preceding $B$ the site $(1,-3)$ is local
$(2,0)$ with its only read at offset 4, a zero. In the preceding
southbound $C$ the same site is local $(0,2)$ with first read
at offset 12, a zero. By the height ranges, no other copy on
either straight arm reaches this site. If the remaining intervening
pieces stay more than 16 away in $U,V$ coordinates, this gives
consecutive equal reads at one site. The entire finite word is then
physically impossible, without any condition on its exterior.

## 4. Two forced pumps

Apply §1 to the word (1)–(2). The three outside arms have combined
bit length $64L$. In the count decomposition, at most $64L$ nonzero
increments can touch them, since every such increment contributes at
least one of their bits. Including the remainder, at most $(64L+1)K$
bits can be accounted for in this way. Both $B^p$ and $C^s$ are
longer. There is therefore an increment increasing $p$ and another
increasing $s$, each supported entirely on $p,q,r,s$.

Take any such increment increasing $p$. If it does not increase $r$,
add it $2g$ times. Use primes for the resulting exponents. Then
\[
  p'\ge p+2g,\quad q'\le q+2gK,\quad r'+4=p+g,\quad
  s'-3\ge q+L-g.
\]
The old $B^{p'}$ intersects the new $C^{s'}$ at
$(r'+4,q')$. The distances from all four arm endpoints along the two
segments are at least $g$, by the choice of $L$. Both coordinates
are integers, so this is an actual block boundary on both sides.
The intervening $C^{q'}$ has $U=0$, $D$ is at the original fold, and
the early outgoing $B^{r'}$ has $V=-3$. These are all far from the
crossing. Section 3 gives a contradiction. Hence **the support must
be $\{p,r\}$**.

Now take the increment increasing $s$. If it does not increase $q$,
it cannot increase $p$ either, by the preceding paragraph and the
two-arm support bound. Again add it $2g$ times. Now
\[
 p'=p,\quad q'=q,\quad p+g\le r'+4\le p+g+2gK,\quad
 s'-3\ge q+L+g.
\]
The older $B^{l_1}$ intersects the new $C^{s'}$ at $(r'+4,q+L)$.
It is again a shared interior anchor with all four margins at least
$g$. The intervening $C^{l_2}$ has $U=p$, the next $B^p$ has $V=q$,
and all other intervening pieces miss the site as before. Thus
**the support must be $\{q,s\}$**.

The required pairs interlace in the order $p,q,r,s$, contradicting
§1. This proves the first assertion. In particular it rules out
finite labeled-graph presentations for the two-sided languages,
since regular factor languages are context-free.

## 5. Exact finite-seed budgets

Fix $b\ge1$ and put after (1) the fixed suffix
\[
                    C^g S (T')^{16} I (WP)^{b-1}.                       \tag{3}
\]
In the grammar syntax remove its last seven letters if $b>1$.
For the actual infinite reading take (3) in full followed by $W^\infty$.
The integer $g=128$ is fixed before the grammar is chosen.

To check the positive instance, the start of the old arm is at
height $y_0=-3(p+L)-4(q+L)$ relative to the fold, using $y=-3U-4V$.
Before the reversal heights advance monotonically at block boundaries.
The last $B$ run ends at height $y_0+g$. The new $C^g$ moves south to
$y_0-3g$ with a horizontal clearance of $g$ from the old arm.
The remainder of the reading is the terminal joint from
[NINE §§6–7](NINE.md), rotated so that its axis heads south.
Its reads stay below the old arm. All local contacts are covered
by the checks of $C^{16}S(T')^{16}I(WP)^j W^{16}$ for $0\le j\le3$.
Indeed $WP$ has height range $[-1,4]$ and advance 5 in the unrotated
frame, so nonadjacent copies never interact.

There is one bad nine-start at $S$ and one per $P$. No finite
149-interval is introduced. In the $B,C,D$ portion every marker gap
is at least 18 by the nine possible marker joins, whereas every
standard 149-word contains two markers 15 apart (phases 53 and 68).
The terminal checks cover the remaining seams. Consecutive short
$WP$ defects are only 118 apart. The first permanent letter follows
$I$ for $b=1$ and is seven letters before the end of the last $P$
for $b>1$. The permanent ray needs only finitely many black first
reads, as checked in [NINE](NINE.md). Therefore appending the fixed
truncated suffix gives an actual word in $\mathcal E_b$, with no
finite standard length at least 149.

The proof of §4 is unchanged, since no pumped substring can contain
a fixed tag and the site contradiction is inside (1). This proves
the finite-seed assertion.

## Verification

Run `python -B grammar.py` next to [spiral.py](spiral.py).
The [checker](grammar.py) verifies the literal local rules, marker
and site offsets, the remaining seams, and finite samples from both
collision families. The unbounded argument is given in §§1–5.

