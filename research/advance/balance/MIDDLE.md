# The transition at lengths 13, 14 and 15

Write $b_k(a)=\sup(D-aN_k)$ over all finite physical records as in [README.md](README.md). For $s\ge k$ consider also $b_{k,s}(a)$ with physicality tested separately on every subword of length at most $s$. Different subwords in this relaxation may have different realizing boards. Put $b_k^{\rm loc}(a)=\inf_{s\ge k}b_{k,s}(a)$.

For each row take $b=+\infty$ at $a<A$ and
$$ b=\max_{(x,y)\in V}(y-ax)\quad\text{at } a\ge A. $$

| $k$ | $A$ | $V$ |
|---:|---:|---|
| 13 | $121/6$ | $(0,250),(1,322),(3,380),(13,596)$ |
| 14 | $653/37$ | $(0,273),(1,302),(8,454),(15,596)$ |
| 15 | $661/41$ | $(0,302),(14,546),(17,596),(49,1124),(78,1599)$ |

* All three rows give the exact $b_k^{\rm loc}(a)$. The infimum is attained with $s=209,217,465$, respectively. These are sufficient, with no minimality assertion.
* The rows also give $b_k(a)$ for all $a$ at $k=13,14$ and for $a\ge661/41$ or $a\le16$ at $k=15$. For $693/43\le a\le661/41$ the sharp global formula is $2921-160a$ by [the turn obstruction](TURNS.md). The open interval $16<a<693/43$ remains unresolved here.
* The other lengths are treated in [README.md](README.md) and [LONG.md](LONG.md). Together with the eight-legal spiral in [the shorter bound](../local/MASS.md), these give the entire local-check problem.

## Upper bounds

[The checker](middle.py) is independent of the search. For each $k$ it replays every forbidden word supplied in the file named avoid followed by $k$. Each is physically impossible and has physical proper end deletions. Separate checks of a bounded history therefore exclude all of them. Keep a trie with failure links for these words and all good $k$-blocks. For both next bits, mark every forbidden ending and every good ending before dropping the older history. Reject a forbidden ending. All admissible histories start in the empty state. Compute the maximum initial $D$ per state at exactly $k-1$ letters. From there add 29 on 1 and $-23$ on 0, subtracting $a$ on a bad ending. For shorter histories the fixed-length formula in [LONG.md](LONG.md) suffices.

At slope $A$ and at the slopes between successive points of $V$, maximum labels are constructed and rechecked by all the initial and edge inequalities after clearing denominators. The numbers of reachable states after initialization and edges are
```math
 (24899,38751),\quad(17946,28027),\quad(86773,139968).
```
Convex interpolation gives the intervening slopes. Above the largest tested slope use $N_k\ge0$. A direct replay of each word in the points files realizes every displayed pair $(N_k,D)$.

## The thresholds

The words below are stored as constants in [middle.py](middle.py). Directions and boxes refer to the read sites. The origin is the initial site and the heading is initially north.

### A repeated record for length 13

The 150-letter $Q$ has displacement $(-3,7)$, heading unchanged, box $[-3,7]\times[-4,8]$, deficit 242 and twelve bad 13-starts. Nonadjacent copies cannot meet by their second coordinates. The two-copy replay has no conflict and no additional bad start. Hence $Q^m$ proves $a\ge242/12$.

### An expanding spiral for length 14

Here $U$ is the rotation of $W$ starting at phase 16, and $T$ has length 209. In coordinates $(u,v)=(x-y,x+y)$ the following checks are direct.

| Word | displacement | turn | box |
|---|---|---|---|
| $U$ | $(4,0)$ | none | $[-2,8]\times[-1,9]$ |
| $T$ | $(19,3)$ | counterclockwise quarter | $[-2,23]\times[-6,9]$ |

Set $M_j=U^{10+10j}T$ from $j=0$ and $L_j=59+40j$. Each arm advances $(L_j,3)$ in its starting frame, with box $[-2,L_j+4]\times[-6,9]$. The nonadjacency calculation below excludes all arms except consecutive ones. At a join the later arm starts at height 3, has horizontal coordinate at least $L_j-9$, and its copies after the third start too high to interact. No incoming copy of $U$ reaches that far right. Among unturned copies of $U$, only copies at distance at most two meet. Thus $U^4TU^4$ checks every possible interaction and every nontrivial window. The product of the first $m$ arms followed by $U^4$ has $D=653m$, $N_{14}=37m$.

### A reversing bridge for the local 15-test

In the same coordinates, $P$ has length 250, displacement $(18,20)$, a half-turn and box $[-2,27]\times[-4,24]$. In $U^j P U^j$ the two straight portions have vertical ranges $[-1,9]$ and $[11,21]$. They are disjoint and only their six copies nearest $P$ can meet its box. Replaying $U^6 P U^6$ verifies physicality, $D=1322$ and $N_{15}=82$, unchanged on extending the two straight portions.

For every fixed $s$, choose $104j>s+624$. A word $(P U^j)^m$ has at most one bridge in each tested subword. Each tested subword therefore passes. In this family $D=1322m$ and $N_{15}\le82m$, which proves the local threshold $661/41$. The whole record need not be realizable. In particular each equal two-bridge repetition has zero net displacement, so unlimited repetition would force a bounded walk. The local obstruction alone gives no conclusion about the full supremum below $661/41$.

### A physical obstruction at 16 for length 15

For $J,I$ of lengths 93 and 8, respectively, set $M_j=JI^{20+20j}$ and $L_j=46+40j$. Use $(u,v)=(-y,x)$. Starting north, $J$ ends at $(6,1)$ with a counterclockwise quarter-turn in heading and reads in $[-2,7]\times[-6,2]$. From that new heading $I$ advances $(2,0)$ with unchanged heading in a relative box $[0,3]\times[-1,1]$. Thus $M_j$ advances $(L_j,1)$ in its frame and reads in $[-2,L_j+1]\times[-6,2]$. At a join only the last two incoming copies of $I$ can reach the horizontal coordinate $L_j-2$ of the next arm's left boundary. The next outgoing copies are above height 2. Thus replay of two $JI^4$ arms suffices. Each additional interior $I$ contributes 128 to $D$ and eight bad starts. For $n\ge4$, $JI^n$ including the next fourteen letters gives $32+8n$ bad starts within the arm and $D(JI^n)=513+128n$. The final arm omits fourteen bad starts. For the first $m$ arms together,
$$ D-16N_{15}=m+224, $$
so even the full physical problem has infinite intercept at 16.

### Separation of nonadjacent arms

For either spiral, write the increment of arm $j$ as $(L_j,c)$ with $c=3$ or $1$ and $L_{j+1}=L_j+40$. For $4h+r>0,\ 0\le r<4$ the beginning of arm $j+4h+r$ in the frame of $j$ is
```math
\begin{array}{c|rr}
 r&u&v\\\hline
 0&-80h&-80h\\
 1&L_j+80h&c-80h\\
 2&L_j+80h-c&L_j+40+80h+c\\
 3&-80h-80-c&L_j+40+80h .
\end{array}
```
Rotate its rectangle counterclockwise by $r$ quarter-turns around this beginning. Compare vertical coordinates in cases 0 and 2 and horizontal coordinates in cases 1 with $h>0$ and 3. The ranges are disjoint in each case.

## Verification

~~~text
python -B middle.py
python -B middle.py 13 121/6
python -B middle.py 14 653/37
python -B middle.py 15 661/41
~~~

The first command should reproduce [middle-check.txt](middle-check.txt), the others respectively 2003/6, 12257/37 and 14001/41.
