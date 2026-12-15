# The sharp ten-to-twelve bound by a three-arm scan

**Theorem.** For the whole one-sided reading from any finite black seed,
```math
 \boxed{\quad 5N_{12}\le16N_{10},\qquad 5N_{12}\le9N_{11}.\quad}
```
Both coefficients are sharp and attained. The two examples in
[SHORT](SHORT.md) use 78 and 36 black sites respectively. For arbitrary
initial colorings admitting a standard tail the same proof applies.
Finiteness of the seed is used only to deduce an eventual standard
tail from finite $N_{10}$ or finite $N_{11}$, by the
[nine-letter theorem](../../compact-nine/README.md).

The [two-arm proof](FOLDS.md) already gives the second bound alone.
Here we give the simultaneous certificate. The new issue is that
three parallel portions of the trail can meet at different times.
We check them in order of height, remembering chronological first
and last colors.

## 1. Input language

Use the literal words $M,B,C,D,T'$ in [FOLDS](FOLDS.md) and
$A=000111101000010$. The bit convention is white 0, turn right,
black 1, turn left, then flip and advance. We use north for increasing
$y$, east for increasing $x$. Let
```math
 L\in\{B,C\}^*,\qquad R\in\{B,C,T'\}^*,\qquad S\in\{C,T'\}^*.
```
All displayed concatenations refer to the words themselves. A block
description is needed only for a forbidden occurrence.

The certificate adds [93 literals](finite10-bad.txt) to the
[previous 83](finite11-bad.txt). Direct replay checks an equal pair
of successive reads of a site somewhere in each literal. The other
inputs are [55 rules](finite10-folds.txt) and the
[previous 19](finite11-folds.txt). A new row has six entries
$n,X,p,Y,q,Z$. In the previous table take $n=2$ and $Y=D$.
A nonnegative quota is an exact number of copies of $B$ in that arm,
$-1$ allows any number and $-2$ requires at least one.

* For $n=2$ exclude $XLYRZ$, with quotas $p$ for $L$ and $q$ for $R$.
  These 67 rows use $Y=D$ or $Y=AA$. Both take a south-facing ant
  to heading north. The scan in [FOLDS](FOLDS.md) uses the actual
  displacement and footprint of the chosen middle word. It works
  unchanged, except that the first $B$ consumes a quota $-2$ and
  changes it to $-1$. Across the 67 rows it visits 7,131 states.
* For $n=3$ all seven rows have $X=MD$, $Y=D$, $p=-2$ and $q=4$.
  The words to exclude are
  $$
      MD\ L\ D\ R\ DB\ S\ Z,\qquad
      |L|_B\ge1,\quad |R|_B=4.                                      \tag{1}
  $$
  The two extra letters $DB$ here name a whole two-block bridge.
  The following sections prove that every word in (1) is impossible.

## 2. Geometry and chronology of the third arm

Normalize the middle $D$ of (1) to start at $(0,0)$ facing south.
It ends at $(3,5)$ facing north. Grow $L$ backwards from the origin,
then finish that side by prepending $MD$. Grow $R$ forwards from
$(3,5)$. The current anchors are $P$ and $Q$, with $P$ absent once
the left side has finished. The first board stores, at each site,
the earliest and latest bits of this contiguous portion. The updates
are as in [FOLDS](FOLDS.md).

In the direction of growth, a copy of $B,C,T'$ displaces the anchor by
$(1,3),(0,4),(0,2)$ respectively, without changing its heading.
The left arm uses only the first two choices. Thus when the right
arm has spent its four copies of $B$, it ends on $x=7$. The bridge
$DB$ from heading north displaces by $(-4,-8)$ and exits facing
south. Hence it ends on $x=3$.

The final word $Z$ must begin at $(3,s)$ for some integer $s$,
facing south. We do not yet know $s$. Once chosen, replay $Z$ on a
**second** board, then prepend the blocks of $S$ in reverse order.
The third anchor $(3,H)$ rises in steps of 2 or 4, starting at $H=s$.
The required connection to the first board is possible only at
```math
             Q_x=7,\qquad Q_y-8=H.                                   \tag{2}
```

A site present on both boards need not yet have compatible colors.
Visits of the as yet unfilled middle part could separate these lists.
At the connection, append the bridge on the first board and check
that at each common site the last bit of the first board differs
from the first bit of the second. Concatenate the two lists, keeping
only the new earliest and latest bits. Prepending the unfinished left
arm, if any, is then a one-board computation.

## 3. The minimum height to retain

While the gap between the boards is open, assign the following
levels to the active arms.
```math
       P_y,\qquad Q_y-8,\qquad H .
```
Omit $P_y$ if finished and omit $H$ before the second board is begun.
Write $f$ for the minimum of the levels. Initially $f=-3$.

The program checks that all reads in any step extending $P$, including
the endpoint $MD$, are at least as high as $P_y$. For a step extending
$Q$ or inserting the bridge the reads are at least as high as $Q_y-8$.
For a step prepending to the third arm they are at least as high as
$H$. Once $Z$ has been replayed, no future extension can therefore
read below $f$. At a discarded site belonging to both boards we
perform the compatibility test of Section 2 just before forgetting
its record. A failure rejects the state. Once the bridge is inserted
only $P_y$ needs to be retained as a bound.

Advance the arm at minimum level, using the order $P,Q,H$ to break
ties. Try all allowed extensions respecting the quotas. At a $Q,H$
tie with no remaining $B$ in the right quota, also try inserting
the bridge. This order includes every physical candidate. In a fixed
candidate neither of these two arms can have reached its final level
strictly below the other active level, by (2). When both have reached
their common final level the connection is available, possibly
after processing some steps at $P$. Earlier choices extending either
arm are tried whenever the candidate still has a block there.

The paired records, quotas and anchors are now translated vertically
by $-f$. After the connection we may also translate horizontally to
place the remaining anchor on $x=0$. This is a change of frame,
preserving the relative coordinates of all retained data.

## 4. The unbounded initial height of the second board

There are two cases. Both are dealt with by finite searches.

**If $s\ge-3$**, start with the third arm dormant. Before advancing
the minimum level try every activation $s=f+i$, $0\le i\le3$, as
well as the branch remaining dormant. While dormant there are one
or two active levels. Initially their gap is 3. At each step the
smaller one increases by at most 4 or the $P$ arm finishes. Hence
their gap remains at most 4 and the minimum advances by at most 4,
including on removal of $P$. The last required $Q_y-8$ is at least
$s$ by (2). There is therefore an opportunity to activate at the
correct $s$ before $f$ could pass it.

For this part let $\delta\le0$ be the minimum vertical offset of any
read of $Z$ from its starting site facing south. Before activation
we retain sites all the way down to $f+\delta$. Indeed on a path
representing the chosen $s$, activation is made while $f\le s$.
After activation all the reads of $Z$ have already been included,
so the ordinary bound $f$ applies.

**If $s<-3$**, grow the third arm up to its first crossing of $-3$
before adjoining the first board. Such a crossing exists because
at the connection $H=Q_y-8\ge 5+4\cdot3-8=9$. Normalize the third
anchor to $(0,0)$ and retain only rows at or above it. Every block
that can be prepended has all its reads at or above the current
anchor. Initially we replay $Z$ and apply this truncation. For each
normalized board try both preceding blocks $C,T'$. After a rise of
$d$ we translate back down by $d$ and keep only rows of nonnegative
height. The procedure is iterated to closure.

To account for the actual crossing, just after a successful block
extension and **before** the last truncation, place the old anchor
at $(3,a)$ for each $-3-d\le a<-3$. Retain all rows at least $-3$
and pass the result to the main scan at $H=a+d$, with $P,Q$ in
their initial positions. All rows forgotten before this crossing
were lower than $-3$. There can be no interaction there with the
first board, the bridge or any remaining extension. This proves that
the procedure covers every integer $s$, including arbitrarily negative
ones.

## 5. Closure and the two inequalities

For each of the seven choices of $Z$, the verifier enumerates the
normalized reachable states until no new one appears. No branch can
connect both boards and finish the left arm. The numbers of states of
the main scan in table order are
```math
         2766,\ 3223,\ 3318,\ 2220,\ 3821,\ 1945,\ 1895 .
```
The smaller initialization closures of Section 4 are run separately.
There is no imposed coordinate or block-count cutoff.

The rest of the proof is the reverse graph from
[FOLDS](FOLDS.md#3-an-upper-bound-for-all-physical-readings-with-a-standard-tail).
After completing $Z$ backwards, a three-arm rule first reads zero or
more $C,T'$ blocks and switches through $DB$ into the right arm. A
two-arm rule starts that arm directly. It then reads $R$, switches
through $Y$ into $L$, and rejects upon completing $X$. At every stage
all legal choices and all new possible endpoints are tracked.
The quotas are decremented on $B$ only, with the same rule as above.

The implementation represents these partial matches by bits. Each
task is a literal to be read backwards followed by a prescribed
phase. Its positions occupy consecutive bit indices, one per bit
of the literal. Matching a nonfinal position shifts it to the next
index. Completing a literal starts the union of the permitted next
tasks, or rejects a complete forbidden factor. Thus the bit operations
are ordinary subset updates of a finite automaton.

From the 104 periodic phases the graph has 68,137 vertices and
124,889 directed edges. For destination weights
```math
 5[12\text{ bad}]-16[10\text{ bad}],\qquad
 5[12\text{ bad}]-9[11\text{ bad}]
```
the program constructs integer labels with minima $-86,-51$
respectively. It checks that every edge has label increase at
least its weight, that all labels are nonpositive and that every
periodic root has label zero. Summing from a periodic root to the
beginning of the reading proves both inequalities.

## Reproduction

Run `python -B three.py` in this directory using Python 3.10 or newer.
The [verifier](three.py) uses `folds.py`, `short.py`, `ratio.py`,
`verify.py` and all four `finite10-*` and `finite11-*` text tables.
The [reference output](three.txt) is provided for comparison.
The lower examples are checked by `python -B short.py`.
