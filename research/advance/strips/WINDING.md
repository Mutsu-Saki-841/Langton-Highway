# Ordered strip logs, plane trees and the minimum copy span

Two matching cuts contain more information than a permutation of visits. Their **chronological order forces unit winding**. It also identifies every cycle and its optimal copy span directly from the two lists of times. This result applies to any walk satisfying the order assumptions below. The ant's turn rule and colors do not enter the proof.

## 1. Setup and result

A walk starts in the low exterior of a strip and ends in an exterior, possibly the high one. A cut crossing always moves between the strip and the exterior adjacent to that cut. Crossings have distinct times, the two cuts cannot be crossed simultaneously, and there are exactly $n\ge1$ crossings on each cut. Denote their increasing times by $L_i,R_i$ for the low and high cuts, $1\le i\le n$. The crossing direction at either cut is $\epsilon_i=(-1)^{i-1}$ when positive means toward the high side. The arrival at a cut is the time convention used in [STRIPS.md](STRIPS.md).

Each ordinal $i$ marks one entry and one exit, on opposite sides. Follow the walk from entry $i$ to the next exit $j$. This defines a permutation $f(i)=j$. If strip copies are glued together at corresponding ordinals, that exit continues at entry $j$ in the copy $\epsilon_j$ places farther along. For a cycle $C$ the winding is $w_C=\sum_{i\in C}\epsilon_i$. The copy offset of an excursion is the cumulative shift **before** its entry. The span $D$ of a traversal is the largest offset minus the smallest, excluding the repeated first entry of the next traversal. All events within one excursion have that excursion's offset.

**Order theorem.** Put $\Delta_i=R_i-L_i$.

1. The cycles are precisely the maximal consecutive runs of ordinals on which $\Delta_i$ has fixed sign. Their directions alternate, starting positive. Each run has odd length and winding equal to this sign. In particular neither zero nor nonunit winding is possible.
2. The word length of a cycle, for one read per step in the strip, is
   $$
   \ell_C=\sum_{i\in C}\epsilon_i\Delta_i .
   $$
3. A run of length $2m+1$ corresponds to a rooted plane tree with $m$ edges. The local time order processes its vertices in breadth-first order. The permutation cycle, starting at the least ordinal of the run, follows its depth-first contour, then steps into the next copy. At a vertex of depth $q$ the offset is $-w_C q$. The resulting span is the tree height, and **every other starting phase has span $D$ or $D+1$**.
4. Set $A_i=\min(L_i,R_i)$, $B_i=\max(L_i,R_i)$ in the run. Its canonical span equals the distance from the first to the last interval in the graph that joins overlapping intervals $[A_i,B_i]$. Starting at the first index, replace $i$ by $\max\{j:A_j<B_i\}$ in the run until reaching the last. The number of replacements is $D$.

The order theorem needs neither a simulation of a second copy nor equality of the colors or transverse locations across cuts. Those stronger conditions remain necessary for a splicing proof. An arbitrary permutation detached from any chronology can have nonunit winding. For example, with three ordinals the permutation exchanging 1 and 3 has a cycle of winding 2 and cannot arise from these ordered cuts.

## 2. The merged crossing record

Write down just the side of each crossing in chronological order. The first letter is $L$. Every exit except the last is followed by an entry on the same side, because the walk is then in that exterior. Hence the entire record is

$$
 L\,c_1c_1\,c_2c_2\cdots c_{n-1}c_{n-1}\,c_n,\qquad c_j\in\{L,R\}, \tag{1}
$$

with $n$ occurrences of each side. Odd positions are entries and even positions are exits.

Track the number of $L$ letters minus the number of $R$ letters read. Split at every return to zero. Each piece occupies an equal interval of ordinals on the two cuts and comprises complete excursions, since returns occur at even times in the merged list. The running difference inside the piece has constant strict sign. If positive, every $L_i$ there precedes $R_i$. If negative, every $R_i$ precedes $L_i$. At any internal return the next crossing uses the same side as the return step, by (1), so the next piece has opposite sign. These pieces are exactly the claimed maximal sign runs. In particular the permutation cannot connect different runs.

In a run write $A$ for the earlier side and $B$ for the later one. It starts with $A$, ends with $B$, and contains adjacent doubled letters in between. If the run has $k$ crossings on each side, $k$ must be odd, say $k=2m+1$. The run in time order has the form

$$
 A\,\operatorname{double}(P)\, B, \tag{2}
$$

where $P$ is a Dyck word with $m$ letters of each type. Here $A$ represents an up step, $B$ a down step. Indeed the height in the run after the initial $A$ and a doubled prefix of $P$ is one plus twice its Dyck height and must be positive. Conversely every such Dyck word gives a valid run. Concatenating runs of alternating signs gives exactly the abstract crossing records in (1).

### Counting step times

Summing the lengths of the excursions assigned to one run subtracts every entry time and adds every exit time. At odd absolute ordinal $i$ this contributes $R_i-L_i$ and at even ordinal $i$ it contributes $L_i-R_i$. This proves the length formula once we know that the run is a single cycle.

## 3. From the time order to the permutation order

Start with a root $v_0$ and process vertices in queue order. Read $P$ from left to right. Each $A$ creates the next child of the current vertex and appends that child to the queue. Each $B$ finishes the current vertex and proceeds to the next. Append one closing $B$ to finish the last vertex. The Dyck condition guarantees a current vertex until this last closing step. This gives a rooted tree whose children are ordered and whose vertices $v_0,\ldots,v_m$ are numbered in breadth-first order. Conversely, reading the numbers of children in that order uniquely recovers $P$.

Within the run renumber both sides locally from 1 to $2m+1$. The entries on side $A$ are odd and those on $B$ even, irrespective of which physical side is earlier. For $v_j$ the local time record is exactly as follows.

* Begin with entry $A_1$ for the root, or entry $B_{2j}$ for a nonroot vertex.
* For each child $v_k$, in increasing order, exit at $A_{2k}$ and next reenter at $A_{2k+1}$.
* Finish with exit $B_{2j+1}$.

This is just the numbering of doubled letters in (2). When a vertex finishes, the paired $B$ starts the next vertex, except after the last one.

Now follow the **permutation** in an infinite array of copies. Let $\sigma=1$ if $A$ is the low side and $-1$ otherwise. At $A_{2k}$ the continuation is at $B_{2k}$ in the copy displaced by $-\sigma$. This starts the child $v_k$. Its final exit $B_{2k+1}$ returns to $A_{2k+1}$ in the parent copy. Induction on the subtree therefore traverses each child fully before continuing the parent. Each vertex contributes one excursion more than its number of children. All $2m+1$ excursions have been used once by the time the root exits at $B_1$, which leads to $A_1$ displaced by $\sigma$. This proves that there is exactly one cycle, with winding $\sigma$ and offsets $-\sigma q$ at depth $q$.

If $b_q$ is the number of vertices at depth $q$, the number of excursions at that depth is $b_q+b_{q+1}$. All vertices at a common depth are processed consecutively in the original order. The maximum depth is exactly the span for the least-ordinal starting phase.

### Starting phase and sharpness

Multiply the offsets by $\sigma$ so that the total shift per traversal is 1. The canonical offsets lie between $-D$ and 0, with the first equal to 0. A nonempty cyclic cut adds 1 to the offsets of the wrapped prefix, up to a common translation. The new maximum is 1, from the wrapped first event. The minimum is either $-D$ or $-D+1$. This gives the asserted optimality, also when the cut falls inside an excursion. A chain tree realizes $D=m$ for every $m$, so the abstract time-order hypothesis alone cannot impose a fixed bound on the span.

## 4. Reading the span directly from crossing times

Use local indices in one run. For $0\le j<m$, the occurrence $B_{2j+1}$ finishes $v_j$. By then every child of $v_0,\ldots,v_j$ has been created. If they have a total of $z$ children, exactly $1+2z$ earlier-side letters have appeared, so the greedy jump from $2j+1$ lands at $2z+1$. In breadth-first order, processing all vertices through depth $q$ creates all vertices through depth $q+1$. Thus starting at 1 the jumps mark the last vertex of each successive depth, and the last index is reached in exactly $D$ jumps.

The interval endpoints are increasing in the same order on both sides. From any current index $i$, the farthest interval one can reach in one overlap is the one with largest $j$ satisfying $A_j<B_i$. This bound is nondecreasing in $i$, hence repeated greedy jumps reach at least as far as any path with the same number of edges. This proves the distance formula. A single pass with two indices suffices.

## 5. How many abstract orders occur?

Let $T(x)$ count a single signed run with its starting sign specified, using one factor $x$ per ordinal on each cut. The ordered list of subtrees at the root gives $T=x(1+T^2)$. Equivalently a tree with $m$ edges contributes $x^{2m+1}$. A record with $p$ cycles has generating function $T^p$, since the signs alternate automatically. The number with $n$ ordinals is

$$
 [x^n]T^p=\frac{p}{n}\binom{n}{(n-p)/2}
$$

when $1\le p\le n$ and $n-p$ is even, and zero otherwise. For a direct check, multiply the equation for $T$ by $T^{p-1}$ to obtain the recurrence $c_{n,p}=c_{n-1,p-1}+c_{n-1,p+1}$. The displayed binomial expression satisfies this recurrence with $c_{0,0}=1$ and $c_{n,0}=0$ for $n>0$. Summing over $p$ gives $\binom{n-1}{\lfloor(n-1)/2\rfloor}$, also immediate by choosing the doubled $L$ letters in (1). These are counts of chronological orders. Additional geometric and color constraints can rule out orders for a particular ant.

## 6. Examples and independent check

Here are four decompositions returned from the cut times. In each triple the entries are the number of ordinals, the length in reads and the minimum span. Within an example the signs alternate from positive.

| Anchor | Ordered triples |
|---|---|
| 0x453A at $(-145,-116)$ | $(31,104,2),(29,116,2)$ |
| 0x4238 at $(-146,-117)$ | $(19,1040,1),(31,1040,1),(33,1040,1),(31,1040,1),(31,2752,1)$ |
| 0x597F at $(-140,-123)$ | $(21,104,2),(33,104,3),(31,104,2),(19,104,2),(21,104,2),(33,104,3)$ |
| 0x32B7 at $(-139,-121)$ | $(33,104,3),(31,104,2),(33,104,3),(21,104,2),(33,104,3)$ |

Run `python -B check_winding.py` in this directory. The checker recovers both time lists from the four independent replays, compares them with the excursion permutation and tests every merged order through 17 ordinals, 26,365 orders in total. It compares the entire lifted traversal with the depth-first contour, verifies every rotated span, and checks the formulas for lengths, layers, overlap distances and counts. The finite tests illustrate the proof for arbitrary $n$. See [winding-check.txt](winding-check.txt).


## 7. The four possible standard cycles

Assume the strip consists of layers $c\le h<c+4k$, where $h=-x-y$ and $k$ is a positive integer. Suppose the cyclic word is a phase of $W^k$, and align the height coordinate with its direction of travel. At its least-ordinal entry the ant has just reached the first layer of its copy. By the depth description of Section 3, all the events of the preceding turn lie in earlier copies along the direction of travel, and the same holds for every older turn. Hence the chosen entry is a strict first-passage record in this oriented height. This assertion concerns the lifted periodic walk.

Orient $W$ to move by $(2,2)$ with the starting heading east, using $x+y$ as the longitudinal coordinate. For either physical direction in the strip this requires at most a half-turn of the axes, which preserves site parity. There are four record phases in a turn, found by checking the previous 104 heights. One previous turn suffices because all earlier turns are four units lower than the following turns. Number phases from zero in the word recorded at blank time 9977.

| Phase | Entry height parity | Fall $f$ below this entry | Crossing count | Span at $k=1$ |
|---:|---:|---:|---:|---:|
| 45 | even | 6 | 21 | 2 |
| 46 | odd | 7 | 19 | 2 |
| 55 | even | 8 | 31 | 2 |
| 56 | odd | 9 | 33 | 3 |

The fall of the next $k$ turns equals the fall of the first, since subsequent turns start higher. The span is exactly $\lceil f/(4k)\rceil$. To count the crossings at arbitrary $k$, take each move and its translates by $4j$ in oriented height, $0\le j<k$. A move crosses a width-four copy boundary precisely when one of these translates crosses a width-$4k$ boundary. Thus the crossing count is independent of $k$. In particular all standard cycles at $k\ge3$ have span 1.

### Recovering the histogram without new trajectories

In the square census every ordinary root has $q=\mathrm{all}/104\le6$ standard cycles, including any cycle after onset. These classifications and the width parameter $k=1$ come from the original certificates. A positive cycle enters at layer $c$, a negative one at $c+3$. Their directions alternate from positive. Thus the number $e$ of even-height entries is $\lceil q/2\rceil$ for even $c$ and $\lfloor q/2\rfloor$ for odd $c$.

Let $x$ count the 31-crossing cycles and $y$ the 33-crossing ones. The input column for the total number of crossings on either cut obeys

$$
 \mathrm{cross}=21e+19(q-e)+10x+14y,\qquad
 0\le x\le e,\quad 0\le y\le q-e .
$$

There is at most one integer solution, since dividing the remainder by two fixes $y$ modulo 5 and $q-e\le3$. Thus the four multiplicities, in particular the number of span-three cycles $y$, are fully determined by just the cut location, total strip mass and number of crossings.

With the optional command `python -B check_winding.py --census ../../data` every ordinary row has a solution. The 1,832,942 ordinary roots contain 1,985,229 standard cycles, distributed as follows.

| Crossings per cycle | 19 | 21 | 31 | 33 |
|---|---:|---:|---:|---:|
| Cycles | 76,844 | 46,143 | 1,818,349 | 43,893 |

| Span-three cycles at a root | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| Roots | 1,796,336 | 29,320 | 7,285 | 1 |

Only one root has three cycles of span three. Its witness is the last row of Section 6, independently replayed at cuts 71 and 75. The histogram depends on the chosen certified cuts. It does not assert that the same statistics hold if a different valid cut pair is selected.

